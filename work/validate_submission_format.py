from __future__ import annotations

import argparse
import ast
import csv
import json
import re
from pathlib import Path
from typing import Any


IMAGE_ID_RE = re.compile(
    r"\b(?:Manual\d+|Camera|drill\d*|jetski|Security_Camera|air_conditioner|exercise_bikes|fitness_trackers|oven|fax|generator|Dish_washer|Blower|function_keyboard|toothbrush\d*|vr|VR)[A-Za-z0-9]*_[A-Za-z0-9]+\b"
)


def read_csv(path: Path) -> list[dict[str, str]]:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-8", "gb18030", "cp936"):
        try:
            rows = list(csv.DictReader(raw.decode(enc).splitlines()))
            if rows:
                return rows
        except UnicodeDecodeError:
            continue
    raise RuntimeError(f"Could not decode CSV: {path}")


def parse_ret(ret: str) -> tuple[str, list[str], str]:
    text = str(ret or "").strip()
    if not text:
        return "", [], "empty_ret"
    match = re.search(r",\s*(\[[\s\S]*\])\s*$", text)
    if not match:
        return text.strip().strip('"'), [], "missing_image_list"
    answer_part = text[: match.start()].strip()
    image_part = match.group(1)
    if answer_part.startswith('"') and answer_part.endswith('"'):
        answer_part = answer_part[1:-1]
    try:
        parsed = ast.literal_eval(image_part)
    except Exception as exc:
        return answer_part, [], f"image_list_parse_error:{type(exc).__name__}"
    if not isinstance(parsed, list):
        return answer_part, [], "image_list_not_list"
    return answer_part, [str(x) for x in parsed], ""


def load_expected_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return {str(row.get("id") or "").strip() for row in read_csv(path) if str(row.get("id") or "").strip()}


def validate(path: Path, expected_rows: int = 400, expected_ids_csv: Path | None = None) -> dict[str, Any]:
    rows = read_csv(path)
    issues: list[dict[str, Any]] = []
    seen_ids: set[str] = set()
    required_cols = {"id", "question", "ret"}
    columns = set(rows[0].keys()) if rows else set()
    missing_cols = sorted(required_cols - columns)
    if missing_cols:
        issues.append({"scope": "file", "issue": "missing_columns", "columns": missing_cols})

    for idx, row in enumerate(rows, 1):
        row_id = str(row.get("id") or "").strip()
        if not row_id:
            issues.append({"row": idx, "issue": "missing_id"})
        elif row_id in seen_ids:
            issues.append({"id": row_id, "row": idx, "issue": "duplicate_id"})
        seen_ids.add(row_id)

        answer, images, err = parse_ret(row.get("ret", ""))
        if err:
            issues.append({"id": row_id, "row": idx, "issue": err})
        pic_count = answer.count("<PIC>")
        if pic_count != len(images):
            issues.append(
                {
                    "id": row_id,
                    "row": idx,
                    "issue": "pic_image_count_mismatch",
                    "pic_count": pic_count,
                    "image_count": len(images),
                }
            )
        leaked = [m.group(0) for m in IMAGE_ID_RE.finditer(answer.replace("<PIC>", ""))]
        if leaked:
            issues.append({"id": row_id, "row": idx, "issue": "image_id_leak_in_answer", "leaked": leaked[:10]})

    expected_ids = load_expected_ids(expected_ids_csv) if expected_ids_csv else set()
    if not expected_ids and expected_rows > 0:
        expected_ids = {str(i) for i in range(1, expected_rows + 1)}
    if expected_ids:
        missing_ids = sorted(expected_ids - seen_ids, key=lambda x: int(x))
        extra_ids = sorted(seen_ids - expected_ids, key=lambda x: int(x) if x.isdigit() else 10**9)
        if missing_ids:
            issues.append({"scope": "file", "issue": "missing_ids", "ids": missing_ids})
        if extra_ids:
            issues.append({"scope": "file", "issue": "extra_ids", "ids": extra_ids})

    return {
        "file": str(path),
        "rows": len(rows),
        "expected_rows": expected_rows,
        "expected_ids_source": str(expected_ids_csv) if expected_ids_csv else "",
        "expected_id_count": len(expected_ids),
        "columns": sorted(columns),
        "ok": not issues and (expected_rows <= 0 or len(rows) == expected_rows),
        "issue_count": len(issues),
        "issues": issues[:200],
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("submission_csv")
    parser.add_argument("--expected-rows", type=int, default=400)
    parser.add_argument("--expected-ids-csv", default=str(Path("work") / "a_rank_question_route_gold.csv"))
    parser.add_argument("--out-json", default="")
    args = parser.parse_args()

    result = validate(
        Path(args.submission_csv),
        expected_rows=args.expected_rows,
        expected_ids_csv=Path(args.expected_ids_csv) if args.expected_ids_csv else None,
    )
    if args.out_json:
        out = Path(args.out_json)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: result[k] for k in ("file", "rows", "expected_rows", "ok", "issue_count")}, ensure_ascii=False))
    if result["issues"]:
        print(json.dumps(result["issues"][:20], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

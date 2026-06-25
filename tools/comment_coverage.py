from __future__ import annotations

import ast
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INCLUDE_DIRS = [ROOT / "work", ROOT / "tools"]


def docstring_line_numbers(path: Path) -> set[int]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return set()
    lines: set[int] = set()
    for node in ast.walk(tree):
        body = getattr(node, "body", None)
        if not isinstance(body, list) or not body:
            continue
        first = body[0]
        if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
            start = getattr(first, "lineno", 0)
            end = getattr(first, "end_lineno", start)
            lines.update(range(start, end + 1))
    return lines


def main() -> None:
    total = 0
    comment = 0
    rows = []
    for base in INCLUDE_DIRS:
        for path in sorted(base.rglob("*.py")):
            if "__pycache__" in path.parts:
                continue
            doc_lines = docstring_line_numbers(path)
            code_lines = 0
            comment_lines = 0
            for idx, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
                stripped = line.strip()
                if not stripped:
                    continue
                code_lines += 1
                if stripped.startswith("#") or idx in doc_lines:
                    comment_lines += 1
            total += code_lines
            comment += comment_lines
            rows.append((path.relative_to(ROOT).as_posix(), code_lines, comment_lines))
    coverage = comment / total if total else 0.0
    print(f"comment_lines={comment}")
    print(f"non_blank_lines={total}")
    print(f"comment_coverage={coverage:.2%}")
    for name, code_lines, comment_lines in rows:
        print(f"{name},{code_lines},{comment_lines},{(comment_lines / code_lines if code_lines else 0):.2%}")
    if coverage < 0.30:
        raise SystemExit("comment coverage is below 30%")


if __name__ == "__main__":
    main()

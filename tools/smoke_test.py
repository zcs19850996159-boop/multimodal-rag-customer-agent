from __future__ import annotations

import argparse
import ast
import json
import ssl
import urllib.request
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


REQUIRED = [
    "work/agent_api.py",
    "work/vision_qwen_server.py",
    "work/dynamic_image_selector.py",
    "work/build_own_evidence.py",
    "work/generate_own_answers.py",
    "outputs/rag_assets/manifest.json",
    "outputs/rag_assets/manual_chunks.jsonl",
    "outputs/rag_assets/pic_mapping.csv",
    "README.md",
    ".env.example",
    "requirements.txt",
]


def parse_python() -> None:
    for path in sorted((ROOT / "work").glob("*.py")):
        ast.parse(path.read_text(encoding="utf-8"))
    for path in sorted((ROOT / "tools").glob("*.py")):
        ast.parse(path.read_text(encoding="utf-8"))


def check_assets() -> None:
    missing = [item for item in REQUIRED if not (ROOT / item).exists()]
    if missing:
        raise SystemExit("missing required files: " + ", ".join(missing))
    manifest = json.loads((ROOT / "outputs/rag_assets/manifest.json").read_text(encoding="utf-8"))
    if int(manifest.get("manual_count", 0)) < 20:
        raise SystemExit("manifest manual_count looks too small")
    if int(manifest.get("pic_mapping_count", 0)) < 1000:
        raise SystemExit("manifest pic_mapping_count looks too small")
    print("asset check ok:", json.dumps({
        "manual_count": manifest.get("manual_count"),
        "pic_mapping_count": manifest.get("pic_mapping_count"),
        "manual_chunk_count": manifest.get("manual_chunk_count"),
    }, ensure_ascii=False))


def check_api(api_url: str) -> None:
    base = api_url.rstrip("/")
    ctx = ssl._create_unverified_context() if base.startswith("https://") else None
    with urllib.request.urlopen(base + "/health", timeout=20, context=ctx) as resp:
        health = json.loads(resp.read().decode("utf-8"))
    print("health:", json.dumps(health, ensure_ascii=False))
    payload = json.dumps({
        "session_id": "source-package-smoke",
        "question": "你好，你能帮助我什么？",
        "use_memory": False,
    }, ensure_ascii=False).encode("utf-8")
    req = urllib.request.Request(
        base + "/chat",
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json; charset=utf-8"},
    )
    with urllib.request.urlopen(req, timeout=80, context=ctx) as resp:
        body = json.loads(resp.read().decode("utf-8"))
    data = body.get("data") or {}
    print("chat route:", data.get("route"))
    if body.get("code") != 0:
        raise SystemExit("chat API did not return code=0")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--api-url", default="")
    args = parser.parse_args()
    parse_python()
    print("python syntax check ok")
    check_assets()
    if args.api_url:
        check_api(args.api_url)


if __name__ == "__main__":
    main()

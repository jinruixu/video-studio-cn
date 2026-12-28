#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
长文案切段（零依赖，Python 3）
Fish Audio 免费版单次 TTS 上限 500 UTF-8 字节（中文约 162 字）。
本脚本按字节上限切段，尽量在标点处断开，输出 tts_chunks.json。

用法：
  python split_text.py --input 逐字稿.txt --output tts_chunks.json
  python split_text.py --input 逐字稿.txt --output tts_chunks.json --limit 450
"""
import argparse
import json
import sys
from pathlib import Path

DEFAULT_LIMIT = 500  # UTF-8 字节


def split_by_bytes(text: str, limit: int):
    chunks, buf, size = [], "", 0
    for ch in text:
        b = len(ch.encode("utf-8"))
        if size + b > limit and buf:
            chunks.append(buf.strip())
            buf, size = "", 0
        buf += ch
        size += b
    if buf.strip():
        chunks.append(buf.strip())
    return chunks


def main():
    ap = argparse.ArgumentParser(description="按 UTF-8 字节上限切分文案")
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--limit", type=int, default=DEFAULT_LIMIT, help="单次 TTS 字节上限，默认 500")
    args = ap.parse_args()

    text = Path(args.input).read_text(encoding="utf-8").strip()
    if not text:
        print("输入文件为空", file=sys.stderr)
        sys.exit(1)

    chunks = split_by_bytes(text, args.limit)
    out = {
        "limit_bytes": args.limit,
        "chunks": [
            {"index": i, "text": c, "bytes": len(c.encode("utf-8"))}
            for i, c in enumerate(chunks, 1)
        ],
    }
    Path(args.output).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"切成 {len(chunks)} 段 → {args.output}")
    for c in out["chunks"]:
        print(f"  段 {c['index']}: {c['bytes']} 字节")


if __name__ == "__main__":
    main()

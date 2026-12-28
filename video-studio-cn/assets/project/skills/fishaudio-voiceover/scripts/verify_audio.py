#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核对音频时长 → 生成 SRT + 拼接完整 MP3 + 输出清单（需 ffprobe/ffmpeg）
逐句配音下载后运行，时间戳由每句真实音频时长累加得出，天然精确对齐。

用法：
  python verify_audio.py --segments segments.json --audio-dir ./音频 \
      --output-srt subtitles.srt --concat-out voiceover.mp3 --manifest manifest.json

音频命名约定：segment_001.mp3, segment_002.mp3, ... 与 segments.json 中 index 对应。
"""
import argparse, os
import json
import subprocess
import sys
from pathlib import Path

MIN_SECONDS = 1.0
MAX_SECONDS = 7.0


def probe_duration(path: Path) -> float:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=nw=1:nk=1", str(path)],
        capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"ffprobe 失败：{path} — {r.stderr.strip()}")
    return float(r.stdout.strip())


def fmt_srt(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def find_audio(audio_dir: Path, index: int):
    """按 index 找 segment_001.mp3 / segment_001.wav 等。"""
    for ext in ("mp3", "wav", "m4a", "flac"):
        p = audio_dir / f"segment_{index:03d}.{ext}"
        if p.exists():
            return p
    return None


def main():
    ap = argparse.ArgumentParser(description="核时长、生成 SRT、拼接音频")
    ap.add_argument("--segments", required=True, help="subtitle_rules.py 输出的 segments.json")
    ap.add_argument("--audio-dir", required=True, help="逐句音频目录")
    ap.add_argument("--output-srt", required=True)
    ap.add_argument("--concat-out", default=None, help="拼接后的完整 MP3 路径（可选）")
    ap.add_argument("--manifest", default=None, help="清单 json 输出路径（可选）")
    args = ap.parse_args()

    for target in (args.output_srt, args.concat_out, args.manifest):
        if target and Path(target).exists():
            sys.exit(f"输出已存在，请指定新路径：{target}")

    data = json.loads(Path(args.segments).read_text(encoding="utf-8"))
    segments = data["segments"]
    audio_dir = Path(args.audio_dir)

    entries, warnings = [], []
    missing_segments = [seg['index'] for seg in segments if find_audio(audio_dir, seg['index']) is None]
    if missing_segments:
        sys.exit(f"缺少音频片段，停止生成字幕：{missing_segments}")
    cursor = 0.0
    for seg in segments:
        idx = seg["index"]
        audio = find_audio(audio_dir, idx)
        if audio is None:
            sys.exit(f"第 {idx} 条缺少音频文件，停止生成字幕")
        dur = probe_duration(audio)
        if dur < MIN_SECONDS:
            warnings.append(f"第 {idx} 条时长 {dur:.2f}s < {MIN_SECONDS:.0f}s（闪烁风险）")
        if dur > MAX_SECONDS:
            warnings.append(f"第 {idx} 条时长 {dur:.2f}s > {MAX_SECONDS:.0f}s，建议拆条")
        entries.append({
            "index": idx,
            "text": seg["text"],
            "lines": seg["lines"],
            "audio": Path(os.path.relpath(audio)).as_posix(),
            "duration": round(dur, 3),
            "start": round(cursor, 3),
            "end": round(cursor + dur, 3),
        })
        cursor += dur

    # 写 SRT（字幕内容 = 原始 lines，保持 1~2 行）
    srt_lines = []
    for e in entries:
        srt_lines.append(str(e["index"]))
        srt_lines.append(f"{fmt_srt(e['start'])} --> {fmt_srt(e['end'])}")
        srt_lines.extend(e["lines"])
        srt_lines.append("")
    Path(args.output_srt).write_text("\n".join(srt_lines), encoding="utf-8")
    print(f"SRT 已生成：{args.output_srt}（{len(entries)} 条，总时长 {cursor:.2f}s）")

    # 拼接音频（先写 concat 列表，编码统一为 mp3）
    if args.concat_out:
        missing = [e for e in entries if not e["audio"].lower().endswith(".mp3")]
        if missing:
            warnings.append("存在非 mp3 音频，跳过拼接；请先统一转码为 mp3")
        else:
            list_file = audio_dir / "_concat_list.txt"
            if list_file.exists():
                sys.exit(f"拼接清单已存在，请先检查：{list_file}")
            list_file.write_text(
                "\n".join("file '"+Path(os.path.relpath(e['audio'],audio_dir)).as_posix().replace("'","'\\''")+"'" for e in entries), encoding="utf-8"
            )
            r = subprocess.run(
                ["ffmpeg", "-n", "-f", "concat", "-safe", "0", "-i", str(list_file),
                 "-c", "copy", str(args.concat_out)],
                capture_output=True, text=True,
            )
            if r.returncode == 0:
                print(f"完整配音已拼接：{args.concat_out}")
            else:
                warnings.append(f"ffmpeg 拼接失败：{r.stderr.strip()[:200]}")

    if args.manifest:
        manifest = {
            "source_segments": Path(os.path.relpath(args.segments)).as_posix(),
            "total_duration": round(cursor, 3),
            "entries": entries,
            "warnings": warnings,
        }
        Path(args.manifest).write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"清单已生成：{args.manifest}")

    for w in warnings:
        print(f"  [警告] {w}")


if __name__ == "__main__":
    main()

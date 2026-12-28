#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
字幕断句 + 标点清洗（零依赖，Python 3）
把纯净配音逐字稿切成一条条字幕，输出 segments.json。
断句规则见下方 PROFILES。

用法：
  python subtitle_rules.py --input 逐字稿.txt --output segments.json
  python subtitle_rules.py --input 逐字稿.txt --output segments.json --max-chars 20 --max-seconds 7
"""
import argparse, os
import json
import re
import sys
from pathlib import Path

# ---------- 两套标准（默认横屏，用户明确说竖屏才切换） ----------
PROFILES = {
    "horizontal": {"max_chars": 16, "max_lines": 1, "rate": 4.5, "label": "横屏（默认）：单行 ≤16 字"},
    "vertical":   {"max_chars": 20, "max_lines": 2, "rate": 4.0, "label": "竖屏：≤20 字/行，最多 2 行"},
}
DEFAULT_PROFILE = "horizontal"
MAX_SEG_SECONDS = 7.0   # 单条最长秒数
MIN_SEG_SECONDS = 1.0   # 单条最短秒数

# 断句标点：这些之后可以断
BREAK_PUNCT = set("。！？!?；;…")
# 软断句：逗号可作为断句候选（字数超限时用），但本身从字幕文本中删除
SOFT_BREAK = set("，,")
# 顿号：列举内部，不断开
NO_BREAK = set("、")
# 无标点可断时，优先在这些词之前断开（语义边界，避免拆词）
BOUNDARY_BEFORE = set("和与或但而则把被在从向对给让使并以及还就都也")
# 从字幕中删除的标点
DROP_PUNCT = set("。，,；;")
# 保留的标点（全角）
KEEP_PUNCT = set("？！：、…—《》「」『』“”‘’（）()")

# 冒号保留场景：时间（10:30）与介绍/日期说明标签
COLON_INTRO_LABELS = ("时间", "日期", "地点", "说明", "提示", "注意", "来源", "主持", "嘉宾", "记者", "标注")


def clean_line(s: str, keep_colon: bool, keep_marks: bool = False) -> str:
    """清洗单行字幕：删句号逗号分号，保留问号叹号顿号等。
    keep_marks=True 时用 '|' 标出原标点断句点，供竖屏两行找断点（'、' 不标记）。"""
    out = []
    for i, ch in enumerate(s):
        if ch in DROP_PUNCT:
            if keep_marks and ch in SOFT_BREAK:
                out.append("|")
            continue
        if ch == "：" or ch == ":":
            prev = s[i - 1] if i > 0 else ""
            nxt = s[i + 1] if i + 1 < len(s) else ""
            is_time = prev.isdigit() and nxt.isdigit()
            is_intro = any(prev.endswith(lbl) for lbl in COLON_INTRO_LABELS)
            if keep_colon or is_time or is_intro:
                out.append(ch)  # 时间保留半角 ':'，介绍标签保留原样（全角）
            continue
        out.append(ch)
    return "".join(out).strip()


def strip_marks(s: str) -> str:
    return s.replace("|", "").strip()


def visible_len(s: str) -> int:
    """字幕可见字数（不含被删的标点）。"""
    return len(clean_line(s, keep_colon=True))


def split_into_candidates(text: str):
    """先按硬标点切成候选句，再按逗号把过长句切成可管理的块。"""
    paragraphs = [p.strip() for p in re.split(r"[\n\r]+", text) if p.strip()]
    candidates = []
    for para in paragraphs:
        buf = ""
        for ch in para:
            buf += ch
            if ch in BREAK_PUNCT and visible_len(buf) >= 4:
                candidates.append(buf.strip())
                buf = ""
        if buf.strip():
            candidates.append(buf.strip())
    return candidates


def layout_lines(raw: str, max_chars: int, max_lines: int):
    """把一段原始文本排成字幕：横屏强制 1 行；竖屏优先 1 行、最多 2 行。返回 (lines, warnings)。"""
    warnings = []
    marked = clean_line(raw, keep_colon=True, keep_marks=True)  # 逗号/句末标点位置标为 '|'
    text = strip_marks(marked)
    n = len(text)
    if n == 0:
        return [], warnings

    if n <= max_chars:
        return [text], warnings

    if max_lines >= 2 and n <= max_chars * 2:
        # 竖屏：只在标记出的标点处断（顿号绝不断），优先靠近中点
        mid = n // 2
        candidates = []  # (cleaned_pos, marked_pos)
        cleaned_pos = 0
        for j, ch in enumerate(marked):
            if ch == "|":
                candidates.append((cleaned_pos, j + 1))
            else:
                cleaned_pos += 1
        valid = [(c, m) for c, m in candidates if 3 <= c <= n - 3]
        if valid:
            c, m = min(valid, key=lambda x: abs(x[0] - mid))
            return [strip_marks(marked[:m]), strip_marks(marked[m:])], warnings
        # 无标点断点：优先在语义边界词前断开，其次靠近中点；避开顿号两侧
        clean_chars = [(ch, j) for j, ch in enumerate(marked) if ch != "|"]
        boundary_positions = [
            i for i in range(3, min(len(clean_chars), n - 2))
            if clean_chars[i][0] in BOUNDARY_BEFORE
            and clean_chars[i - 1][0] not in NO_BREAK
        ]
        if boundary_positions:
            i = min(boundary_positions, key=lambda x: abs(x - mid))
            m = clean_chars[i][1]
            return [strip_marks(marked[:m]), strip_marks(marked[m:])], warnings
        for i in range(mid, 2, -1):
            if i >= len(clean_chars):
                continue
            prev_ch = clean_chars[i - 1][0]
            cur_ch = clean_chars[i][0]
            if prev_ch not in NO_BREAK and cur_ch not in NO_BREAK:
                m = clean_chars[i][1]
                warnings.append(f"第 {len(clean_chars)} 字条无标点断点，按近似中点断行，请人工复核是否拆词")
                return [strip_marks(marked[:m]), strip_marks(marked[m:])], warnings

    # 横屏超限 / 竖屏超两行容量：提示 Agent 拆分，不静默硬切
    limit = max_chars if max_lines == 1 else max_chars * max_lines
    unit = "单行上限" if max_lines == 1 else "两行容量"
    warnings.append(f"字幕过长（{n} 字 / {unit} {limit} 字），需拆成多条：{text[:40]}…")
    return [text], warnings


def estimate_seconds(text: str, rate: float) -> float:
    return max(len(text) / rate, MIN_SEG_SECONDS)


def build_segments(text: str, max_chars: int, max_lines: int, max_seconds: float, rate: float):
    candidates = split_into_candidates(text)
    segments, warnings = [], []
    char_capacity = max_chars * max_lines  # 横屏=16，竖屏=40

    # 超容量（字数或时长）的候选句，按逗号软断；逗号不足时按顿号/标点断
    expanded = []
    for cand in candidates:
        clean = clean_line(cand, keep_colon=True)
        est = estimate_seconds(clean, rate)
        if len(clean) <= char_capacity and est <= max_seconds:
            expanded.append(cand)
            continue
        parts, buf = [], ""
        for ch in cand:
            buf += ch
            seg_len = len(clean_line(buf, keep_colon=True))
            at_soft = ch in SOFT_BREAK and seg_len >= 4
            at_hard = ch in BREAK_PUNCT and seg_len >= 4
            at_capacity = seg_len >= char_capacity
            if at_soft or at_hard or at_capacity:
                parts.append(buf.strip())
                buf = ""
        if buf.strip():
            parts.append(buf.strip())
        if len(parts) > 1:
            reason = []
            if len(clean) > char_capacity:
                reason.append(f"{len(clean)} 字超 {char_capacity} 字容量")
            if est > max_seconds:
                reason.append(f"{est:.1f}s 超 {max_seconds:.0f}s")
            warnings.append(f"{'、'.join(reason)}，已拆为 {len(parts)} 条：{clean[:30]}…")
        expanded.extend(parts)

    for i, raw in enumerate(expanded, 1):
        lines, w = layout_lines(raw, max_chars, max_lines)
        warnings.extend(w)
        if not lines:
            continue
        joined = " ".join(lines)
        est = estimate_seconds(joined, rate)
        if est < MIN_SEG_SECONDS:
            warnings.append(f"第 {i} 条估算 {est:.1f}s，短于 {MIN_SEG_SECONDS:.0f}s，建议与相邻条合并")
        segments.append({
            "index": i,
            "lines": lines,
            "text": joined,          # 逐句 TTS 用这段
            "chars": len(joined),
            "estimated_seconds": round(est, 2),
        })
    return segments, warnings


def main():
    ap = argparse.ArgumentParser(description="字幕断句与标点清洗（默认横屏，竖屏需显式 --profile vertical）")
    ap.add_argument("--input", required=True, help="逐字稿 txt 路径")
    ap.add_argument("--output", required=True, help="segments.json 输出路径")
    ap.add_argument("--profile", choices=list(PROFILES), default=DEFAULT_PROFILE,
                    help="horizontal=横屏单行≤16字（默认）；vertical=竖屏≤20字/行最多2行")
    ap.add_argument("--max-chars", type=int, default=None, help="覆盖每行字数")
    ap.add_argument("--max-lines", type=int, default=None, help="覆盖行数")
    ap.add_argument("--max-seconds", type=float, default=MAX_SEG_SECONDS)
    ap.add_argument("--rate", type=float, default=None, help="语速（字/秒），仅用于估算")
    ap.add_argument("--keep-all-colons", action="store_true", help="保留所有冒号（默认按 Netflix 规则）")
    args = ap.parse_args()

    prof = PROFILES[args.profile]
    max_chars = args.max_chars if args.max_chars is not None else prof["max_chars"]
    max_lines = args.max_lines if args.max_lines is not None else prof["max_lines"]
    rate = args.rate if args.rate is not None else prof["rate"]

    text = Path(args.input).read_text(encoding="utf-8").strip()
    if not text:
        print("输入文件为空", file=sys.stderr)
        sys.exit(1)

    segments, warnings = build_segments(text, max_chars, max_lines, args.max_seconds, rate)

    out = {
        "source": Path(os.path.relpath(args.input)).as_posix(),
        "profile": args.profile,
        "profile_label": prof["label"],
        "rules": {
            "max_chars_per_line": max_chars,
            "max_lines": max_lines,
            "max_seconds": args.max_seconds,
            "min_seconds": MIN_SEG_SECONDS,
            "speech_rate_chars_per_second": rate,
            "keep_all_colons": args.keep_all_colons,
        },
        "segments": segments,
        "warnings": warnings,
    }
    Path(args.output).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[{prof['label']}] 生成 {len(segments)} 条字幕，警告 {len(warnings)} 条 → {args.output}")
    for w in warnings[:10]:
        print(f"  [警告] {w}")


if __name__ == "__main__":
    main()

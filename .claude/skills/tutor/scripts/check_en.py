#!/usr/bin/env python3
"""英文版门禁：英文版和中文原版结构一致、没有漏译、没有被压缩。

Usage:
    python3 check_en.py <zh_path> <en_path> [--allow-cjk N]

两个参数同为文件，或同为目录（目录按同名 .md 配对，例如 teach/ 对 teach.en/）。
中文版是源头，内容门禁（verify_teach.py 等）在中文版上跑；本脚本只查翻译这一步：

  FAIL  缺文件；标题层级和数量不同；§ 编号、KP-X.Y、Arc N、课件页码 Ln pN 的集合不同；
        图片和链接目标不同；代码块、mermaid 块、表格行数不同；公式（$…$ / $$…$$）不同；
        提示块开头的 emoji 序列不同；代码块和公式之外还留着中文（超过 --allow-cjk 个字）。
  WARN  英文字符数不到中文的 1.5 倍（正常翻译约 2.5–3.5 倍），可能被压缩或漏段。

退出码：有 FAIL 为 1，否则 0。
"""

import re
import sys
from collections import Counter
from pathlib import Path

CJK_RE = re.compile(r"[㐀-䶿一-鿿]")
FENCE_RE = re.compile(r"^(```|~~~)[^\n]*\n.*?^\1\s*$", re.M | re.S)
MATH_BLOCK_RE = re.compile(r"\$\$.+?\$\$", re.S)
MATH_INLINE_RE = re.compile(r"(?<![\\$])\$(?!\$)([^$\n]+?)\$")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$", re.M)
SEC_RE = re.compile(r"§\s*\d+(?:\.\d+)*")
KP_RE = re.compile(r"KP-\d+(?:\.\d+)*")
ARC_RE = re.compile(r"\bArc\s+\d+")
PAGE_RE = re.compile(r"\bL\d+\s*p\.?\s*\d+(?:\s*[-–]\s*\d+)?")
IMG_RE = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
LINK_RE = re.compile(r"(?<!!)\[[^\]]*\]\(([^)\s]+)")
BQ_EMOJI_RE = re.compile(r"^>\s*([\u2190-\u2bff\U0001f000-\U0001faff])", re.M)


def strip_code_and_math(text: str) -> str:
    text = FENCE_RE.sub("", text)
    text = MATH_BLOCK_RE.sub("", text)
    return MATH_INLINE_RE.sub("", text)


def norm_page(ref: str) -> str:
    return re.sub(r"\s+|p\.", lambda m: "p" if m.group(0) == "p." else "", ref)


def features(text: str) -> dict:
    fences = FENCE_RE.findall(text)
    blocks = [m.group(0) for m in FENCE_RE.finditer(text)]
    body = FENCE_RE.sub("", text)
    return {
        "标题层级": [len(h) for h, _ in HEADING_RE.findall(body)],
        "§ 编号": sorted(set(re.sub(r"\s", "", x) for x in SEC_RE.findall(body))),
        "KP 编号": sorted(set(KP_RE.findall(body))),
        "Arc 编号": sorted(set(re.sub(r"\s+", " ", x) for x in ARC_RE.findall(body))),
        "课件页码": sorted(set(norm_page(x) for x in PAGE_RE.findall(body))),
        "图片": IMG_RE.findall(body),
        "链接": [t for t in LINK_RE.findall(body) if not t.startswith("http")],
        "代码块数": len(fences),
        "mermaid 块数": sum(1 for b in blocks if b.startswith(("```mermaid", "~~~mermaid"))),
        "表格行数": sum(1 for ln in body.splitlines() if ln.lstrip().startswith("|")),
        "公式": sorted(Counter(MATH_BLOCK_RE.findall(body) +
                              MATH_INLINE_RE.findall(MATH_BLOCK_RE.sub("", body))).elements()),
        "提示块 emoji": BQ_EMOJI_RE.findall(body),
    }


def check_pair(zh: Path, en: Path, allow_cjk: int) -> tuple[list, list]:
    fails, warns = [], []
    zt, et = zh.read_text(encoding="utf-8"), en.read_text(encoding="utf-8")
    fz, fe = features(zt), features(et)
    for key in fz:
        if fz[key] != fe[key]:
            a, b = fz[key], fe[key]
            if isinstance(a, list):
                only_zh = list((Counter(map(str, a)) - Counter(map(str, b))).elements())[:5]
                only_en = list((Counter(map(str, b)) - Counter(map(str, a))).elements())[:5]
                detail = f"中文 {len(a)} / 英文 {len(b)}"
                if only_zh or only_en:
                    detail += f"；只在中文 {only_zh}；只在英文 {only_en}"
                elif a != b:
                    detail += "；顺序不同"
            else:
                detail = f"中文 {a} / 英文 {b}"
            fails.append(f"{key}不一致：{detail}")
    residue = CJK_RE.findall(strip_code_and_math(et))
    if len(residue) > allow_cjk:
        lines = [ln.strip()[:60] for ln in strip_code_and_math(et).splitlines() if CJK_RE.search(ln)][:3]
        fails.append(f"英文版还有 {len(residue)} 个中文字（代码和公式之外），例：{lines}")
    zc, ec = len(strip_code_and_math(zt)), len(strip_code_and_math(et))
    if zc and ec < 1.5 * zc and len(CJK_RE.findall(zt)) > 200:
        warns.append(f"英文 {ec} 字符，中文 {zc} 字符，比例 {ec / zc:.1f}，可能被压缩或漏段")
    return fails, warns


def main() -> int:
    args = sys.argv[1:]
    allow = 0
    if "--allow-cjk" in args:
        i = args.index("--allow-cjk")
        allow = int(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2:
        print(__doc__)
        return 2
    zh, en = Path(args[0]), Path(args[1])
    if zh.is_dir():
        pairs, missing = [], []
        for z in sorted(zh.glob("*.md")):
            e = en / z.name
            (pairs.append((z, e)) if e.exists() else missing.append(z.name))
    else:
        pairs, missing = ([(zh, en)], []) if en.exists() else ([], [zh.name])

    n_fail = 0
    for name in missing:
        print(f"✗ 缺英文版：{name}")
        n_fail += 1
    for z, e in pairs:
        fails, warns = check_pair(z, e, allow)
        mark = "✗" if fails else ("!" if warns else "✓")
        print(f"{mark} {e.name}")
        for f in fails:
            print(f"    FAIL {f}")
        for w in warns:
            print(f"    WARN {w}")
        n_fail += bool(fails)
    print(f"\n{len(pairs)} 对文件，{n_fail} 个不通过")
    return 1 if n_fail else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Compare English AsciiDoc section structure with Chinese Markdown files.

Checks, per chapter:
- every English H2 (==) maps to one Chinese .md file;
- English H3 (===) count equals Chinese H2 count;
- English H4 (====) count equals Chinese H3 count.

Read-only. Usage: python -I script/compare_structure.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EN = ROOT / "en"

MAPPING = {
    "preface": "qian-yan",
    "overview": "di-1-zhang-gai-shu",
    "tools": "di-2-zhang-gong-ju",
    "working-copy": "di-3-zhang-gong-zuo-fu-ben",
    "structure": "di-4-zhang-wen-dang-mu-lu-jie-gou",
    "doc-build": "di-5-zhang-freebsd-wen-dang-gou-jian-guo-cheng",
    "asciidoctor-primer": "di-6-zhang-asciidoctor-ru-men",
    "rosetta": "di-7-zhang-luo-sai-ta-shi-bei",
    "translations": "di-8-zhang-fan-yi",
    "po-translations": "di-9-zhang-po-fan-yi",
    "weblate": "di-10-zhang-weblate-fan-yi",
    "manual-pages": "di-11-zhang-shou-ce-ye",
    "writing-style": "di-12-zhang-xie-zuo-feng-ge",
    "editor-config": "di-13-zhang-bian-ji-qi-pei-zhi",
    "trademarks": "di-14-zhang-shang-biao",
    "see-also": "di-15-zhang-ling-qing-can-yue",
    "examples": "fu-lu-a.-shi-li",
}


def adoc_headings(path: Path) -> tuple[list[str], int, int]:
    """Return H2 titles plus H3/H4 counts, ignoring literal/listing blocks."""
    h2: list[str] = []
    h3 = h4 = 0
    delim: str | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if delim is None:
            if stripped in {"----", "...."}:
                delim = stripped
                continue
            if line.startswith("===== "):
                continue
            if line.startswith("==== "):
                h4 += 1
            elif line.startswith("=== "):
                h3 += 1
            elif line.startswith("== "):
                h2.append(line[3:].strip())
        elif stripped == delim:
            delim = None
    return h2, h3, h4


def zh_files(directory: Path) -> list[Path]:
    return sorted(
        (p for p in directory.glob("*.md") if p.name != "README.md"),
        key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r"[.\-]", p.name)],
    )


def zh_heading_counts(directory: Path) -> tuple[int, int]:
    h2 = h3 = 0
    for path in zh_files(directory):
        for line in path.read_text(encoding="utf-8").splitlines():
            if re.match(r"^#### ", line):
                continue
            if re.match(r"^### ", line):
                h3 += 1
            elif re.match(r"^## ", line):
                h2 += 1
    return h2, h3


def main() -> int:
    total_errors = 0
    for en_name, zh_name in MAPPING.items():
        en_path = EN / en_name / "_index.adoc"
        zh_dir = ROOT / zh_name
        if not en_path.exists():
            print(f"[MISS] en source missing: {en_path}")
            total_errors += 1
            continue
        if not zh_dir.is_dir():
            print(f"[MISS] zh directory missing: {zh_dir}")
            total_errors += 1
            continue
        h2, en_h3, en_h4 = adoc_headings(en_path)
        files = zh_files(zh_dir)
        zh_h2, zh_h3 = zh_heading_counts(zh_dir)
        ok = len(h2) == len(files) and en_h3 == zh_h2 and en_h4 == zh_h3
        if not ok:
            total_errors += 1
        status = "OK" if ok else "DIFF"
        print(
            f"{status:4} {en_name:22} "
            f"en H2={len(h2):2}/H3={en_h3:2}/H4={en_h4:2}  "
            f"zh files={len(files):2}/H2={zh_h2:2}/H3={zh_h3:2}"
        )
        if not ok:
            for i, title in enumerate(h2, 1):
                print(f"      EN H2 {i:2}: {title}")
            for f in files:
                first = f.read_text(encoding="utf-8").splitlines()[0]
                print(f"      ZH     : {f.name}  {first}")
    print()
    print(f"Total structure mismatches: {total_errors}")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())

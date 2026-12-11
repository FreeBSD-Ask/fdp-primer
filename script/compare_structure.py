#!/usr/bin/env python3
"""Compare English AsciiDoc H2 sections with Chinese per-section Markdown files.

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


def adoc_h2(path: Path) -> list[str]:
    """Return H2 titles (== ...) outside literal/listing blocks."""
    titles: list[str] = []
    delim: str | None = None
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        stripped = line.strip()
        if delim is None:
            if stripped in {"----", "...."}:
                delim = stripped
                continue
            if stripped.startswith("[source") or stripped.startswith("[.programlisting"):
                continue
            if line.startswith("== ") and not line.startswith("=== "):
                titles.append(line[3:].strip())
        else:
            if stripped == delim:
                delim = None
    return titles


def zh_files(directory: Path) -> list[Path]:
    return sorted(
        (p for p in directory.glob("*.md") if p.name != "README.md"),
        key=lambda p: [int(x) if x.isdigit() else x for x in re.split(r"[.\-]", p.name)],
    )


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
        h2 = adoc_h2(en_path)
        files = zh_files(zh_dir)
        status = "OK" if len(h2) == len(files) else "DIFF"
        if status != "OK":
            total_errors += 1
        print(f"{status:4} {en_name:22} en H2={len(h2):2}  zh files={len(files):2}")
        if status != "OK":
            for i, title in enumerate(h2, 1):
                print(f"      EN {i:2}: {title}")
            for f in files:
                first = f.read_text(encoding="utf-8").splitlines()[0]
                print(f"      ZH   : {f.name}  {first}")
    print()
    print(f"Total structure mismatches: {total_errors}")
    return 1 if total_errors else 0


if __name__ == "__main__":
    sys.exit(main())

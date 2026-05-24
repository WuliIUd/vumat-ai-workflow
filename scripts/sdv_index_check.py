"""SDV in/out index consistency checker for Abaqus VUMAT sources.

Catches the classic bug where stateOld(:,k) is READ at one index but
stateNew(:,k) is WRITTEN at a different index, silently dropping the
state and causing downstream exp(-ER/T) to evaluate 0/0 -> NaN.

Usage:
    python scripts/sdv_index_check.py src/vumat_rht_aac.f90
"""
from __future__ import annotations

import re
import sys
from collections import defaultdict
from pathlib import Path

READ_RE  = re.compile(r"stateOld\s*\(\s*[^,]+,\s*([^)]+)\)", re.IGNORECASE)
WRITE_RE = re.compile(r"stateNew\s*\(\s*[^,]+,\s*([^)]+)\)", re.IGNORECASE)


def scan(path: Path) -> int:
    text = path.read_text(encoding="utf-8", errors="ignore")
    reads:  dict[str, list[int]] = defaultdict(list)
    writes: dict[str, list[int]] = defaultdict(list)

    for lineno, line in enumerate(text.splitlines(), 1):
        stripped = line.lstrip()
        if stripped.startswith("!") or stripped.startswith("C"):
            continue
        for m in READ_RE.finditer(line):
            reads[m.group(1).strip()].append(lineno)
        for m in WRITE_RE.finditer(line):
            writes[m.group(1).strip()].append(lineno)

    issues = 0
    only_read  = sorted(set(reads) - set(writes))
    only_write = sorted(set(writes) - set(reads))

    if only_read:
        issues += len(only_read)
        print(f"[WARN] SDV indices read but never written back: {only_read}")
        for idx in only_read:
            print(f"       index {idx} -> lines {reads[idx]}")
    if only_write:
        issues += len(only_write)
        print(f"[WARN] SDV indices written but never read: {only_write}")
        for idx in only_write:
            print(f"       index {idx} -> lines {writes[idx]}")

    if not issues:
        print(f"[ OK ] {path}: SDV index usage is balanced "
              f"({len(reads)} indices, {sum(len(v) for v in reads.values())} reads, "
              f"{sum(len(v) for v in writes.values())} writes)")
    return issues


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print(__doc__)
        return 2
    return scan(Path(argv[1]))


if __name__ == "__main__":
    sys.exit(main(sys.argv))

#!/usr/bin/env python3
"""Validate a ProteinGym substitution assay CSV before any comparison.

Columns are the verified ProteinGym archive format
(ASSAY_FORMAT.md): sequence, DMS Score, DMS Score Bin, mutant.
Checks: required columns, non-empty numeric scores, mutant labels
in substitution form (e.g. A101C) unless --allow-indel is given
for assays whose labels encode insertions/deletions differently.
Exit 0 prints the row count; exit 1 prints every problem found.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from pathlib import Path

REQUIRED = ["sequence", "DMS Score", "DMS Score Bin", "mutant"]
SUBSTITUTION_RE = re.compile(r"^[A-Z][0-9]+[A-Z]$")


def check(path: Path, allow_indel: bool = False) -> list[str]:
    if not path.is_file():
        return [f"input file not found: {path}"]
    problems: list[str] = []
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        missing = [c for c in REQUIRED if c not in header]
        if missing:
            return [f"missing required columns: {missing}"]
        rows = list(reader)
    if not rows:
        return ["assay CSV has no data rows"]
    for number, row in enumerate(rows, start=2):
        if not (row.get("sequence") or "").strip():
            problems.append(f"row {number}: empty sequence")
        for column in ("DMS Score", "DMS Score Bin"):
            raw = (row.get(column) or "").strip()
            try:
                float(raw)
            except ValueError:
                problems.append(f"row {number}: {column} is not numeric: {raw!r}")
        mutant = (row.get("mutant") or "").strip()
        if not mutant:
            problems.append(f"row {number}: empty mutant")
        elif not allow_indel and not SUBSTITUTION_RE.match(mutant):
            problems.append(f"row {number}: mutant {mutant!r} is not substitution form (use --allow-indel otherwise)")
    return problems


def count_rows(path: Path) -> int:
    with path.open(newline="", encoding="utf-8") as handle:
        return sum(1 for _ in csv.DictReader(handle))


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate a ProteinGym substitution assay CSV.")
    parser.add_argument("csv_path", help="Assay CSV with sequence/DMS Score/DMS Score Bin/mutant columns")
    parser.add_argument("--allow-indel", action="store_true", help="Accept non-substitution mutant labels")
    args = parser.parse_args()

    path = Path(args.csv_path)
    problems = check(path, allow_indel=args.allow_indel)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print(f"OK: assay CSV valid ({count_rows(path)} data rows).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

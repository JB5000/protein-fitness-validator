#!/usr/bin/env python3
"""Validate per-assay metric rows before the failure guide (METRICS.md).

Expects a CSV with assay, predictor, spearman, n_mutations,
coverage and failure_note — the output shape fixed in METRICS.md.
Checks: one row per assay/predictor pair, Spearman within
[-1, 1], integer mutation counts >= 0, coverage within [0, 1].
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

REQUIRED = ["assay", "predictor", "spearman", "n_mutations", "coverage", "failure_note"]


def check(path: Path) -> list[str]:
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
        return ["metric rows file has no data rows"]
    seen: set[tuple[str, str]] = set()
    for number, row in enumerate(rows, start=2):
        assay = (row.get("assay") or "").strip()
        predictor = (row.get("predictor") or "").strip()
        if not assay:
            problems.append(f"row {number}: empty assay")
        if not predictor:
            problems.append(f"row {number}: empty predictor")
        pair = (assay, predictor)
        if pair in seen:
            problems.append(f"row {number}: duplicate assay/predictor pair {pair}")
        seen.add(pair)
        raw_spearman = (row.get("spearman") or "").strip()
        try:
            spearman = float(raw_spearman)
            if not (-1 <= spearman <= 1):
                problems.append(f"row {number}: spearman outside [-1, 1]: {spearman}")
        except ValueError:
            problems.append(f"row {number}: spearman is not numeric: {raw_spearman!r}")
        raw_n = (row.get("n_mutations") or "").strip()
        try:
            n_mutations = int(raw_n)
            if n_mutations < 0:
                problems.append(f"row {number}: n_mutations is negative: {n_mutations}")
        except ValueError:
            problems.append(f"row {number}: n_mutations is not an integer: {raw_n!r}")
        raw_cov = (row.get("coverage") or "").strip()
        try:
            coverage = float(raw_cov)
            if not (0 <= coverage <= 1):
                problems.append(f"row {number}: coverage outside [0, 1]: {coverage}")
        except ValueError:
            problems.append(f"row {number}: coverage is not numeric: {raw_cov!r}")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate per-assay metric rows (CSV).")
    parser.add_argument("csv_path", help="Metric rows CSV")
    args = parser.parse_args()

    problems = check(Path(args.csv_path))
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print("OK: metric rows satisfy the METRICS.md output shape.")
    return 0


if __name__ == "__main__":
    sys.exit(main())

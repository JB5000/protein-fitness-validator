#!/usr/bin/env python3
"""Summarise an assay CSV: row count, score range, bin counts.

Refuses invalid input: check_assay_csv.py runs first and any
problem raises ValueError before summarising. Prints the numbers
the freeze record states for the chosen assay (ASSAY_FORMAT.md).
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_assay_csv import check as _check_assay_csv


def summarize(path: Path) -> dict:
    problems = _check_assay_csv(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    scores = [float(row["DMS Score"]) for row in rows]
    bins = Counter((row.get("DMS Score Bin") or "").strip() for row in rows)
    return {
        "rows": len(rows),
        "score_min": min(scores) if scores else 0.0,
        "score_mean": statistics.fmean(scores) if scores else 0.0,
        "score_max": max(scores) if scores else 0.0,
        "bins": dict(sorted(bins.items())),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Summarise a ProteinGym assay CSV (validated first).")
    parser.add_argument("csv_path", help="Assay CSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.csv_path))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(f"rows: {summary['rows']}")
    print(f"dms_score_min: {summary['score_min']:.6f}")
    print(f"dms_score_mean: {summary['score_mean']:.6f}")
    print(f"dms_score_max: {summary['score_max']:.6f}")
    for label, count in summary["bins"].items():
        print(f"bin {label}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

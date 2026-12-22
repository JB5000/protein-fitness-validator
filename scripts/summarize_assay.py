#!/usr/bin/env python3
"""Summarise a validated assay CSV: row count, score range, bin counts.

Prints the numbers the freeze record states for the chosen assay
(ASSAY_FORMAT.md): data rows, DMS Score min/mean/max, and rows
per DMS Score Bin. Assumes check_assay_csv.py already passed.
"""

from __future__ import annotations

import argparse
import csv
import statistics
import sys
from collections import Counter
from pathlib import Path


def summarize(path: Path) -> dict:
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
    parser = argparse.ArgumentParser(description="Summarise a validated ProteinGym assay CSV.")
    parser.add_argument("csv_path", help="Validated assay CSV")
    args = parser.parse_args()

    summary = summarize(Path(args.csv_path))
    print(f"rows: {summary['rows']}")
    print(f"dms_score_min: {summary['score_min']:.6f}")
    print(f"dms_score_mean: {summary['score_mean']:.6f}")
    print(f"dms_score_max: {summary['score_max']:.6f}")
    for label, count in summary["bins"].items():
        print(f"bin {label}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

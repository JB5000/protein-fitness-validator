#!/usr/bin/env python3
"""Rows per predictor and mean coverage from validated metric rows.

Refuses invalid input: check_metric_rows.py runs first and any
problem raises ValueError before summarising. Counts only — no
predictor ranking is computed or printed (METRICS.md).
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_metric_rows import check as _check_metric_rows


def summarize(path: Path) -> dict[str, dict]:
    problems = _check_metric_rows(path)
    if problems:
        raise ValueError("; ".join(problems))
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    coverages: dict[str, list[float]] = defaultdict(list)
    for row in rows:
        coverages[(row.get("predictor") or "").strip()].append(float(row["coverage"]))
    result = {}
    for predictor in sorted(coverages):
        values = coverages[predictor]
        result[predictor] = {
            "rows": len(values),
            "mean_coverage": sum(values) / len(values),
        }
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Rows and mean coverage per predictor (validated first).")
    parser.add_argument("csv_path", help="Metric rows CSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.csv_path))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for predictor, stats in summary.items():
        print(f"{predictor}: rows={stats['rows']} mean_coverage={stats['mean_coverage']:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

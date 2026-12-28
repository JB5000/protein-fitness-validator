#!/usr/bin/env python3
"""Mean DMS Score per mutant kind in an assay CSV.

Kinds come from classify_mutants.py (derived from the mutant
label only). This summariser deliberately also accepts stop
labels, so it reads the mutant column itself rather than
requiring the substitution-only checker to pass; a missing
mutant column or non-numeric score refuses the run.
"""

from __future__ import annotations

import argparse
import csv
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from classify_mutants import classify_mutant


def summarize(path: Path) -> dict[str, dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if "mutant" not in (reader.fieldnames or []) or "DMS Score" not in (reader.fieldnames or []):
            raise ValueError("assay CSV needs mutant and DMS Score columns")
        rows = list(reader)
    if not rows:
        raise ValueError("assay CSV has no data rows")
    scores: dict[str, list[float]] = defaultdict(list)
    for number, row in enumerate(rows, start=2):
        try:
            score = float(row.get("DMS Score") or "")
        except ValueError:
            raise ValueError(f"row {number}: DMS Score is not numeric: {row.get('DMS Score')!r}") from None
        kind, _specific = classify_mutant(row.get("mutant") or "")
        scores[kind].append(score)
    return {
        kind: {"n": len(values), "mean_score": sum(values) / len(values)}
        for kind, values in sorted(scores.items())
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Mean DMS Score per mutant kind.")
    parser.add_argument("csv_path", help="Assay CSV")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.csv_path))
    except FileNotFoundError as exc:
        print(f"FAIL: input file not found: {exc.filename or exc}")
        return 1
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    for kind, stats in summary.items():
        print(f"{kind}: n={stats['n']} mean_score={stats['mean_score']:.6f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

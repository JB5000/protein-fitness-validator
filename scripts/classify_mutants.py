#!/usr/bin/env python3
"""Classify assay mutant labels into kinds derived from the label itself.

Kinds are read off the mutant string only (no invented amino-acid
groupings): synonymous (same residue), stop_gained (to a stop),
substitution (specific from->to replacement), and other
(unparseable labels, counted and listed by count). This is the
mutation-kind split the metric definitions (METRICS.md) refer
to, computed before any predictor comparison.
"""

from __future__ import annotations

import argparse
import csv
import re
import sys
from collections import Counter
from pathlib import Path

MUTANT_RE = re.compile(r"^([A-Z])(\d+)([A-Z\*])$")


def classify_mutant(mutant: str) -> tuple[str, str]:
    """Return (kind, specific_replacement) for one mutant label."""
    match = MUTANT_RE.match(mutant.strip())
    if not match:
        return "other", ""
    from_aa, _position, to_aa = match.groups()
    if to_aa == "*":
        return "stop_gained", f"{from_aa}->*"
    if from_aa == to_aa:
        return "synonymous", f"{from_aa}->{to_aa}"
    return "substitution", f"{from_aa}->{to_aa}"


def summarize(path: Path) -> dict:
    with path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        if "mutant" not in (reader.fieldnames or []):
            raise ValueError("assay CSV has no mutant column")
        rows = list(reader)
    kinds: Counter[str] = Counter()
    replacements: Counter[str] = Counter()
    for row in rows:
        kind, specific = classify_mutant(row.get("mutant") or "")
        kinds[kind] += 1
        if specific:
            replacements[specific] += 1
    return {"rows": len(rows), "kinds": dict(sorted(kinds.items())), "replacements": dict(sorted(replacements.items()))}


def main() -> int:
    parser = argparse.ArgumentParser(description="Count mutant kinds in an assay CSV.")
    parser.add_argument("csv_path", help="Assay CSV with a mutant column")
    args = parser.parse_args()

    try:
        summary = summarize(Path(args.csv_path))
    except FileNotFoundError as exc:
        print(f"FAIL: input file not found: {exc.filename or exc}")
        return 1
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    print(f"rows: {summary['rows']}")
    for kind, count in summary["kinds"].items():
        print(f"{kind}: {count}")
    for replacement, count in summary["replacements"].items():
        print(f"replacement {replacement}: {count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

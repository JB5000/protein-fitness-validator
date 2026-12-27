#!/usr/bin/env python3
"""Emit the draft freeze-record block for a substitution assay CSV.

Runs the assay checker, the score summariser and the mutant-kind
classifier, then prints the lines the freeze record will carry:
rows, bin counts and kind counts. Refuses invalid CSVs.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_assay_csv import check as _check_assay_csv
from classify_mutants import summarize as _summarize_kinds
from summarize_assay import summarize as _summarize_assay


def freeze_block(path: Path) -> str:
    problems = _check_assay_csv(path)
    if problems:
        raise ValueError("; ".join(problems))
    assay = _summarize_assay(path)
    kinds = _summarize_kinds(path)
    lines = ["## Freeze record (from validated assay CSV)", ""]
    lines.append(f"- rows: {assay['rows']}")
    for label, count in assay["bins"].items():
        lines.append(f"- bin {label}: {count}")
    for kind, count in kinds["kinds"].items():
        lines.append(f"- kind {kind}: {count}")
    lines.append("- checker: PASS")
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Print the protein freeze-record block from an assay CSV.")
    parser.add_argument("csv_path", help="Assay CSV (validated first)")
    args = parser.parse_args()

    try:
        print(freeze_block(Path(args.csv_path)))
    except ValueError as exc:
        print(f"FAIL: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

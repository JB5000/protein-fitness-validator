"""Direct tests for check_assay_csv.count_rows."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_assay_csv import count_rows  # noqa: E402

HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"


class CountRowsTests(unittest.TestCase):
    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "assay.csv"
        path.write_text(HEADER + body, encoding="utf-8")
        return path

    def test_header_only_counts_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(count_rows(self._write(tmp, "")), 0)

    def test_counts_every_data_row(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, '"AAAA",1.0,high,A1B\n"AAAB",2.0,low,A1C\n')
            self.assertEqual(count_rows(path), 2)

    def test_blank_lines_are_not_counted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, '"AAAA",1.0,high,A1B\n\n"AAAB",2.0,low,A1C\n')
            self.assertEqual(count_rows(path), 2)


if __name__ == "__main__":
    unittest.main()

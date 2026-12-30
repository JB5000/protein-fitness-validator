import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from classify_mutants import classify_mutant, summarize

HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"


class ClassifyMutantTests(unittest.TestCase):
    def test_kinds_from_label(self) -> None:
        self.assertEqual(classify_mutant("A101C"), ("substitution", "A->C"))
        self.assertEqual(classify_mutant("A101A"), ("synonymous", "A->A"))
        self.assertEqual(classify_mutant("W23*"), ("stop_gained", "W->*"))
        self.assertEqual(classify_mutant("101insAB"), ("other", ""))
        self.assertEqual(classify_mutant(""), ("other", ""))

    def test_summarize_counts_kinds_and_replacements(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                HEADER
                + "MKT,0.5,1,A101C\n"
                + "MKT,0.4,1,A102C\n"
                + "MKT,0.3,0,W23*\n"
                + "MKT,0.2,0,G5G\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["rows"], 4)
            self.assertEqual(summary["kinds"], {"stop_gained": 1, "substitution": 2, "synonymous": 1})
            self.assertEqual(summary["replacements"]["A->C"], 2)


class StrictLabelTests(unittest.TestCase):
    def test_whitespace_is_stripped_but_lowercase_is_other(self) -> None:
        self.assertEqual(classify_mutant(" A101C "), ("substitution", "A->C"))
        self.assertEqual(classify_mutant("a101c"), ("other", ""))
        self.assertEqual(classify_mutant("AA101C"), ("other", ""))
        self.assertEqual(classify_mutant("A101"), ("other", ""))
        self.assertEqual(classify_mutant("A101**"), ("other", ""))

    def test_summarize_header_only_counts_zero(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER, encoding="utf-8")
            self.assertEqual(summarize(path), {"rows": 0, "kinds": {}, "replacements": {}})

    def test_summarize_without_mutant_column_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text("sequence,DMS Score\nMKT,0.5\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class DuplicateAndCrlfTests(unittest.TestCase):
    def test_duplicate_rows_are_counted_twice(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER + "MKT,0.5,1,A101C\nMKT,0.5,1,A101C\n", encoding="utf-8")
            summary = summarize(path)
            self.assertEqual(summary["rows"], 2)
            self.assertEqual(summary["kinds"], {"substitution": 2})
            self.assertEqual(summary["replacements"], {"A->C": 2})

    def test_crlf_assay_summarizes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_bytes(b"sequence,DMS Score,DMS Score Bin,mutant\r\nMKT,0.5,1,W23*\r\n")
            summary = summarize(path)
            self.assertEqual(summary["rows"], 1)
            self.assertEqual(summary["kinds"], {"stop_gained": 1})


if __name__ == "__main__":
    unittest.main()

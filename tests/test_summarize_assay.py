import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_assay import summarize

HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"


class SummarizeAssayTests(unittest.TestCase):
    def test_summary_statistics_and_bins(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                HEADER
                + "MKT,0.0,0,A1C\n"
                + "MKT,1.0,1,A2C\n"
                + "MKT,2.0,1,A3C\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["rows"], 3)
            self.assertEqual(summary["score_min"], 0.0)
            self.assertAlmostEqual(summary["score_mean"], 1.0)
            self.assertEqual(summary["score_max"], 2.0)
            self.assertEqual(summary["bins"], {"0": 1, "1": 2})

    def test_empty_csv_gives_zeroes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER, encoding="utf-8")
            summary = summarize(path)
            self.assertEqual(summary["rows"], 0)
            self.assertEqual(summary["score_mean"], 0.0)
            self.assertEqual(summary["bins"], {})


if __name__ == "__main__":
    unittest.main()

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_by_kind import summarize

HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"


class SummarizeByKindTests(unittest.TestCase):
    def test_mean_score_per_kind(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                HEADER
                + "MKT,1.0,1,A101C\n"
                + "MKT,3.0,1,A102C\n"
                + "MKT,0.5,0,A103A\n"
                + "MKT,-1.0,0,W23*\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["substitution"], {"n": 2, "mean_score": 2.0})
            self.assertEqual(summary["synonymous"], {"n": 1, "mean_score": 0.5})
            self.assertEqual(summary["stop_gained"], {"n": 1, "mean_score": -1.0})

    def test_non_numeric_score_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER + "MKT,oops,1,A101C\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()

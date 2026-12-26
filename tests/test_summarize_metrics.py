import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_metrics import summarize

HEADER = "assay,predictor,spearman,n_mutations,coverage,failure_note\n"


class SummarizeMetricsTests(unittest.TestCase):
    def test_rows_and_mean_coverage_per_predictor(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.csv"
            path.write_text(
                HEADER
                + "A1,ESM1v,0.4,245,0.9,note\n"
                + "A2,ESM1v,0.3,100,0.7,note\n"
                + "A1,EVE,0.5,245,1.0,note\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["ESM1v"]["rows"], 2)
            self.assertAlmostEqual(summary["ESM1v"]["mean_coverage"], 0.8)
            self.assertEqual(summary["EVE"]["rows"], 1)

    def test_out_of_range_value_raises(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.csv"
            path.write_text(HEADER + "A1,ESM1v,1.5,245,0.9,note\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()

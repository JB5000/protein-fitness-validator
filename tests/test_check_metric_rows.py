import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_metric_rows import check

HEADER = "assay,predictor,spearman,n_mutations,coverage,failure_note\n"
GOOD = "GLPA_HUMAN_Elazar_2016,ESM1v,0.42,245,0.98,bins hold\n"


def write(directory: str, body: str) -> Path:
    path = Path(directory) / "metrics.csv"
    path.write_text(HEADER + body, encoding="utf-8")
    return path


class CheckMetricRowsTests(unittest.TestCase):
    def test_valid_rows_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(check(write(tmp, GOOD)), [])

    def test_out_of_range_values_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "A,P1,1.5,-3,1.2,note\n")
            problems = check(path)
            self.assertTrue(any("spearman outside" in p for p in problems))
            self.assertTrue(any("n_mutations is negative" in p for p in problems))
            self.assertTrue(any("coverage outside" in p for p in problems))

    def test_duplicate_pair_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, GOOD + GOOD)
            self.assertTrue(any("duplicate assay/predictor" in p for p in check(path)))


if __name__ == "__main__":
    unittest.main()

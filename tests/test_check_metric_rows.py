import subprocess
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


class CheckMetricRowsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "check_metric_rows.py"), str(path)],
                capture_output=True, text=True,
            )

    def test_cli_success_exact_message(self) -> None:
        result = self._run_cli(GOOD)
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: metric rows satisfy the METRICS.md output shape.")

    def test_cli_out_of_range_fails(self) -> None:
        result = self._run_cli("A,P1,1.5,-3,1.2,note\n")
        self.assertEqual(result.returncode, 1)
        self.assertIn("spearman outside", result.stdout)
        self.assertIn("coverage outside", result.stdout)



class MetricBoundsEdgeTests(unittest.TestCase):
    HEADER = "assay,predictor,spearman,n_mutations,coverage,failure_note\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "metrics.csv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_inclusive_bounds_are_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "A1,P1,1,10,1,note\nA2,P1,-1,10,0,note\n")
            self.assertEqual(check(path), [])

    def test_nan_spearman_is_outside_the_range(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "A1,P1,nan,10,0.5,note\n")
            problems = check(path)
            self.assertTrue(any("spearman outside [-1, 1]: nan" in p for p in problems))

    def test_signed_mutation_count_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "A1,P1,0.5,+5,0.5,note\n")
            self.assertEqual(check(path), [])


if __name__ == "__main__":
    unittest.main()

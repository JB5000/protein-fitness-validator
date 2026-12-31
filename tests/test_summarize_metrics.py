import subprocess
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


class SummarizeMetricsCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.csv"
            path.write_text(HEADER + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_metrics.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_rows_and_mean_coverage(self) -> None:
        result = self._run_cli(
            "A1,ESM1v,0.4,245,0.9,note\nA2,ESM1v,0.3,100,0.7,note\nA1,EVE,0.5,245,1.0,note\n"
        )
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            set(result.stdout.splitlines()),
            {"ESM1v: rows=2 mean_coverage=0.8000", "EVE: rows=1 mean_coverage=1.0000"},
        )

    def test_cli_out_of_range_fails(self) -> None:
        result = self._run_cli("A1,ESM1v,1.5,245,0.9,note\n")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class PredictorToleranceTests(unittest.TestCase):
    def test_padded_predictor_names_count_together(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "metrics.csv"
            path.write_text(
                "assay,predictor,spearman,n_mutations,coverage,failure_note\n"
                "A1, ESA ,0.5,10,0.5,note\n"
                "A2,ESA,0.5,10,0.7,note\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(list(summary), ["ESA"])
            self.assertEqual(summary["ESA"]["rows"], 2)
            self.assertAlmostEqual(summary["ESA"]["mean_coverage"], 0.6)


if __name__ == "__main__":
    unittest.main()

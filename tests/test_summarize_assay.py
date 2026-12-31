import subprocess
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

    def test_empty_csv_is_refused_by_the_guard(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeAssayCliTests(unittest.TestCase):
    def _run_cli(self, body: str) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER + body, encoding="utf-8")
            return subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_assay.py"), str(path)],
                capture_output=True,
                text=True,
            )

    def test_cli_prints_statistics_and_bins(self) -> None:
        result = self._run_cli("MKT,0.0,0,A1C\nMKT,1.0,1,A2C\nMKT,2.0,1,A3C\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(
            result.stdout.splitlines(),
            [
                "rows: 3",
                "dms_score_min: 0.000000",
                "dms_score_mean: 1.000000",
                "dms_score_max: 2.000000",
                "bin 0: 1",
                "bin 1: 2",
            ],
        )

    def test_cli_empty_csv_fails(self) -> None:
        result = self._run_cli("")
        self.assertEqual(result.returncode, 1)
        self.assertTrue(result.stdout.startswith("FAIL:"))



class BinLabelTests(unittest.TestCase):
    def test_bin_labels_sort_lexicographically_and_strip(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                HEADER
                + "MKT,0.5,2,A1C\n"
                + "MKT,1.5, 2 ,A2C\n"
                + "MKT,2.5,10,A3C\n",
                encoding="utf-8",
            )
            summary = summarize(path)
            self.assertEqual(summary["bins"], {"10": 1, "2": 2})
            self.assertEqual(list(summary["bins"]), ["10", "2"])


if __name__ == "__main__":
    unittest.main()

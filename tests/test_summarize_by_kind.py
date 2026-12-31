import subprocess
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


class SummarizeByKindGuardTests(unittest.TestCase):
    def test_missing_required_columns_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text("sequence,mutant\nMKT,A101C\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)

    def test_no_data_rows_raise(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER, encoding="utf-8")
            with self.assertRaises(ValueError):
                summarize(path)


class SummarizeByKindCliTests(unittest.TestCase):
    def _run_cli(self, target: Path) -> subprocess.CompletedProcess:
        return subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "summarize_by_kind.py"), str(target)],
            capture_output=True,
            text=True,
        )

    def test_cli_success_formats_means(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                HEADER + "MKT,1.0,1,A101C\n" + "MKT,3.0,1,A102C\n",
                encoding="utf-8",
            )
            result = self._run_cli(path)
            self.assertEqual(result.returncode, 0, msg=result.stderr)
            self.assertIn("substitution: n=2 mean_score=2.000000", result.stdout)

    def test_cli_missing_file_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            result = self._run_cli(Path(tmp) / "does_not_exist.csv")
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL: input file not found:"))

    def test_cli_bad_score_fails(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(HEADER + "MKT,oops,1,A101C\n", encoding="utf-8")
            result = self._run_cli(path)
            self.assertEqual(result.returncode, 1)
            self.assertTrue(result.stdout.startswith("FAIL:"))



class ByKindEdgeTests(unittest.TestCase):
    HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"

    def _write(self, directory: str, body: str) -> Path:
        path = Path(directory) / "assay.csv"
        path.write_text(self.HEADER + body, encoding="utf-8")
        return path

    def test_padded_score_is_accepted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MKT, 0.5 ,1,A101C\n")
            self.assertEqual(summarize(path), {"substitution": {"n": 1, "mean_score": 0.5}})

    def test_empty_mutant_counts_as_other_kind(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "MKT,0.25,0,\nMKT,0.5,1,A101C\n")
            summary = summarize(path)
            self.assertEqual(summary["other"], {"n": 1, "mean_score": 0.25})
            self.assertEqual(summary["substitution"], {"n": 1, "mean_score": 0.5})

    def test_header_only_csv_is_refused(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = self._write(tmp, "")
            with self.assertRaises(ValueError):
                summarize(path)


class ByKindCliTests(unittest.TestCase):
    def test_cli_prints_sorted_kinds_with_six_places(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                "sequence,DMS Score,DMS Score Bin,mutant\n"
                "MKT,0.5,1,A101C\nMKT,0.4,1,A102C\nMKT,0.3,0,W23*\n",
                encoding="utf-8",
            )
            result = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "summarize_by_kind.py"), str(path)],
                capture_output=True,
                text=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                result.stdout.splitlines(),
                [
                    "stop_gained: n=1 mean_score=0.300000",
                    "substitution: n=2 mean_score=0.450000",
                ],
            )


if __name__ == "__main__":
    unittest.main()

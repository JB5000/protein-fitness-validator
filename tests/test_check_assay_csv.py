import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from check_assay_csv import check

HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"


def write(directory: str, body: str, header: str = HEADER) -> Path:
    path = Path(directory) / "assay.csv"
    path.write_text(header + body, encoding="utf-8")
    return path


class CheckAssayCsvTests(unittest.TestCase):
    def test_valid_substitution_rows_pass(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MKTAYIAKQRQISFVKSHFSQDILD,0.573,1,A101C\nMKTAYIAKQRQISFVKSHFSQDILD,-0.25,0,G5D\n")
            self.assertEqual(check(path), [])

    def test_missing_column_and_bad_score_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MKT,0.5,1\n", header="sequence,DMS Score,DMS Score Bin\n")
            self.assertTrue(any("missing required columns" in p for p in check(path)))

            bad = write(tmp, "MKT,not-a-number,1,A101C\n")
            self.assertTrue(any("DMS Score is not numeric" in p for p in check(bad)))

    def test_mutant_form_checked_unless_allow_indel(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, "MKT,0.5,1,101insAB\n")
            self.assertTrue(any("not substitution form" in p for p in check(path)))
            self.assertEqual(check(path, allow_indel=True), [])


class CheckAssayCsvCliTests(unittest.TestCase):
    def _run_cli(self, body: str, extra: list[str] | None = None) -> subprocess.CompletedProcess:
        with tempfile.TemporaryDirectory() as tmp:
            path = write(tmp, body)
            argv = [sys.executable, str(ROOT / "scripts" / "check_assay_csv.py"), str(path)]
            if extra:
                argv.extend(extra)
            return subprocess.run(argv, capture_output=True, text=True)

    def test_cli_success_reports_row_count(self) -> None:
        result = self._run_cli("MKT,0.5,1,A101C\n")
        self.assertEqual(result.returncode, 0, msg=result.stderr)
        self.assertEqual(result.stdout.strip(), "OK: assay CSV valid (1 data rows).")

    def test_cli_indel_rejected_unless_allowed(self) -> None:
        rejected = self._run_cli("MKT,0.5,1,101insAB\n")
        self.assertEqual(rejected.returncode, 1)
        self.assertIn("not substitution form", rejected.stdout)
        accepted = self._run_cli("MKT,0.5,1,101insAB\n", ["--allow-indel"])
        self.assertEqual(accepted.returncode, 0, msg=accepted.stderr)



if __name__ == "__main__":
    unittest.main()

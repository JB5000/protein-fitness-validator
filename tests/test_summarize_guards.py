import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from summarize_assay import summarize


class SummarizeGuardTests(unittest.TestCase):
    def test_invalid_csv_raises_instead_of_summarising(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                "sequence,DMS Score,DMS Score Bin,mutant\n"
                "MKT,0.5,1,not-a-substitution\n",
                encoding="utf-8",
            )
            with self.assertRaises(ValueError):
                summarize(path)


if __name__ == "__main__":
    unittest.main()

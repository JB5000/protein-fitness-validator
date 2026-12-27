import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from freeze_block import freeze_block

HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"


class FreezeBlockTests(unittest.TestCase):
    def test_block_rows_bins_and_kinds(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                HEADER + "MKT,0.5,1,A101C\nMKT,0.4,0,A102A\n",
                encoding="utf-8",
            )
            block = freeze_block(path)
            self.assertIn("- rows: 2", block)
            self.assertIn("- bin 0: 1", block)
            self.assertIn("- bin 1: 1", block)
            self.assertIn("- kind substitution: 1", block)
            self.assertIn("- kind synonymous: 1", block)
            self.assertIn("- checker: PASS", block)


if __name__ == "__main__":
    unittest.main()

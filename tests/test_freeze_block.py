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


class FreezeBlockOrderTests(unittest.TestCase):
    HEADER = "sequence,DMS Score,DMS Score Bin,mutant\n"

    def test_bins_lexicographic_and_kinds_in_first_seen_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(
                self.HEADER
                + "MKT,0.5,2,A101C\n"
                + "MKT,0.5,10,A102C\n"
                + "MKT,0.5,2,A103C\n"
                + "MKT,0.5,10,G5G\n",
                encoding="utf-8",
            )
            self.assertEqual(
                freeze_block(path),
                "## Freeze record (from validated assay CSV)\n"
                "\n"
                "- rows: 4\n"
                "- bin 10: 2\n"
                "- bin 2: 2\n"
                "- kind substitution: 3\n"
                "- kind synonymous: 1\n"
                "- checker: PASS\n",
            )

    def test_stop_mutant_is_refused_by_the_freeze_checker(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "assay.csv"
            path.write_text(self.HEADER + "MKT,0.5,1,W23*\n", encoding="utf-8")
            with self.assertRaises(ValueError) as ctx:
                freeze_block(path)
            self.assertIn("not substitution form", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()

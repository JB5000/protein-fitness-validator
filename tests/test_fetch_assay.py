import io
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from fetch_assay import fetch_assay


class FakeResponse(io.BytesIO):
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def fake_opener(payload: bytes, seen_urls: list[str]):
    def opener(url):
        seen_urls.append(url)
        return FakeResponse(payload)

    return opener


class FetchAssayTests(unittest.TestCase):
    def test_downloads_and_writes_with_verified_url(self) -> None:
        seen: list[str] = []
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "nested" / "assay.pgdata"
            size = fetch_assay(
                "GLPA_HUMAN_Elazar_2016.pgdata",
                out,
                expected_bytes=4,
                opener=fake_opener(b"DATA", seen),
            )
            self.assertEqual(size, 4)
            self.assertEqual(out.read_bytes(), b"DATA")
            self.assertEqual(
                seen,
                ["https://huggingface.co/datasets/ProteinGym/ProteinGym2.0/resolve/main/GLPA_HUMAN_Elazar_2016.pgdata"],
            )

    def test_size_mismatch_refuses_and_writes_nothing(self) -> None:
        seen: list[str] = []
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "assay.pgdata"
            with self.assertRaises(ValueError):
                fetch_assay("A.pgdata", out, expected_bytes=99, opener=fake_opener(b"DATA", seen))
            self.assertFalse(out.exists())

    def test_path_traversal_filename_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "assay.pgdata"
            with self.assertRaises(ValueError):
                fetch_assay("../escape.pgdata", out, opener=fake_opener(b"DATA", []))
            self.assertFalse(out.exists())


class FetchAssayCliTests(unittest.TestCase):
    def test_cli_rejects_path_traversal_filename(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out.pgdata"
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "fetch_assay.py"),
                    "../evil.pgdata",
                    str(output),
                ],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("plain archive name", result.stdout)
            self.assertFalse(output.exists())

    def test_cli_rejects_reserved_filenames(self) -> None:
        for name in ("..", ""):
            with tempfile.TemporaryDirectory() as tmp:
                output = Path(tmp) / "out.pgdata"
                result = subprocess.run(
                    [
                        sys.executable,
                        str(ROOT / "scripts" / "fetch_assay.py"),
                        name,
                        str(output),
                    ],
                    capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, 1, name)
                self.assertIn("plain archive name", result.stdout)
                self.assertFalse(output.exists())

    def test_cli_help_lists_expected_bytes(self) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "scripts" / "fetch_assay.py"), "--help"],
            capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, 0)
        self.assertIn("--expected-bytes", result.stdout)

    def test_cli_rejects_non_integer_expected_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "out.pgdata"
            result = subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts" / "fetch_assay.py"),
                    "A.pgdata",
                    str(output),
                    "--expected-bytes", "abc",
                ],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 2)
            self.assertIn("--expected-bytes", result.stderr)
            self.assertFalse(output.exists())



class EmptyDownloadTests(unittest.TestCase):
    def test_zero_expected_bytes_accepts_empty_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "empty.pgdata"
            size = fetch_assay("A.pgdata", out, expected_bytes=0, opener=fake_opener(b"", []))
            self.assertEqual(size, 0)
            self.assertEqual(out.read_bytes(), b"")

    def test_zero_expected_bytes_refuses_nonempty_payload(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out.pgdata"
            with self.assertRaises(ValueError):
                fetch_assay("A.pgdata", out, expected_bytes=0, opener=fake_opener(b"DATA", []))
            self.assertFalse(out.exists())


if __name__ == "__main__":
    unittest.main()

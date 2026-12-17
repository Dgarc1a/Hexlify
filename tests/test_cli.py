import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from hexlify.cli import main


class CliPreviewTests(unittest.TestCase):
    def test_show_ascii_flag(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"AB\x00")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main([str(sample), "--show-ascii"])
            self.assertEqual(result, 0)
            self.assertIn("|AB.|", stdout.getvalue())

    def test_encoding_implicitly_enables_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"Ol\xe1")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main([str(sample), "--encoding", "latin-1"])
            self.assertEqual(result, 0)
            self.assertIn("|Olá|", stdout.getvalue())

    def test_unknown_encoding_returns_error(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"ABC")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                result = main([str(sample), "--encoding", "invalid-encoding-name"])
            self.assertEqual(result, 1)
            self.assertIn("codificação desconhecida", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()

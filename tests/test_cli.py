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

    def test_filter_nonprintable(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"A\x00B\x0aC\xff")
            stdout = io.StringIO()
            stderr = io.StringIO()
            with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                result = main([str(sample), "--filter-nonprintable"])
            self.assertEqual(result, 0)
            self.assertEqual(stdout.getvalue().strip(), r"\x41\x42\x43")
            self.assertIn("3 byte(s) removido(s)", stderr.getvalue())

    def test_color_always_highlights_control_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"A\x00\x0a\x0d")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main([str(sample), "--color", "always"])
            self.assertEqual(result, 0)
            output = stdout.getvalue()
            self.assertIn("\033[1;31m\\x00\033[0m", output)
            self.assertIn("\033[1;33m\\x0a\033[0m", output)
            self.assertIn("\033[1;36m\\x0d\033[0m", output)

    def test_color_is_not_written_to_output_file(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            destination = Path(directory) / "sample.txt"
            sample.write_bytes(b"A\x00")
            with contextlib.redirect_stderr(io.StringIO()):
                result = main([str(sample), "--color", "always", "--output", str(destination)])
            self.assertEqual(result, 0)
            self.assertNotIn(b"\x1b[", destination.read_bytes())

    def test_filter_not_allowed_with_reverse(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main([r"\x41", "--reverse", "--filter-nonprintable", "-o", "out.bin"])
        self.assertEqual(error.exception.code, 2)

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

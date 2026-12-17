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

    def test_conversion_prevents_output_overwriting_input(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            original = bytes([0]) + b"binary" + bytes([255]) + b"data"
            sample.write_bytes(original)
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    main([str(sample), "--output", str(sample)])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(sample.read_bytes(), original)

    def test_reverse_prevents_output_overwriting_hex_input(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.hex"
            original = r"\x41\x42"
            sample.write_text(original, encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    main([str(sample), "--reverse", "--output", str(sample)])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(sample.read_text(encoding="utf-8"), original)


class CliDiffTests(unittest.TestCase):
    def test_diff_reports_changed_added_and_removed_bytes(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.bin"
            modified = Path(directory) / "modified.bin"
            original.write_bytes(b"ABCD")
            modified.write_bytes(b"AXC!")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main(["--diff", str(original), str(modified)])
            self.assertEqual(result, 0)
            report = stdout.getvalue()
            self.assertIn("0x00000001", report)
            self.assertIn("0x42", report)
            self.assertIn("0x58", report)
            self.assertIn("MODIFIED", report)

    def test_diff_identical_files(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.bin"
            modified = Path(directory) / "modified.bin"
            original.write_bytes(b"same")
            modified.write_bytes(b"same")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main(["--diff", str(original), str(modified)])
            self.assertEqual(result, 0)
            self.assertIn("No differences found", stdout.getvalue())

    def test_diff_can_save_report_without_ansi(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.bin"
            modified = Path(directory) / "modified.bin"
            report_path = Path(directory) / "report.txt"
            original.write_bytes(b"A")
            modified.write_bytes(b"B")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                result = main(["--diff", str(original), str(modified), "--color", "always", "-o", str(report_path)])
            self.assertEqual(result, 0)
            content = report_path.read_text(encoding="utf-8")
            self.assertIn("MODIFIED", content)
            self.assertNotIn("\033[", content)

    def test_diff_prevents_output_overwriting_input(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.bin"
            modified = Path(directory) / "modified.bin"
            original.write_bytes(b"A")
            modified.write_bytes(b"B")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    main(["--diff", str(original), str(modified), "-o", str(original)])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(original.read_bytes(), b"A")

    def test_diff_rejects_incompatible_options(self):
        with tempfile.TemporaryDirectory() as directory:
            original = Path(directory) / "original.bin"
            modified = Path(directory) / "modified.bin"
            original.write_bytes(b"A")
            modified.write_bytes(b"B")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    main(["--diff", str(original), str(modified), "--reverse"])
            self.assertEqual(error.exception.code, 2)

    def test_diff_requires_two_paths(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main(["--diff", "only-one.bin"])
        self.assertEqual(error.exception.code, 2)


class CliEntropyTests(unittest.TestCase):
    def test_entropy_reports_global_and_block_values(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"AAAAABCD")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main([str(sample), "--entropy", "--entropy-block-size", "4"])
            self.assertEqual(result, 0)
            output = stdout.getvalue()
            self.assertIn("Shannon Entropy Analysis", output)
            self.assertIn("Global entropy:", output)
            self.assertIn("0x00000000-0x00000003", output)
            self.assertIn("0x00000004-0x00000007", output)

    def test_entropy_empty_file_reports_na(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "empty.bin"
            sample.write_bytes(b"")
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                result = main([str(sample), "--entropy"])
            self.assertEqual(result, 0)
            self.assertIn("N/A (empty file)", stdout.getvalue())

    def test_entropy_report_can_be_saved_without_ansi(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            output = Path(directory) / "entropy.txt"
            sample.write_bytes(bytes(range(64)))
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                result = main([str(sample), "--entropy", "--color", "always", "-o", str(output)])
            self.assertEqual(result, 0)
            report = output.read_text(encoding="utf-8")
            self.assertIn("Global entropy:", report)
            self.assertNotIn("\033[", report)
            self.assertEqual(sample.read_bytes(), bytes(range(64)))

    def test_entropy_prevents_overwriting_input(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            original = b"important binary data"
            sample.write_bytes(original)
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                with self.assertRaises(SystemExit) as error:
                    main([str(sample), "--entropy", "--output", str(sample)])
            self.assertEqual(error.exception.code, 2)
            self.assertEqual(sample.read_bytes(), original)

    def test_entropy_rejects_filtering_and_ascii_preview(self):
        with tempfile.TemporaryDirectory() as directory:
            sample = Path(directory) / "sample.bin"
            sample.write_bytes(b"ABC")
            for option in ("--filter-nonprintable", "--show-ascii", "--reverse"):
                with self.subTest(option=option):
                    stderr = io.StringIO()
                    with contextlib.redirect_stderr(stderr):
                        with self.assertRaises(SystemExit) as error:
                            main([str(sample), "--entropy", option])
                    self.assertEqual(error.exception.code, 2)

    def test_entropy_block_size_requires_entropy_option(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main(["sample.bin", "--entropy-block-size", "64"])
        self.assertEqual(error.exception.code, 2)

    def test_entropy_rejects_nonpositive_block_size(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main(["sample.bin", "--entropy", "--entropy-block-size", "0"])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()

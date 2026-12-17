import contextlib
import io
import tempfile
import unittest
from pathlib import Path

from hexlify.cli import main
from hexlify.hashes import calculate_file_hashes


class CliHashTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.root = Path(self.temp_dir.name)
        self.first = self.root / "first.bin"
        self.second = self.root / "second.bin"
        self.first.write_bytes(b"payload bytes")
        self.second.write_bytes(b"payload bytes")

    def tearDown(self):
        self.temp_dir.cleanup()

    def _run(self, args):
        stdout = io.StringIO()
        stderr = io.StringIO()
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            code = main(args)
        return code, stdout.getvalue(), stderr.getvalue()

    def test_hash_single_algorithm(self):
        code, output, _ = self._run([str(self.first), "--hash", "sha256"])
        expected = calculate_file_hashes(self.first, ("sha256",))[0].digest
        self.assertEqual(code, 0)
        self.assertIn(expected, output)
        self.assertIn("SHA256", output)

    def test_hash_without_algorithm_calculates_all(self):
        code, output, _ = self._run([str(self.first), "--hash"])
        self.assertEqual(code, 0)
        for algorithm in ("MD5", "SHA1", "SHA256", "SHA512"):
            self.assertIn(algorithm, output)

    def test_hash_report_can_be_saved_without_ansi(self):
        destination = self.root / "hashes.txt"
        code, _, stderr = self._run([
            str(self.first), "--hash", "sha256", "--color", "always", "-o", str(destination)
        ])
        self.assertEqual(code, 0)
        self.assertIn("guardado", stderr)
        self.assertNotIn(b"\x1b[", destination.read_bytes())

    def test_hash_prevents_overwriting_input(self):
        original = self.first.read_bytes()
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main([str(self.first), "--hash", "sha256", "-o", str(self.first)])
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(self.first.read_bytes(), original)

    def test_verify_matching_hash(self):
        expected = calculate_file_hashes(self.first, ("sha256",))[0].digest
        code, output, _ = self._run([
            str(self.first), "--verify-hash", "sha256", expected
        ])
        self.assertEqual(code, 0)
        self.assertIn("MATCH", output)

    def test_verify_mismatching_hash_returns_nonzero(self):
        code, output, _ = self._run([
            str(self.first), "--verify-hash", "sha256", "0" * 64
        ])
        self.assertEqual(code, 1)
        self.assertIn("MISMATCH", output)

    def test_verify_invalid_digest_returns_error(self):
        code, _, stderr = self._run([
            str(self.first), "--verify-hash", "sha256", "not-a-digest"
        ])
        self.assertEqual(code, 1)
        self.assertIn("hash esperado inválido", stderr)

    def test_hash_comparison_identical_files(self):
        code, output, _ = self._run([
            "--compare-hash", str(self.first), str(self.second)
        ])
        self.assertEqual(code, 0)
        self.assertIn("MATCH", output)
        self.assertIn("SHA256", output)

    def test_hash_comparison_different_files_returns_nonzero(self):
        self.second.write_bytes(b"changed")
        code, output, _ = self._run([
            "--compare-hash", str(self.first), str(self.second), "--hash", "sha512"
        ])
        self.assertEqual(code, 1)
        self.assertIn("DIFFERENT", output)
        self.assertIn("SHA512", output)

    def test_hash_comparison_all_algorithms(self):
        code, output, _ = self._run([
            "--compare-hash", str(self.first), str(self.second), "--hash", "all"
        ])
        self.assertEqual(code, 0)
        for algorithm in ("MD5", "SHA1", "SHA256", "SHA512"):
            self.assertIn(algorithm, output)

    def test_hash_comparison_report_can_be_saved(self):
        destination = self.root / "comparison.txt"
        code, _, stderr = self._run([
            "--compare-hash", str(self.first), str(self.second), "--output", str(destination)
        ])
        self.assertEqual(code, 0)
        self.assertIn("guardado", stderr)
        self.assertIn("MATCH", destination.read_text(encoding="utf-8"))

    def test_verification_report_can_be_saved_without_ansi(self):
        destination = self.root / "verification.txt"
        expected = calculate_file_hashes(self.first, ("sha256",))[0].digest
        code, _, _ = self._run([
            str(self.first), "--verify-hash", "sha256", expected,
            "--color", "always", "--output", str(destination),
        ])
        self.assertEqual(code, 0)
        report = destination.read_text(encoding="utf-8")
        self.assertIn("MATCH", report)
        self.assertNotIn("\033[", report)

    def test_hash_comparison_prevents_overwriting_input(self):
        original = self.first.read_bytes()
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main([
                    "--compare-hash", str(self.first), str(self.second), "-o", str(self.first)
                ])
        self.assertEqual(error.exception.code, 2)
        self.assertEqual(self.first.read_bytes(), original)

    def test_hash_options_reject_incompatible_entropy(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main([str(self.first), "--hash", "sha256", "--entropy"])
        self.assertEqual(error.exception.code, 2)

    def test_verify_hash_rejects_hash_option_combination(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main([
                    str(self.first), "--hash", "sha256", "--verify-hash", "sha256", "0" * 64
                ])
        self.assertEqual(error.exception.code, 2)

    def test_compare_hash_rejects_positional_input(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as error:
                main([
                    str(self.first), "--compare-hash", str(self.first), str(self.second)
                ])
        self.assertEqual(error.exception.code, 2)


if __name__ == "__main__":
    unittest.main()

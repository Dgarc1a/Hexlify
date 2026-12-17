import hashlib
import tempfile
import unittest
from pathlib import Path

from hexlify.hashes import (
    SUPPORTED_HASHES,
    calculate_file_hashes,
    compare_file_hashes,
    format_hash_comparison_report,
    format_hash_report,
    format_verification_report,
    verify_file_hash,
)


class CalculateFileHashesTests(unittest.TestCase):
    VECTORS = {
        "md5": "900150983cd24fb0d6963f7d28e17f72",
        "sha1": "a9993e364706816aba3e25717850c26c9cd0d89d",
        "sha256": "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad",
        "sha512": (
            "ddaf35a193617abacc417349ae20413112e6fa4e89a97ea20a9eeee64b55d39a"
            "2192992a274fc1a836ba3c23a3feebbd454d4423643ce80e2a9ac94fa54ca49f"
        ),
    }

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "sample.bin"
        self.path.write_bytes(b"abc")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_known_digest_vectors_for_all_algorithms(self):
        results = calculate_file_hashes(self.path, SUPPORTED_HASHES)
        self.assertEqual(
            {result.algorithm: result.digest for result in results}, self.VECTORS
        )

    def test_default_algorithm_is_sha256(self):
        result = calculate_file_hashes(self.path)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0].algorithm, "sha256")
        self.assertEqual(result[0].digest, self.VECTORS["sha256"])

    def test_hashing_is_independent_of_chunk_size(self):
        small_chunks = calculate_file_hashes(self.path, SUPPORTED_HASHES, chunk_size=1)
        large_chunks = calculate_file_hashes(self.path, SUPPORTED_HASHES, chunk_size=4096)
        self.assertEqual(small_chunks, large_chunks)

    def test_empty_file_hashes(self):
        self.path.write_bytes(b"")
        result = calculate_file_hashes(self.path, ("sha256",))[0]
        self.assertEqual(
            result.digest,
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855",
        )

    def test_large_file_is_hashed_correctly_across_many_chunks(self):
        payload = bytes(range(256)) * 12000
        self.path.write_bytes(payload)
        result = calculate_file_hashes(self.path, ("sha512",), chunk_size=4093)[0]
        self.assertEqual(result.digest, hashlib.sha512(payload).hexdigest())

    def test_hashing_does_not_modify_source_file(self):
        original = self.path.read_bytes()
        calculate_file_hashes(self.path, SUPPORTED_HASHES, chunk_size=2)
        self.assertEqual(self.path.read_bytes(), original)

    def test_duplicate_algorithms_are_deduplicated(self):
        result = calculate_file_hashes(self.path, ("sha256", "sha256"))
        self.assertEqual(len(result), 1)

    def test_unsupported_algorithm_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "não suportado"):
            calculate_file_hashes(self.path, ("sha3-256",))

    def test_empty_algorithm_list_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "pelo menos um"):
            calculate_file_hashes(self.path, ())

    def test_invalid_chunk_sizes_are_rejected(self):
        for value in (0, -1, True, 1.5):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    calculate_file_hashes(self.path, chunk_size=value)


class VerifyFileHashTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.path = Path(self.temp_dir.name) / "sample.bin"
        self.path.write_bytes(b"abc")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_matching_hash(self):
        result = verify_file_hash(
            self.path,
            "sha256",
            "BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD",
        )
        self.assertTrue(result.matches)
        self.assertEqual(result.algorithm, "sha256")

    def test_mismatching_hash(self):
        result = verify_file_hash(self.path, "sha256", "0" * 64)
        self.assertFalse(result.matches)

    def test_invalid_digest_length_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "64 caracteres"):
            verify_file_hash(self.path, "sha256", "abcd")

    def test_non_hex_digest_is_rejected(self):
        with self.assertRaises(ValueError):
            verify_file_hash(self.path, "sha256", "z" * 64)

    def test_unsupported_algorithm_is_rejected(self):
        with self.assertRaises(ValueError):
            verify_file_hash(self.path, "sha3", "0" * 64)


class CompareFileHashesTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.first = Path(self.temp_dir.name) / "first.bin"
        self.second = Path(self.temp_dir.name) / "second.bin"
        self.first.write_bytes(b"same content")
        self.second.write_bytes(b"same content")

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_identical_files_match(self):
        result = compare_file_hashes(self.first, self.second)
        self.assertTrue(result[0].matches)
        self.assertEqual(result[0].algorithm, "sha256")

    def test_different_files_do_not_match(self):
        self.second.write_bytes(b"different content")
        result = compare_file_hashes(self.first, self.second, ("sha256", "sha512"))
        self.assertEqual(len(result), 2)
        self.assertTrue(all(not item.matches for item in result))

    def test_reports_are_plain_text_by_default(self):
        values = calculate_file_hashes(self.first)
        report = format_hash_report(values, str(self.first), self.first.stat().st_size)
        self.assertIn("SHA256", report)
        self.assertNotIn("\033[", report)

    def test_hash_report_can_be_colored(self):
        report = format_hash_report(
            calculate_file_hashes(self.first), str(self.first), self.first.stat().st_size,
            color=True,
        )
        self.assertIn("\033[1;36m", report)

    def test_verification_report_shows_match_status(self):
        verified = verify_file_hash(
            self.first, "sha256", calculate_file_hashes(self.first)[0].digest
        )
        self.assertIn("Result:   MATCH", format_verification_report(verified, str(self.first)))

    def test_comparison_report_shows_different_status(self):
        self.second.write_bytes(b"not the same")
        comparisons = compare_file_hashes(self.first, self.second)
        report = format_hash_comparison_report(comparisons, str(self.first), str(self.second))
        self.assertIn("DIFFERENT", report)


if __name__ == "__main__":
    unittest.main()

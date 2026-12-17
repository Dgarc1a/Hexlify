import math
import unittest

from hexlify.entropy import analyze_entropy, format_entropy_report, shannon_entropy


class ShannonEntropyTests(unittest.TestCase):
    def test_empty_input_has_undefined_entropy(self):
        self.assertIsNone(shannon_entropy(b""))

    def test_repeated_byte_has_zero_entropy(self):
        self.assertEqual(shannon_entropy(b"A" * 100), 0.0)

    def test_two_equally_frequent_values_have_one_bit_entropy(self):
        self.assertAlmostEqual(shannon_entropy(b"AB" * 20), 1.0)

    def test_four_equally_frequent_values_have_two_bits_entropy(self):
        self.assertAlmostEqual(shannon_entropy(b"ABCD" * 10), 2.0)

    def test_uniform_distribution_of_all_byte_values_has_eight_bits(self):
        self.assertAlmostEqual(shannon_entropy(bytes(range(256))), 8.0)

    def test_entropy_is_between_zero_and_eight(self):
        value = shannon_entropy(b"AAABBC")
        self.assertIsNotNone(value)
        self.assertGreaterEqual(value, 0.0)
        self.assertLessEqual(value, 8.0)


class AnalyzeEntropyTests(unittest.TestCase):
    def test_invalid_block_sizes(self):
        for value in (0, -1, 1.5, True):
            with self.subTest(block_size=value):
                with self.assertRaises(ValueError):
                    analyze_entropy(b"ABC", block_size=value)

    def test_non_overlapping_blocks_and_offsets(self):
        report = analyze_entropy(b"AAAA" + b"ABCD" + b"Z", block_size=4)
        self.assertEqual(report.total_size, 9)
        self.assertEqual(report.block_size, 4)
        self.assertEqual(len(report.blocks), 3)
        self.assertEqual(
            [(block.offset, block.end_offset, block.size) for block in report.blocks],
            [(0, 3, 4), (4, 7, 4), (8, 8, 1)],
        )
        self.assertAlmostEqual(report.blocks[0].entropy, 0.0)
        self.assertAlmostEqual(report.blocks[1].entropy, 2.0)
        self.assertAlmostEqual(report.blocks[2].entropy, 0.0)

    def test_global_entropy_is_calculated_over_entire_input(self):
        report = analyze_entropy(b"AB" * 8, block_size=4)
        self.assertAlmostEqual(report.global_entropy, 1.0)
        self.assertAlmostEqual(report.minimum_block_entropy, 1.0)
        self.assertAlmostEqual(report.maximum_block_entropy, 1.0)
        self.assertAlmostEqual(report.average_block_entropy, 1.0)

    def test_empty_input_has_no_blocks_or_statistics(self):
        report = analyze_entropy(b"", block_size=16)
        self.assertEqual(report.total_size, 0)
        self.assertIsNone(report.global_entropy)
        self.assertEqual(report.blocks, ())
        self.assertIsNone(report.minimum_block_entropy)
        self.assertIsNone(report.maximum_block_entropy)
        self.assertIsNone(report.average_block_entropy)

    def test_block_larger_than_input_produces_one_block(self):
        report = analyze_entropy(b"ABC", block_size=1024)
        self.assertEqual(len(report.blocks), 1)
        self.assertEqual(report.blocks[0].size, 3)

    def test_report_contains_global_and_per_block_metrics(self):
        report = analyze_entropy(b"AAAAABCD", block_size=4)
        rendered = format_entropy_report(report, file_path="payload.bin")
        self.assertIn("File: payload.bin", rendered)
        self.assertIn("Global entropy:", rendered)
        self.assertIn("0x00000000-0x00000003", rendered)
        self.assertIn("0x00000004-0x00000007", rendered)
        self.assertIn("Blocks analysed: 2", rendered)
        self.assertIn("does not prove", rendered)

    def test_empty_report_uses_na(self):
        rendered = format_entropy_report(analyze_entropy(b""), file_path="empty.bin")
        self.assertIn("N/A (empty file)", rendered)
        self.assertIn("no blocks", rendered)

    def test_color_is_optional(self):
        report = analyze_entropy(b"ABCD")
        plain = format_entropy_report(report, color=False)
        colored = format_entropy_report(report, color=True)
        self.assertNotIn("\033[", plain)
        self.assertIn("\033[1;33m", colored)


if __name__ == "__main__":
    unittest.main()

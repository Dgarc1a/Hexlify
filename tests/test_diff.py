import unittest

from hexlify.diff import compare_bytes, format_diff_report


class CompareBytesTests(unittest.TestCase):
    def test_identical_data(self):
        result = compare_bytes(b"ABC", b"ABC")
        self.assertTrue(result.identical)
        self.assertEqual(result.differences, ())
        self.assertEqual(result.original_size, 3)
        self.assertEqual(result.modified_size, 3)

    def test_modified_byte_reports_offset_and_values(self):
        result = compare_bytes(b"ABC", b"AXC")
        self.assertEqual(len(result.differences), 1)
        difference = result.differences[0]
        self.assertEqual((difference.offset, difference.original, difference.modified), (1, 0x42, 0x58))
        self.assertEqual(difference.kind, "modified")
        self.assertEqual(result.changed_count, 1)

    def test_added_trailing_bytes(self):
        result = compare_bytes(b"AB", b"ABCD")
        self.assertEqual([(item.offset, item.modified, item.kind) for item in result.differences], [
            (2, 0x43, "added"),
            (3, 0x44, "added"),
        ])
        self.assertEqual(result.added_count, 2)

    def test_removed_trailing_bytes(self):
        result = compare_bytes(b"ABCD", b"AB")
        self.assertEqual([(item.offset, item.original, item.kind) for item in result.differences], [
            (2, 0x43, "removed"),
            (3, 0x44, "removed"),
        ])
        self.assertEqual(result.removed_count, 2)

    def test_empty_files(self):
        result = compare_bytes(b"", b"")
        self.assertTrue(result.identical)
        self.assertEqual(result.original_size, 0)
        self.assertEqual(result.modified_size, 0)

    def test_one_empty_file(self):
        result = compare_bytes(b"", b"A")
        self.assertEqual(result.added_count, 1)
        self.assertEqual(result.differences[0].offset, 0)

    def test_report_includes_summary_and_hex_values(self):
        result = compare_bytes(b"ABC", b"AXCD")
        report = format_diff_report(result, "before.bin", "after.bin")
        self.assertIn("before.bin (3 bytes)", report)
        self.assertIn("after.bin (4 bytes)", report)
        self.assertIn("0x00000001", report)
        self.assertIn("0x42", report)
        self.assertIn("0x58", report)
        self.assertIn("MODIFIED", report)
        self.assertIn("ADDED", report)
        self.assertIn("Different offsets: 2", report)

    def test_identical_report(self):
        report = format_diff_report(compare_bytes(b"A", b"A"))
        self.assertIn("No differences found", report)

    def test_colorized_report_uses_ansi(self):
        report = format_diff_report(compare_bytes(b"A", b"B"), color=True)
        self.assertIn("\033[1;33m", report)
        self.assertIn("\033[0m", report)

    def test_plain_report_has_no_ansi(self):
        report = format_diff_report(compare_bytes(b"A", b"B"), color=False)
        self.assertNotIn("\033[", report)


if __name__ == "__main__":
    unittest.main()

import unittest

from hexlify.formatter import format_bytes


class FormatBytesTests(unittest.TestCase):
    def test_slashx_format(self):
        self.assertEqual(format_bytes(b"AB"), r"\x41\x42")

    def test_0x_format(self):
        self.assertEqual(format_bytes(b"AB", "0x"), "0x41 0x42")

    def test_raw_format(self):
        self.assertEqual(format_bytes(b"AB", "raw"), "4142")

    def test_space_format(self):
        self.assertEqual(format_bytes(b"AB", "space"), "41 42")

    def test_line_length(self):
        self.assertEqual(format_bytes(b"ABC", line_length=2), r"\x41\x42" + "\n" + r"\x43")

    def test_empty_data(self):
        self.assertEqual(format_bytes(b""), "")

    def test_invalid_line_length(self):
        with self.assertRaises(ValueError):
            format_bytes(b"A", line_length=0)

    def test_color_highlights_null_lf_and_cr(self):
        output = format_bytes(b"\x00\x0a\x0d", color=True)
        self.assertIn("\033[1;31m\\x00\033[0m", output)
        self.assertIn("\033[1;33m\\x0a\033[0m", output)
        self.assertIn("\033[1;36m\\x0d\033[0m", output)

    def test_plain_output_has_no_ansi(self):
        output = format_bytes(b"\x00\x0a\x0d")
        self.assertNotIn("\033[", output)

    def test_other_nonprintable_bytes_are_magenta(self):
        output = format_bytes(b"\x01\xff", color=True)
        self.assertIn("\033[35m\\x01\033[0m", output)
        self.assertIn("\033[35m\\xff\033[0m", output)


if __name__ == "__main__":
    unittest.main()

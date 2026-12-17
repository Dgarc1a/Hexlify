import unittest

from hexlify.formatter import format_hexdump


class FormatHexdumpTests(unittest.TestCase):
    def test_ascii_preview(self):
        output = format_hexdump(b"AB\x00\xff")
        self.assertIn("00000000", output)
        self.assertIn("41 42 00 ff", output)
        self.assertTrue(output.endswith("|AB..|"))

    def test_custom_output_format_and_line_length(self):
        output = format_hexdump(b"ABC", output_format="0x", line_length=2)
        lines = output.splitlines()
        self.assertEqual(len(lines), 2)
        self.assertIn("0x41 0x42", lines[0])
        self.assertIn("0x43", lines[1])

    def test_utf8_multibyte_sequence_across_rows(self):
        output = format_hexdump("AéB".encode("utf-8"), line_length=2, encoding="utf-8")
        self.assertIn("|A|", output)
        self.assertIn("|éB|", output)
        self.assertNotIn("�", output)

    def test_latin1_preview(self):
        output = format_hexdump(b"Ol\xe1", encoding="latin-1")
        self.assertTrue(output.endswith("|Olá|"))

    def test_unknown_encoding(self):
        with self.assertRaises(LookupError):
            format_hexdump(b"ABC", encoding="not-a-real-encoding")

    def test_empty_data(self):
        self.assertEqual(format_hexdump(b""), "")

    def test_color_highlights_special_bytes_in_hex_column(self):
        output = format_hexdump(b"A\x00\x0a\x0d", color=True)
        self.assertIn("\033[1;31m00\033[0m", output)
        self.assertIn("\033[1;33m0a\033[0m", output)
        self.assertIn("\033[1;36m0d\033[0m", output)
        self.assertTrue(output.endswith("|A...|"))


if __name__ == "__main__":
    unittest.main()

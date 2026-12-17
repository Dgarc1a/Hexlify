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


if __name__ == "__main__":
    unittest.main()

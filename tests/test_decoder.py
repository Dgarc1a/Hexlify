import unittest

from hexlify.decoder import decode_hex_text


class DecodeHexTextTests(unittest.TestCase):
    def test_slashx(self):
        self.assertEqual(decode_hex_text(r"\x41\x42"), b"AB")

    def test_0x(self):
        self.assertEqual(decode_hex_text("0x41 0x42"), b"AB")

    def test_spaced_hex(self):
        self.assertEqual(decode_hex_text("41 42\n43"), b"ABC")

    def test_continuous_hex(self):
        self.assertEqual(decode_hex_text("414243"), b"ABC")

    def test_invalid_hex(self):
        with self.assertRaises(ValueError):
            decode_hex_text(r"\x4G")

    def test_dangling_prefix_is_invalid(self):
        with self.assertRaises(ValueError):
            decode_hex_text(r"\x")

    def test_dangling_0x_prefix_is_invalid(self):
        with self.assertRaises(ValueError):
            decode_hex_text("0x")


if __name__ == "__main__":
    unittest.main()

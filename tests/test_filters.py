import unittest

from hexlify.filters import filter_nonprintable_bytes


class FilterNonprintableTests(unittest.TestCase):
    def test_keeps_printable_ascii(self):
        filtered, removed = filter_nonprintable_bytes(b"A B~")
        self.assertEqual(filtered, b"A B~")
        self.assertEqual(removed, 0)

    def test_removes_control_and_extended_bytes(self):
        filtered, removed = filter_nonprintable_bytes(b"A\x00B\x0aC\x0d\xff\x7f")
        self.assertEqual(filtered, b"ABC")
        self.assertEqual(removed, 5)

    def test_empty_data(self):
        self.assertEqual(filter_nonprintable_bytes(b""), (b"", 0))


if __name__ == "__main__":
    unittest.main()

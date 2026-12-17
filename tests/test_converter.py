import tempfile
import unittest
from pathlib import Path

from hexlify.converter import convert_file, read_binary_file


class ConverterTests(unittest.TestCase):
    def test_read_and_convert_binary_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sample.bin"
            path.write_bytes(b"AB")
            self.assertEqual(read_binary_file(path), b"AB")
            self.assertEqual(convert_file(path), r"\x41\x42")

    def test_empty_file(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "empty.bin"
            path.write_bytes(b"")
            self.assertEqual(convert_file(path), "")


if __name__ == "__main__":
    unittest.main()

import contextlib
import io
import unittest

from hexlify import __version__
from hexlify.cli import main


class VersionTests(unittest.TestCase):
    def test_version_constant_is_stable_release(self):
        self.assertEqual(__version__, "1.0.0")

    def test_cli_version_flag(self):
        stdout = io.StringIO()
        with contextlib.redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as result:
                main(["--version"])
        self.assertEqual(result.exception.code, 0)
        self.assertIn("1.0.0", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()

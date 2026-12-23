import tempfile
import unittest
from pathlib import Path

from devcleaner.utils import dir_size, expand, human_size


class TestUtils(unittest.TestCase):
    def test_human_size(self):
        self.assertEqual(human_size(0), "0 B")
        self.assertEqual(human_size(1023), "1023 B")
        self.assertTrue(human_size(2048).endswith("KB"))
        self.assertTrue(human_size(1024 * 1024 * 1024).endswith("GB"))

    def test_dir_size_missing(self):
        size, errors = dir_size(Path(r"C:\does\not\exist\xyz"))
        self.assertEqual(size, 0)
        self.assertEqual(errors, 0)

    def test_dir_size_empty(self):
        with tempfile.TemporaryDirectory() as d:
            size, _ = dir_size(Path(d))
            self.assertEqual(size, 0)

    def test_dir_size_counts_file(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "a.bin"
            p.write_bytes(b"x" * 500)
            size, _ = dir_size(Path(d))
            self.assertEqual(size, 500)

    def test_expand(self):
        self.assertEqual(str(expand("~")), str(Path.home()))


if __name__ == "__main__":
    unittest.main()

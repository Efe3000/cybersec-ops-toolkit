import unittest
import os
import json
from pathlib import Path
from ops.files import FileScanner


class TestFileScanner(unittest.TestCase):

    def setUp(self):
        self.test_dir = "tests/dummy_files"
        Path(self.test_dir).mkdir(parents=True, exist_ok=True)

        self.clean_file = os.path.join(self.test_dir, "clean.py")
        with open(self.clean_file, "w") as f:
            f.write("print('hello world')\n")

        self.evil_file = os.path.join(self.test_dir, "evil.py")
        with open(self.evil_file, "w") as f:
            f.write('password = "supersecret123"\n')

    def test_collect_files(self):
        scanner = FileScanner(self.test_dir)
        files = scanner._collect_files()
        self.assertTrue(len(files) > 0)

    def test_scan_clean_file(self):
        scanner = FileScanner(self.test_dir)
        hits = scanner._scan_file_content(self.clean_file)
        self.assertEqual(len(hits), 0)

    def test_scan_evil_file(self):
        scanner = FileScanner(self.test_dir)
        hits = scanner._scan_file_content(self.evil_file)
        self.assertTrue(len(hits) > 0)

    def test_invalid_path(self):
        scanner = FileScanner("nonexistent/path")
        scanner.run()
        self.assertEqual(len(scanner.findings), 0)

    def tearDown(self):
        for f in Path(self.test_dir).glob("*"):
            f.unlink()


if __name__ == "__main__":
    unittest.main()
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "native"))
import original  # noqa: E402


class OriginalTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root, self.cache = os.path.join(tmp.name, "repo"), os.path.join(tmp.name, "cache")
        self.zip = os.path.join(self.root, "chars", "Hero.zip")
        os.makedirs(os.path.dirname(self.zip))
        with open(self.zip, "wb") as fh:
            fh.write(b"drawn by the author")
        self.git("init", "-q")
        self.git("add", ".")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "commit", "-qm", "add")
        commit = self.git("rev-parse", "HEAD").decode().strip()
        for name, value in (("ROOT", self.root), ("LAST_WITH_ORIGINALS", commit)):
            patch = mock.patch.object(original, name, value)
            patch.start()
            self.addCleanup(patch.stop)

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True).stdout

    def test_a_zip_still_in_chars_is_used_as_it_is(self):
        self.assertEqual(original.original("Hero", self.cache), self.zip)

    def test_a_removed_zip_comes_back_from_the_history_byte_for_byte(self):
        os.remove(self.zip)
        with open(original.original("Hero", self.cache), "rb") as fh:
            self.assertEqual(fh.read(), b"drawn by the author")

    def test_an_unknown_name_says_how_to_reach_the_history(self):
        with self.assertRaisesRegex(FileNotFoundError, "git fetch origin"):
            original.original("Nobody", self.cache)
        self.assertEqual(os.listdir(self.cache) if os.path.isdir(self.cache) else [], [])


if __name__ == "__main__":
    unittest.main()

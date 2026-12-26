import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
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
        with zipfile.ZipFile(self.zip, "w") as zf:
            for entry in ("Hero/Hero.def", "Hero/rival.def", "Hero/hero.sff"):
                zf.writestr(entry, entry)
        with open(self.zip, "rb") as fh:
            self.bytes = fh.read()
        self.git("init", "-q")
        self.commit()
        patch = mock.patch.object(original, "ROOT", self.root)
        patch.start()
        self.addCleanup(patch.stop)

    def commit(self):
        self.git("add", "-A")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.com", "-c", "commit.gpgsign=false", "commit", "-qm", "step")

    def remove(self):
        os.remove(self.zip)
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True).stdout

    def test_a_zip_still_in_chars_is_used_as_it_is(self):
        self.assertEqual(original.original("Hero", self.cache), self.zip)

    def test_a_removed_zip_comes_back_from_the_history_byte_for_byte(self):
        self.remove()
        with open(original.original("Hero", self.cache), "rb") as fh:
            self.assertEqual(fh.read(), self.bytes)

    def test_a_character_inside_the_zip_of_another_gets_a_zip_with_his_definition_only(self):
        self.remove()
        with mock.patch.dict(original.SHARED, {"Rival": ("Hero", "rival.def")}):
            with zipfile.ZipFile(original.original("Rival", self.cache)) as zf:
                self.assertEqual(zf.namelist(), ["Hero/rival.def", "Hero/hero.sff"])

    def test_a_source_lost_in_a_squash_is_fetched_by_its_full_commit(self):
        full = self.git("rev-parse", "HEAD").decode().strip()
        shallow = os.path.join(os.path.dirname(self.root), "shallow")
        self.git("checkout", "-q", "--orphan", "squashed")
        os.rename(self.zip, os.path.join(self.root, "umf.zip"))
        self.commit()
        self.git("config", "uploadpack.allowAnySHA1InWant", "true")
        subprocess.run(["git", "clone", "-q", "--depth", "1", f"file://{self.root}", shallow], check=True, capture_output=True)
        with mock.patch.object(original, "ROOT", shallow), mock.patch.dict(original.SQUASHED, {"Hero": full}):
            with open(original.original("Hero", self.cache), "rb") as fh:
                self.assertEqual(fh.read(), self.bytes)
        for commit in original.SQUASHED.values():
            self.assertRegex(commit, r"^[0-9a-f]{40}$")

    def test_an_unknown_name_says_how_to_reach_the_history(self):
        with self.assertRaisesRegex(FileNotFoundError, "git fetch --unshallow"):
            original.original("Nobody", self.cache)
        self.assertFalse(os.path.exists(self.cache))


if __name__ == "__main__":
    unittest.main()

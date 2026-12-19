"""pack_umf must refuse a missing source folder instead of overwriting the zip with an empty one."""
import os
import tempfile
import unittest
import zipfile
from unittest import mock

import pack_umf


class PackUmfTest(unittest.TestCase):
    def test_missing_source_folder_does_not_overwrite_existing_zip(self):
        # Typo in the name: the existing packed fighter must survive untouched.
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "umf"))
            target = os.path.join(root, "umf", "Fighter.zip")
            with zipfile.ZipFile(target, "w") as zf:
                zf.writestr("Fighter/fighter.def", "keep me")
            with self.assertRaises(FileNotFoundError):
                pack_umf.build("Fihgter", root=root)
            self.assertEqual(zipfile.ZipFile(target).namelist(), ["Fighter/fighter.def"])

    def test_missing_source_folder_creates_no_empty_zip(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, "umf"))
            with self.assertRaises(FileNotFoundError):
                pack_umf.build("Nope", root=root)
            self.assertFalse(os.path.exists(os.path.join(root, "umf", "Nope.zip")))

    def test_write_failure_keeps_existing_zip_and_cleans_temp_file(self):
        with tempfile.TemporaryDirectory() as root:
            umf = os.path.join(root, "umf")
            folder = os.path.join(umf, "Fighter")
            os.makedirs(folder)
            for name in ("a.txt", "b.txt"):
                with open(os.path.join(folder, name), "w") as f:
                    f.write(name)
            target = os.path.join(umf, "Fighter.zip")
            with zipfile.ZipFile(target, "w") as zf:
                zf.writestr("Fighter/old.def", "keep me")
            orig = zipfile.ZipFile.writestr
            calls = {"n": 0}

            def flaky(self, *args, **kwargs):
                calls["n"] += 1
                if calls["n"] == 2:
                    raise OSError("disk full")
                return orig(self, *args, **kwargs)

            with mock.patch.object(zipfile.ZipFile, "writestr", flaky):
                with self.assertRaises(OSError):
                    pack_umf.build("Fighter", root=root)
            self.assertEqual(zipfile.ZipFile(target).namelist(), ["Fighter/old.def"])
            self.assertEqual(sorted(os.listdir(umf)), ["Fighter", "Fighter.zip"])


if __name__ == "__main__":
    unittest.main()

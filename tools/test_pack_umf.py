"""pack_umf must refuse a missing source folder instead of overwriting the zip with an empty one."""
import os
import tempfile
import unittest
import zipfile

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


if __name__ == "__main__":
    unittest.main()

import unittest

import numpy as np

from wet_audit import analyze_array, fix_stray_islands


class WetAuditTest(unittest.TestCase):
    def test_detects_and_removes_tiny_stray_island(self):
        arr = np.zeros((32, 32, 4), dtype=np.uint8)
        arr[8:24, 8:24] = (200, 100, 80, 255)
        arr[2:4, 2:4] = (255, 0, 0, 255)  # 4px stray speck
        n_isl, holes, small, stray = analyze_array(arr)
        self.assertEqual(n_isl, 2)
        self.assertEqual(holes, 0)
        self.assertEqual(small, 0)
        self.assertEqual(len(stray), 1)
        self.assertEqual(stray[0]["size"], 4)

        cleaned, removed = fix_stray_islands(arr, max_speck=10)
        self.assertEqual(removed, 1)
        n_isl2, _, _, stray2 = analyze_array(cleaned)
        self.assertEqual(n_isl2, 1)
        self.assertEqual(stray2, [])

    def test_detects_interior_small_hole(self):
        arr = np.zeros((32, 32, 4), dtype=np.uint8)
        arr[6:26, 6:26] = (80, 90, 120, 255)
        arr[15:17, 15:17] = 0  # 4px pinhole inside body
        n_isl, holes, small, stray = analyze_array(arr, largest=10)
        self.assertEqual(n_isl, 1)
        self.assertEqual(holes, 1)
        self.assertEqual(small, 1)
        self.assertEqual(stray, [])


if __name__ == "__main__":
    unittest.main()

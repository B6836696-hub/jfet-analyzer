import unittest

from src.jfet_model import transfer_current, transfer_curve


class TransferTests(unittest.TestCase):
    def test_vgs_zero_gives_idss(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, 0.0), 8.0)

    def test_vgs_at_and_below_vp_is_cutoff(self):
        self.assertEqual(transfer_current(8.0, -4.0, -4.0), 0.0)
        self.assertEqual(transfer_current(8.0, -4.0, -5.0), 0.0)

    def test_shockley_midpoint(self):
        self.assertAlmostEqual(transfer_current(8.0, -4.0, -2.0), 2.0)

    def test_rejects_positive_vgs(self):
        with self.assertRaises(ValueError):
            transfer_current(8.0, -4.0, 0.5)

    def test_rejects_nonnegative_vp(self):
        with self.assertRaises(ValueError):
            transfer_current(8.0, 0.0, -1.0)
        with self.assertRaises(ValueError):
            transfer_current(8.0, 4.0, -1.0)

    def test_rejects_nonpositive_idss(self):
        with self.assertRaises(ValueError):
            transfer_current(0.0, -4.0, -2.0)

    def test_curve_endpoints_and_shape(self):
        pts = transfer_curve(8.0, -4.0, n_points=41)
        self.assertEqual(len(pts), 41)
        self.assertAlmostEqual(pts[0][0], -4.0)
        self.assertAlmostEqual(pts[-1][0], 0.0)
        self.assertAlmostEqual(pts[0][1], 0.0)
        self.assertAlmostEqual(pts[-1][1], 8.0)
        self.assertTrue(all(a[0] <= b[0] for a, b in zip(pts, pts[1:])))


if __name__ == "__main__":
    unittest.main()

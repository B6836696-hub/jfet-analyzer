import math
import unittest

from src.jfet_model import transfer_curve, transfer_current
from src.self_bias import solve_self_bias


class RegressionTests(unittest.TestCase):
    def test_curve_endpoints_never_exceed_zero(self):
        # VP=-1.89 with 41 samples used to produce a final VGS of ~2.2e-16,
        # which transfer_current rejected as VGS > 0.
        for vp in (-1.89, -0.23, -4.0):
            for n in (4, 41):
                pts = transfer_curve(8.0, vp, n_points=n)
                self.assertTrue(all(vgs <= 0.0 for vgs, _ in pts), (vp, n, pts[-1]))
                self.assertAlmostEqual(pts[-1][0], 0.0)
                self.assertAlmostEqual(pts[-1][1], 8.0)

    def test_rejects_non_finite_transfer_inputs(self):
        for args in (
            (float("nan"), -4.0, -2.0),
            (float("inf"), -4.0, -2.0),
            (8.0, float("nan"), -2.0),
            (8.0, -4.0, float("nan")),
            (8.0, -4.0, float("inf")),
        ):
            with self.assertRaises(ValueError):
                transfer_current(*args)

    def test_rejects_non_finite_self_bias_inputs(self):
        for args in (
            (float("nan"), 2.0, 1.0, 8.0, -4.0),
            (15.0, float("inf"), 1.0, 8.0, -4.0),
            (15.0, 2.0, float("nan"), 8.0, -4.0),
        ):
            with self.assertRaises(ValueError):
                solve_self_bias(*args)


if __name__ == "__main__":
    unittest.main()

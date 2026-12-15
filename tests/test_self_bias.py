import unittest

from src.self_bias import solve_self_bias


class SelfBiasTests(unittest.TestCase):
    def test_j4_normal_q_point(self):
        r = solve_self_bias(15.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(r["idq_ma"], 2.0, places=6)
        self.assertAlmostEqual(r["vgsq_v"], -2.0, places=6)
        self.assertAlmostEqual(r["vdsq_v"], 9.0, places=6)
        self.assertAlmostEqual(r["vdsat_v"], 2.0, places=6)
        self.assertEqual(r["status"], "VALID")
        self.assertAlmostEqual(-r["idq_ma"] * 1.0, r["vgsq_v"], places=6)

    def test_j5_low_vdd_emits_warning(self):
        r = solve_self_bias(6.0, 2.0, 1.0, 8.0, -4.0)
        self.assertAlmostEqual(r["idq_ma"], 2.0, places=6)
        self.assertAlmostEqual(r["vdsq_v"], 0.0, places=6)
        self.assertEqual(r["status"], "WARNING")
        self.assertIn("VDS", r["message"])

    def test_rejects_bad_passives(self):
        for args in [(15.0, 2.0, 0.0, 8.0, -4.0), (0.0, 2.0, 1.0, 8.0, -4.0)]:
            with self.assertRaises(ValueError):
                solve_self_bias(*args)

    def test_rejects_invalid_device(self):
        with self.assertRaises(ValueError):
            solve_self_bias(15.0, 2.0, 1.0, 8.0, 4.0)


if __name__ == "__main__":
    unittest.main()

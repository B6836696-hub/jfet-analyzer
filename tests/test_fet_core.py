import unittest

from src.fet_core import CASE_SPECS, solve_case


class FetCoreTests(unittest.TestCase):
    def test_coverage_ee01_to_ee09(self):
        self.assertEqual(set(CASE_SPECS), {"EE%02d" % i for i in range(1, 10)})

    def test_ee01_jfet_fixed(self):
        r = solve_case("EE01")
        self.assertAlmostEqual(r["idq_ma"], 4.5, places=4)
        self.assertAlmostEqual(r["vgsq_v"], -1.0, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 6.0, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee02_jfet_self(self):
        r = solve_case("EE02")
        self.assertAlmostEqual(r["idq_ma"], 2.0, places=4)
        self.assertAlmostEqual(r["vgsq_v"], -2.0, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 9.0, places=4)
        self.assertAlmostEqual(r["vg_v"], 0.0, places=4)
        self.assertAlmostEqual(r["vs_v"], 2.0, places=4)
        self.assertAlmostEqual(r["vd_v"], 11.0, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee03_jfet_divider_physical_root(self):
        r = solve_case("EE03")
        self.assertAlmostEqual(r["vg_v"], 3.0, places=4)
        self.assertAlmostEqual(r["idq_ma"], 4.1270167, places=4)
        self.assertAlmostEqual(r["vgsq_v"], -1.1270167, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 6.7459667, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee04_dmosfet_fixed_positive_vgs(self):
        r = solve_case("EE04")
        self.assertAlmostEqual(r["idq_ma"], 12.5, places=4)
        self.assertAlmostEqual(r["vgsq_v"], 1.0, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 8.75, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee05_dmosfet_self(self):
        r = solve_case("EE05")
        self.assertAlmostEqual(r["vgsq_v"], -0.9377423, places=4)
        self.assertAlmostEqual(r["idq_ma"], 4.6887112, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 11.7179022, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee06_dmosfet_divider(self):
        r = solve_case("EE06")
        self.assertAlmostEqual(r["vg_v"], 3.0, places=4)
        self.assertAlmostEqual(r["idq_ma"], 11.2660283, places=4)
        self.assertAlmostEqual(r["vgsq_v"], 0.7467943, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 7.1137802, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee07_emOSFET_fixed_and_cutoff(self):
        r = solve_case("EE07")
        self.assertAlmostEqual(r["idq_ma"], 4.0, places=4)
        self.assertAlmostEqual(r["vgsq_v"], 4.0, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 7.0, places=4)
        self.assertEqual(r["status"], "VALID")
        c = solve_case("EE07", {"VG": 1.0})
        self.assertEqual(c["status"], "CUTOFF")
        self.assertEqual(c["idq_ma"], 0.0)

    def test_ee08_emOSFET_divider_physical_root(self):
        r = solve_case("EE08")
        self.assertAlmostEqual(r["vg_v"], 5.0, places=4)
        self.assertAlmostEqual(r["idq_ma"], 2.0, places=4)
        self.assertAlmostEqual(r["vgsq_v"], 4.0, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 10.0, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_ee09_emOSFET_feedback_physical_root(self):
        r = solve_case("EE09")
        self.assertAlmostEqual(r["idq_ma"], 4.0, places=4)
        self.assertAlmostEqual(r["vgsq_v"], 4.0, places=4)
        self.assertAlmostEqual(r["vd_v"], 4.0, places=4)
        self.assertAlmostEqual(r["vdsq_v"], 4.0, places=4)
        self.assertEqual(r["status"], "VALID")

    def test_model_limits_and_invalid(self):
        self.assertEqual(solve_case("EE02", {"VDD": 6.0})["status"], "WARNING")
        self.assertEqual(solve_case("EE01", {"VG": 0.5})["status"], "INVALID")
        for bad in ({"IDSS": 0.0}, {"VP": 2.0}, {"RS": 0.0}, {"VDD": -1.0}):
            self.assertEqual(solve_case("EE02", bad)["status"], "INVALID")

    def test_sensitivity_rs_increase(self):
        a = solve_case("EE02")
        b = solve_case("EE02", {"RS": 1.5})
        self.assertLess(b["idq_ma"], a["idq_ma"])
        self.assertLess(b["vgsq_v"], a["vgsq_v"])

    def test_graph_payloads_consistent_with_q(self):
        r = solve_case("EE02")
        self.assertEqual(r["q_transfer"], (r["vgsq_v"], r["idq_ma"]))
        self.assertEqual(r["q_load"], (r["vdsq_v"], r["idq_ma"]))
        self.assertTrue(len(r["transfer_points"]) > 10)
        self.assertTrue(len(r["bias_points"]) > 10)
        self.assertAlmostEqual(r["load_line"]["vds_max"], 15.0)


if __name__ == "__main__":
    unittest.main()

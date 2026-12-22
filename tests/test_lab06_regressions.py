import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from src.fet_core import CASE_SPECS, solve_case
from src.web_app import build_handler


class Lab06RegressionTests(unittest.TestCase):
    def test_transfer_curve_brackets_q_and_keeps_reasonable_scale(self):
        for cid in CASE_SPECS:
            r = solve_case(cid)
            xs = [p[0] for p in r["transfer_points"]]
            ys = [p[1] for p in r["transfer_points"]]
            self.assertLessEqual(min(xs), r["q_transfer"][0], cid)
            self.assertGreaterEqual(max(xs), r["q_transfer"][0], cid)
            self.assertLessEqual(max(ys), max(r["idq_ma"] * 4, 1.0), cid)

    def test_dmosfet_transfer_extends_past_positive_q(self):
        r = solve_case("EE04", {"VG": 2.5})
        self.assertIn(r["status"], ("VALID", "WARNING"))
        self.assertGreaterEqual(max(p[0] for p in r["transfer_points"]), r["vgsq_v"])

    def test_invalid_solve_has_no_q_or_graph_payload(self):
        r = solve_case("EE01", {"VG": 0.5})
        self.assertEqual(r["status"], "INVALID")
        self.assertIsNone(r["q_transfer"])
        self.assertIsNone(r["q_load"])
        self.assertEqual(r["transfer_points"], [])
        self.assertEqual(r["bias_points"], [])

    def test_schematic_connects_vdd_to_rd(self):
        with open("web/app.js", encoding="utf-8") as f:
            js = f.read()
        self.assertIn('y1="35" x2="230" y2="47"', js)

    def test_schematic_uses_current_inputs(self):
        with open("web/app.js", encoding="utf-8") as f:
            js = f.read()
        self.assertIn("const p = (r && r.inputs) ? r.inputs : c.params", js)


class WebAppHardeningTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), build_handler())
        cls.port = cls.server.server_address[1]
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def post_raw(self, payload: str):
        req = urllib.request.Request(
            "http://127.0.0.1:%d/api/analyze" % self.port,
            data=payload.encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(req) as r:
            return r.status, r.read().decode("utf-8")

    def test_non_string_case_returns_400_json(self):
        try:
            st, body = self.post_raw('{"case": ["EE02"]}')
            self.assertEqual(st, 400)
            self.assertIn("error", json.loads(body))
        except urllib.error.HTTPError as e:
            self.assertEqual(e.code, 400)
            self.assertIn("error", json.loads(e.read().decode("utf-8")))

    def test_nonfinite_param_is_strict_json(self):
        st, body = self.post_raw('{"case": "EE02", "params": {"VDD": NaN}}')
        self.assertEqual(st, 200)
        self.assertNotIn("NaN", body)
        data = json.loads(body)
        self.assertEqual(data["status"], "INVALID")


if __name__ == "__main__":
    unittest.main()

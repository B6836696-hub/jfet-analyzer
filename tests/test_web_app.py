import json
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from src.web_app import build_handler


class WebAppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), build_handler())
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        with urllib.request.urlopen("http://127.0.0.1:%d%s" % (self.port, path)) as r:
            return r.status, r.read().decode("utf-8")

    def post(self, path, payload):
        req = urllib.request.Request(
            "http://127.0.0.1:%d%s" % (self.port, path),
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST",
        )
        with urllib.request.urlopen(req) as r:
            return r.status, json.loads(r.read().decode("utf-8"))

    def test_index_and_cases(self):
        st, body = self.get("/")
        self.assertEqual(st, 200)
        self.assertIn("FET", body)
        st, body = self.get("/api/cases")
        self.assertEqual(st, 200)
        self.assertEqual(len(json.loads(body)), 9)

    def test_analyze_endpoint(self):
        st, data = self.post("/api/analyze", {"case": "EE02"})
        self.assertEqual(st, 200)
        self.assertAlmostEqual(data["idq_ma"], 2.0, places=4)
        self.assertEqual(data["status"], "VALID")

    def test_analyze_invalid_input_returns_status(self):
        st, data = self.post("/api/analyze", {"case": "EE02", "params": {"VDD": 6.0}})
        self.assertEqual(st, 200)
        self.assertEqual(data["status"], "WARNING")

    def test_static_web_assets(self):
        st, body = self.get("/web/app.js")
        self.assertEqual(st, 200)
        self.assertIn("api/analyze", body)


if __name__ == "__main__":
    unittest.main()

"""Stdlib HTTP server for the Lab 06 FET Bias & Q-Point Web Analyzer.

Run: python -m src.web_app --port 8000
Then open http://127.0.0.1:8000
"""

import argparse
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

from src.fet_core import CASE_SPECS, INPUT_LABELS, solve_case

ROOT = Path(__file__).resolve().parent.parent
WEB_DIR = ROOT / "web"


def build_handler():
    """Return the request handler class (factory keeps ROOT/WEB_DIR injectable)."""
    web_root = WEB_DIR.resolve()

    class Handler(BaseHTTPRequestHandler):
        def _send(self, status: int, body, content_type: str = "application/json; charset=utf-8") -> None:
            data = body.encode("utf-8") if isinstance(body, str) else body
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def _send_file(self, target: Path) -> None:
            ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
            if ctype.startswith("text/") or ctype in ("application/javascript",):
                ctype += "; charset=utf-8"
            self._send(200, target.read_bytes(), ctype)

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/api/cases":
                cases = [
                    {
                        "id": cid,
                        "device": spec["device"],
                        "bias": spec["bias"],
                        "params": spec["params"],
                        "labels": {k: INPUT_LABELS[k] for k in spec["params"]},
                        "equation": spec["equation"],
                    }
                    for cid, spec in CASE_SPECS.items()
                ]
                self._send(200, json.dumps(cases, ensure_ascii=False))
                return
            if path in ("/", "/index.html"):
                target = web_root / "index.html"
            elif path.startswith("/web/"):
                target = (web_root / path[len("/web/"):]).resolve()
                if web_root not in target.parents and target != web_root:
                    self._send(403, json.dumps({"error": "forbidden"}))
                    return
            else:
                self._send(404, json.dumps({"error": "not found"}))
                return
            if target.is_file():
                self._send_file(target)
            else:
                self._send(404, json.dumps({"error": "not found"}))

        def do_POST(self) -> None:
            if urlparse(self.path).path != "/api/analyze":
                self._send(404, json.dumps({"error": "not found"}))
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8"))
            except (ValueError, UnicodeDecodeError):
                self._send(400, json.dumps({"error": "invalid JSON body"}))
                return
            if not isinstance(body, dict) or not isinstance(body.get("case"), str):
                self._send(400, json.dumps({"error": "missing or invalid 'case' (must be a string)"}))
                return
            params = body.get("params") or {}
            if not isinstance(params, dict):
                self._send(400, json.dumps({"error": "'params' must be an object"}))
                return
            result = solve_case(body["case"], params)
            self._send(200, json.dumps(result, ensure_ascii=False, allow_nan=False))

        def log_message(self, fmt, *args):
            pass

    return Handler


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="FET Bias & Q-Point Web Analyzer")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    server = ThreadingHTTPServer(("127.0.0.1", args.port), build_handler())
    print("FET Q-Point Analyzer ready at http://127.0.0.1:%d" % args.port)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

"""GET /jobs?city=Pune&q=analyst[&fresher_only=false] -> JSON list, newest first.

Stdlib only: Vercel's Python runtime picks up `handler`; `python server.py` runs it locally.
"""
import json, os, sys
from http.server import BaseHTTPRequestHandler
from urllib.parse import urlsplit, parse_qs

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from jobfeed.feed import load, search  # noqa: E402

JOBS = load()  # 325 rows: load once per process, not per request
FALSE = {"0", "false", "no", "off"}


class handler(BaseHTTPRequestHandler):
    def _send(self, status, body):
        data = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.rstrip("/") not in ("/jobs", "/api/jobs"):
            return self._send(404, {"error": "not found", "try": "/jobs?city=Pune&q=analyst"})
        qs = {k: v[-1] for k, v in parse_qs(url.query).items()}
        fresher_only = qs.get("fresher_only", "true").strip().lower() not in FALSE
        self._send(200, search(JOBS, city=qs.get("city"), role_contains=qs.get("q"), fresher_only=fresher_only))

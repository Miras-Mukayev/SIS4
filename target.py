"""
target.py - small server for SIS 4 load testing (modified from the practice version).

Run it:   python3 target.py
It listens on http://127.0.0.1:8000

Changes from the practice version:
  1. WORKERS raised from 5 to 8.
  2. Work time now depends on the endpoint: /items/42 (detail) is
     deliberately slower (0.12 s) than /items (list, 0.04 s).
"""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

WORKERS = 8                      # how many requests the server works on at once
WORK_SECONDS = {
    "/items": 0.04,              # list: fast
    "/items/42": 0.12,           # detail: deliberately slow
}
DEFAULT_WORK = 0.04

gate = threading.Semaphore(WORKERS)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        with gate:                      # only WORKERS get through here at a time
            time.sleep(WORK_SECONDS.get(self.path, DEFAULT_WORK))
            body = json.dumps({"ok": True, "path": self.path}).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, *args):
        pass                            # quiet, so you can watch Locust instead


if __name__ == "__main__":
    # Capacity for a 70/30 list/detail mix (see prediction.md)
    avg_work = 0.7 * WORK_SECONDS["/items"] + 0.3 * WORK_SECONDS["/items/42"]
    print("listening on http://127.0.0.1:8000")
    print(f"workers: {WORKERS}, average work per request (70/30 mix): {avg_work:.3f} s")
    print(f"theoretical capacity: {WORKERS} / {avg_work:.3f} = {WORKERS / avg_work:.0f} requests per second")
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
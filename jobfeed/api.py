"""Run with python -m jobfeed.api; GET /jobs?city=Pune&q=analyst."""
import argparse
import json
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from .feed import fresher_feed, load, search


def make_handler(jobs, serve_frontend=True):
    class JobsHandler(BaseHTTPRequestHandler):
        def send_json(self, status, payload):
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            parsed = urlsplit(self.path)
            assets = {"/": ("index.html", "text/html; charset=utf-8"),
                      "/styles.css": ("styles.css", "text/css; charset=utf-8"),
                      "/app.js": ("app.js", "text/javascript; charset=utf-8")}
            if serve_frontend and parsed.path in assets:
                name, content_type = assets[parsed.path]
                path = Path(__file__).resolve().parent.parent / "frontend" / name
                try:
                    body = path.read_bytes()
                except FileNotFoundError:
                    self.send_json(404, {"error": "Frontend asset not found"})
                    return
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(body)))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.end_headers()
                self.wfile.write(body)
                return
            if parsed.path in {"/cities", "/api/cities"}:
                self.send_json(200, sorted({job["city"] for job in fresher_feed(jobs)}))
                return
            if parsed.path not in {"/jobs", "/api/jobs"}:
                self.send_json(404, {"error": "Not found"})
                return
            params = parse_qs(parsed.query, keep_blank_values=True)
            fresher = params.get("fresher_only", ["true"])[0].casefold()
            if fresher not in {"true", "false"}:
                self.send_json(400, {"error": "fresher_only must be true or false"})
                return
            results = search(jobs, city=params.get("city", [None])[0],
                             role_contains=params.get("q", [None])[0],
                             fresher_only=fresher == "true")
            self.send_json(200, results)

    return JobsHandler


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    with ThreadingHTTPServer((args.host, args.port), make_handler(load())) as server:
        print(f"Job feed listening on http://{args.host}:{args.port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

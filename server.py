"""Run the Cyber Connect local preview and inspect incoming requests."""

from html import escape
from urllib.parse import urlsplit
import argparse
import json
import logging
import os
import re
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from uuid import uuid4

PUBLIC = Path(__file__).resolve().parent / "public"
DATABASE = Path(os.environ.get("CYBER_CONNECT_DB", PUBLIC.parent / "data" / "inbox.sqlite3"))
SERVICES = {name for name, *_ in json.loads((PUBLIC / "services.json").read_text())}
ASSETS = {
    "/": ("index.html", "text/html"),
    "/style.css": ("style.css", "text/css"),
    "/app.js": ("app.js", "text/javascript"),
    "/fonts/instrument-sans.woff2": ("fonts/instrument-sans.woff2", "font/woff2"),
    "/fonts/source-serif-4.woff2": ("fonts/source-serif-4.woff2", "font/woff2"),
    "/station-wordmark-white.svg": ("station-wordmark-white.svg", "image/svg+xml"),
    "/security-hardware.jpg": ("security-hardware.jpg", "image/jpeg"),
    "/project-discussion.jpg": ("project-discussion.jpg", "image/jpeg"),
    "/services.json": ("services.json", "application/json"),
    "/company/": ("company/index.html", "text/html"),
    "/privacy/": ("privacy/index.html", "text/html"),
    "/providers/": ("providers/index.html", "text/html"),
    "/vendors/": ("vendors/index.html", "text/html"),
}
PREVIEW_PAGES = {"/company/", "/privacy/"}

SERVICE_PATHS = sorted(PUBLIC.glob("services/*/index.html"))
for page in SERVICE_PATHS:
    route = "/" + page.parent.relative_to(PUBLIC).as_posix() + "/"
    ASSETS[route] = (page.relative_to(PUBLIC), "text/html")

for logo in (PUBLIC / "vendors" / "logos").glob("*.png"):
    path = logo.relative_to(PUBLIC).as_posix()
    ASSETS["/" + path] = (path, "image/png")

SITE_ORIGIN = os.environ.get("CYBER_CONNECT_SITE_ORIGIN", "").rstrip("/")
if SITE_ORIGIN:
    origin = urlsplit(SITE_ORIGIN)
    if origin.scheme != "https" or not origin.hostname or origin.username or origin.password or origin.path or origin.query or origin.fragment:
        raise ValueError("CYBER_CONNECT_SITE_ORIGIN must be the public HTTPS origin")


def connect():
    return sqlite3.connect(DATABASE, timeout=10)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, _format, *_args):
        # Avoid recording visitor addresses and request URLs in the preview.
        pass

    def respond(self, code, body, content_type):
        self.send_response(code)
        if content_type.startswith("text/") or content_type in {"application/json", "application/xml"}:
            content_type += "; charset=utf-8"
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; object-src 'none'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'")
        if not SITE_ORIGIN:
            self.send_header("X-Robots-Tag", "noindex")
        self.end_headers()
        self.wfile.write(body)

    def json_response(self, code, data):
        self.respond(code, json.dumps(data).encode(), "application/json")

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/robots.txt":
            rules = "User-agent: *\n"
            rules += f"Allow: /\nSitemap: {SITE_ORIGIN}/sitemap.xml\n" if SITE_ORIGIN else "Disallow: /\n"
            self.respond(200, rules.encode(), "text/plain")
            return
        if path == "/sitemap.xml" and SITE_ORIGIN:
            urls = "".join(f"<url><loc>{escape(SITE_ORIGIN + route)}</loc></url>"
                           for route, (_, mime) in ASSETS.items()
                           if mime == "text/html" and route not in PREVIEW_PAGES)
            sitemap = f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>'
            self.respond(200, sitemap.encode(), "application/xml")
            return
        asset = ASSETS.get(path)
        if asset is None:
            self.send_error(404)
            return
        filename, content_type = asset
        body = (PUBLIC / filename).read_bytes()
        if content_type == "text/html" and SITE_ORIGIN:
            canonical = f'<link rel="canonical" href="{escape(SITE_ORIGIN + path)}">'
            body = body.replace(b"</head>", canonical.encode() + b"</head>")
        self.respond(200, body, content_type)

    def do_POST(self):
        if self.path not in {"/api/requests", "/api/provider-applications"}:
            self.send_error(404)
            return
        if self.headers.get_content_type() != "application/json":
            self.json_response(415, {"error": "Refresh the page and submit the form again."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if not 0 < length <= 24000:
            self.json_response(400, {"error": "The request is empty or too large."})
            return
        try:
            payload = json.loads(self.rfile.read(length))
            fields = [payload[key] for key in ("service", "email", "brief")]
            if not all(isinstance(field, str) for field in fields):
                raise ValueError
            service, email, brief = (field.strip() for field in fields)
        except (ValueError, KeyError, TypeError):
            self.json_response(400, {"error": "Complete the form and try again."})
            return

        valid_service = (service == "Provider application" if self.path == "/api/provider-applications"
                         else service in SERVICES)
        if not valid_service or not brief or len(brief) > 3000:
            self.json_response(400, {"error": "Check the required fields and keep your response under 3,000 characters."})
            return
        if len(email) > 254 or not re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", email):
            self.json_response(400, {"error": "Enter a valid work email address."})
            return

        reference = uuid4().hex[:12]
        try:
            with closing(connect()) as db, db:
                db.execute(
                    "INSERT INTO requests (reference, service, email, brief) VALUES (?, ?, ?, ?)",
                    (reference, service, email, brief),
                )
        except sqlite3.Error:
            logging.error("Could not save an inquiry to the local inbox")
            self.json_response(503, {"error": "We could not save your request. Please try again."})
            return
        self.json_response(201, {"reference": reference})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--inbox", action="store_true", help="Print saved project requests")
    args = parser.parse_args()
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    with closing(connect()) as db, db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                reference TEXT PRIMARY KEY,
                received_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                service TEXT NOT NULL,
                email TEXT NOT NULL,
                brief TEXT NOT NULL
            )
        """)
        if args.inbox:
            db.row_factory = sqlite3.Row
            requests = db.execute("SELECT * FROM requests ORDER BY received_at DESC, rowid DESC")
            print(json.dumps([dict(request) for request in requests], indent=2))
            return
    with ThreadingHTTPServer(("127.0.0.1", args.port), Handler) as server:
        print(f"Cyber Connect is running at http://127.0.0.1:{server.server_port}", flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()

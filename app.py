#!/usr/bin/env python3
"""
app.py - starts the Critical Care console.

    python3 app.py                 open on the first free port from 8000
    python3 app.py --port 9000     pick the port yourself
    python3 app.py --no-browser    start the server without opening a browser

Only the Python standard library is used, so there is nothing to install. The
server listens on 127.0.0.1 and is not reachable from other machines.
"""

import argparse
import json
import mimetypes
import os
import socket
import sys
import threading
import traceback
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
STATIC = os.path.join(HERE, "static")

sys.path.insert(0, HERE)
import api  # noqa: E402

MAX_BODY = 4 * 1024 * 1024


class Handler(BaseHTTPRequestHandler):
    server_version = "CriticalCare/1.0"
    protocol_version = "HTTP/1.1"

    # -- helpers -----------------------------------------------------------
    def send_json(self, payload, status=200):
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    def send_file(self, relpath):
        # Resolve inside static/ only, so a crafted path cannot escape the folder.
        target = os.path.realpath(os.path.join(STATIC, relpath.lstrip("/")))
        root = os.path.realpath(STATIC)
        if not (target == root or target.startswith(root + os.sep)) or not os.path.isfile(target):
            self.send_error(404, "Not found")
            return
        ctype = mimetypes.guess_type(target)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "application/json"):
            ctype += "; charset=utf-8"
        with open(target, "rb") as f:
            raw = f.read()
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(raw)

    # -- routing -----------------------------------------------------------
    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/", "/index.html"):
            self.send_file("index.html")
        elif path.startswith("/static/"):
            self.send_file(path[len("/static/"):])
        elif path == "/favicon.ico":
            self.send_response(204)
            self.send_header("Content-Length", "0")
            self.end_headers()
        else:
            self.send_error(404, "Not found")

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if not path.startswith("/api/"):
            self.send_error(404, "Not found")
            return
        try:
            length = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            length = 0
        if length > MAX_BODY:
            self.send_json({"error": "Request too large."}, 413)
            return
        raw = self.rfile.read(length) if length else b""
        try:
            body = json.loads(raw.decode("utf-8")) if raw else {}
        except (ValueError, UnicodeDecodeError):
            self.send_json({"error": "Could not read the request."}, 400)
            return

        action = path[len("/api/"):]
        try:
            result = api.dispatch(action, body)
            if "ok" not in result:
                result["ok"] = True
            self.send_json(result)
        except api.ApiError as exc:
            self.send_json({"ok": False, "error": str(exc)}, 200)
        except Exception:
            traceback.print_exc()
            self.send_json(
                {"ok": False,
                 "error": "The module raised an unexpected error. The terminal has the details."},
                200,
            )

    def log_message(self, fmt, *args):
        if "--verbose" in sys.argv:
            sys.stderr.write("  %s\n" % (fmt % args))


def free_port(start, tries=20):
    for offset in range(tries):
        port = start + offset
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return None


def main():
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--verbose", action="store_true")
    args = parser.parse_args()

    port = free_port(args.port)
    if port is None:
        print(f"Ports {args.port} to {args.port + 19} are all in use. "
              f"Try python3 app.py --port 9500")
        return 1

    url = f"http://127.0.0.1:{port}/"
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print("Critical Care console")
    print(f"  {url}")
    print(f"  {api.SESSION.table.count} patients loaded, "
          f"{len(api.SESSION.graph.adjacency_list)} departments on the plan")
    print("  Ctrl+C to stop\n")

    if not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())

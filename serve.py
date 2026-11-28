"""Tiny dev server: `python serve.py [port]`. Standard library only.

Serves:
  /            -> site/        (the website shell + markdown content)
  /examples/*  -> examples/    (runnable code, embedded in pages via `@include`)
"""
import http.server
import os
import sys
import threading
import webbrowser

ROOT = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(ROOT, "site")
EXAMPLES = os.path.join(ROOT, "examples")


class Handler(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        path = path.split("?", 1)[0].split("#", 1)[0]
        if path.startswith("/examples/"):
            base, rel = EXAMPLES, path[len("/examples/"):]
        else:
            base, rel = SITE, path.lstrip("/")
        full = os.path.normpath(os.path.join(base, rel))
        if not full.startswith(base):  # block path traversal
            return os.path.join(SITE, "index.html")
        return full

    def end_headers(self):
        self.send_header("Cache-Control", "no-store")  # edit md, refresh, see it
        super().end_headers()

    def log_message(self, *args):
        pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    server = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    url = f"http://127.0.0.1:{port}/"
    print(f"Serving {url}  (Ctrl+C to stop)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

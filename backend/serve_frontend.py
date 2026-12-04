"""Local-only static preview for the bundled Vite dist, with /api proxy.
Run alongside uvicorn :8000. Never bind this simple demo server to public hosts.
"""

from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json, os


class Handler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/api/") or self.path == "/health":
            self.proxy()
        else:
            super().do_GET()

    def do_POST(self):
        self.proxy()

    def do_PATCH(self):
        self.proxy()

    def proxy(self):
        if not (self.path.startswith("/api/") or self.path == "/health"):
            self.send_error(404)
            return
        length = int(self.headers.get("Content-Length", 0))
        if length > 100000:
            self.send_error(413)
            return
        data = self.rfile.read(length) if length else None
        headers = {
            k: self.headers[k]
            for k in ("Content-Type", "Authorization", "Idempotency-Key")
            if k in self.headers
        }
        request = Request(
            os.getenv("BACKEND_URL", "http://127.0.0.1:8000") + self.path,
            data=data,
            headers=headers,
            method=self.command,
        )
        try:
            with urlopen(request, timeout=15) as response:
                self.reply(
                    response.status,
                    response.read(),
                    response.headers.get("Content-Type", "application/json"),
                )
        except HTTPError as e:
            self.reply(
                e.code, e.read(), e.headers.get("Content-Type", "application/json")
            )
        except URLError:
            self.reply(
                502,
                json.dumps(
                    {
                        "detail": "Không kết nối được máy chủ. Kiểm tra kết nối rồi tải lại."
                    }
                ).encode(),
                "application/json",
            )

    def reply(self, status, data, mime):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


if __name__ == "__main__":
    root = Path(__file__).resolve().parent.parent / "frontend" / "dist"
    port = int(os.getenv("FRONTEND_PORT", "5173"))
    print(f"Local demo: http://127.0.0.1:{port}")
    ThreadingHTTPServer(
        ("127.0.0.1", port), partial(Handler, directory=str(root))
    ).serve_forever()

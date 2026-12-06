"""Local zero-dependency HTTP server for the YT Shorts 3D Automation Dashboard."""

import functools
import http.server
import socketserver
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PORT = 8765


def main() -> None:
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(ROOT))
    with socketserver.TCPServer(("127.0.0.1", PORT), handler) as httpd:
        print(f"Dashboard running at http://127.0.0.1:{PORT}/dashboard/")
        httpd.serve_forever()


if __name__ == "__main__":
    main()

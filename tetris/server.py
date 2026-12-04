"""index.html을 로컬에서 서비스하는 간단한 서버.  실행: uv run python server.py"""
import http.server
import socketserver
from pathlib import Path

HOST, PORT = "127.0.0.1", 8000
ROOT = Path(__file__).parent


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)


if __name__ == "__main__":
    with socketserver.TCPServer((HOST, PORT), Handler) as srv:
        print(f"Tetris: http://{HOST}:{PORT}  (종료: Ctrl+C)")
        srv.serve_forever()

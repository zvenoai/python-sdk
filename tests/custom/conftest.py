"""Локальный мок-сервер ZvenoAI: записывает запросы и отдаёт заданные ответы."""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Tuple

import pytest


class SSE:
    """Ответ сервера в виде потока событий."""

    def __init__(self, events: List[Any], named: bool = False) -> None:
        # named=True — формат Anthropic Messages: строка event: с типом события и без [DONE] в конце.
        self.events = events
        self.named = named

    def encode(self) -> bytes:
        if self.named:
            return "".join(f"event: {e['type']}\ndata: {json.dumps(e)}\n\n" for e in self.events).encode()
        return "".join(f"data: {json.dumps(e)}\n\n" for e in self.events).encode() + b"data: [DONE]\n\n"


class Held:
    """Отказ долгого запроса: HTTP 200, пробелы удержания соединения и тело ошибки."""

    def __init__(self, body: Any) -> None:
        self.payload = b"\n         \n" * 3 + json.dumps(body).encode()


class MockServer:
    def __init__(self) -> None:
        self.routes: Dict[Tuple[str, str], Tuple[int, Any]] = {}
        self.once: Dict[Tuple[str, str], List[Tuple[int, Any]]] = {}
        self.requests: List[Dict[str, Any]] = []
        server = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args: Any) -> None:
                pass

            def _read_body(self) -> bytes:
                if self.headers.get("Transfer-Encoding") != "chunked":
                    return self.rfile.read(int(self.headers.get("Content-Length") or 0))
                # httpx шлёт файл без известного размера частями
                body = b""
                while size := int(self.rfile.readline(), 16):
                    body += self.rfile.read(size)
                    self.rfile.readline()
                self.rfile.readline()
                return body

            def _handle(self, method: str) -> None:
                raw = self._read_body()
                path, _, query = self.path.partition("?")
                server.requests.append(
                    {
                        "method": method,
                        "path": path,
                        "query": query,
                        "headers": {k.lower(): v for k, v in self.headers.items()},
                        "json": json.loads(raw) if raw and "json" in (self.headers.get("Content-Type") or "") else None,
                        "raw": raw,
                    }
                )
                queued = server.once.get((method, path))
                status, body = queued.pop(0) if queued else server.routes.get((method, path), (404, {"error": {"code": 404, "message": "not found"}}))
                if isinstance(body, SSE):
                    payload = body.encode()
                    content_type = "text/event-stream"
                elif isinstance(body, Held):
                    payload, content_type = body.payload, "application/json"
                elif isinstance(body, bytes):
                    payload, content_type = body, "application/octet-stream"
                else:
                    payload = json.dumps(body).encode()
                    content_type = "application/json"
                self.send_response(status)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)

            def do_GET(self) -> None:
                self._handle("GET")

            def do_DELETE(self) -> None:
                self._handle("DELETE")

            def do_POST(self) -> None:
                self._handle("POST")

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()

    def on(self, method: str, path: str, body: Any, status: int = 200) -> None:
        self.routes[(method, path)] = (status, body)

    def on_once(self, method: str, path: str, body: Any, status: int = 200) -> None:
        """Ответ на один следующий запрос; дальше отвечает маршрут из on()."""
        self.once.setdefault((method, path), []).append((status, body))

    @property
    def last(self) -> Dict[str, Any]:
        return self.requests[-1]


@pytest.fixture
def server():
    s = MockServer()
    yield s
    s.httpd.shutdown()


CHAT_COMPLETION = {
    "id": "gen-1",
    "object": "chat.completion",
    "created": 1,
    "model": "anthropic/claude-sonnet-4.5",
    "choices": [{"index": 0, "message": {"role": "assistant", "content": "ок"}, "finish_reason": "stop"}],
    "usage": {"prompt_tokens": 3, "completion_tokens": 1, "total_tokens": 4},
}

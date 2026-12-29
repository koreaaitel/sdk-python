"""client.v3beta — 생성한 v3 클라이언트를 KAT 에 이은 부분. 생성한 코드 자체가 아니라 우리가 기대는 동작을 본다."""

from __future__ import annotations

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

import httpx
import pytest

from koreaaitel import KAT, AsyncKAT

CALL: dict[str, Any] = {
    "callId": "CA1", "status": "brand_new", "direction": "outbound", "from": "+827000000000", "to": "+821000000000",
    "presentedFrom": None, "forwardedFrom": None, "callerIdRestricted": None, "startedAt": "2026-12-28T08:28:33.000Z",
    "answeredAt": None, "endedAt": None, "durationSeconds": None, "answeredBy": None, "parentCallId": None, "batchId": None,
    "recording": {"enabled": None, "path": None}, "hangup": None, "transfer": None, "futureField": 1,
}


class _Server(ThreadingHTTPServer):
    requests: list[tuple[str, dict[str, str]]]
    fail_first: bool


class _Handler(BaseHTTPRequestHandler):
    server: _Server

    def log_message(self, *_: Any) -> None: ...

    def do_GET(self) -> None:
        self.server.requests.append((self.path, dict(self.headers)))
        if self.server.fail_first:
            self.server.fail_first = False
            return self._json(503, {"error": "잠시 뒤", "code": "temporarily_unavailable"})
        if self.path.startswith("/v3/calls/"):
            return self._json(404, {"error": "통화를 찾을 수 없습니다", "code": "call_not_found"})
        last = "cursor=next" in self.path
        return self._json(200, {"data": [CALL], "nextCursor": None if last else "next"})

    def _json(self, status: int, body: dict[str, Any]) -> None:
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


@pytest.fixture
def server() -> Iterator[_Server]:
    httpd = _Server(("127.0.0.1", 0), _Handler)
    httpd.requests, httpd.fail_first = [], False
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield httpd
    httpd.shutdown()
    httpd.server_close()


def _options(server: _Server, **more: Any) -> dict[str, Any]:
    return {"api_key": "sk_test", "account_id": "AC1", "base_url": f"http://127.0.0.1:{server.server_port}", **more}


def test_목록은_다음_페이지까지_읽고_모르는_값도_받는다(server: _Server) -> None:
    client = KAT(**_options(server))
    calls = list(client.v3beta.calls.list(status=["completed", "no_answer"], limit=1))
    assert [call.status for call in calls] == ["brand_new", "brand_new"]
    assert calls[0].from_ == "+827000000000"
    first, second = (path for path, _ in server.requests)
    assert first == "/v3/calls?status=completed&status=no_answer&limit=1"
    assert second == first + "&cursor=next"
    headers = server.requests[0][1]
    assert headers["Authorization"] == "Bearer sk_test"
    assert headers["User-Agent"].startswith("koreaaitel-python/")


def test_max_retries_를_따른다(server: _Server) -> None:
    server.fail_first = True
    assert list(KAT(**_options(server)).v3beta.calls.list(cursor="next"))
    assert len(server.requests) == 2

    server.fail_first = True
    with pytest.raises(Exception) as raised:
        list(KAT(**_options(server, max_retries=0)).v3beta.calls.list(cursor="next"))
    assert "503" in str(raised.value)
    assert len(server.requests) == 3


def test_없는_통화는_상태와_code_를_준다(server: _Server) -> None:
    from koreaaitel.v3beta.errors import NotFoundError

    with pytest.raises(NotFoundError) as raised:
        KAT(**_options(server)).v3beta.calls.get("none")
    assert raised.value.status_code == 404
    assert raised.value.body.code == "call_not_found"


def test_고객이_준_httpx_클라이언트를_쓴다() -> None:
    seen: list[str] = []

    def answer(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        return httpx.Response(200, json={"data": [], "nextCursor": None})

    http_client = httpx.Client(transport=httpx.MockTransport(answer))
    client = KAT(api_key="sk", account_id="AC1", http_client=http_client)
    assert list(client.v3beta.calls.list()) == []
    assert seen == ["/v3/calls"]


async def test_비동기도_다음_페이지까지_읽는다(server: _Server) -> None:
    client = AsyncKAT(**_options(server))
    assert [call.call_id async for call in client.v3beta.calls.list(limit=1)] == ["CA1", "CA1"]


def test_v3beta_를_안_쓰면_불러오지_않는다() -> None:
    import subprocess
    import sys

    code = "import sys, koreaaitel; assert not [m for m in sys.modules if m.startswith('koreaaitel.v3beta')]"
    subprocess.run([sys.executable, "-c", code], check=True)

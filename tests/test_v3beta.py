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
    "recording": {"enabled": True, "status": "completed"}, "hangup": None, "transfer": None, "futureField": 1,
}


TRANSCRIPT = {"callId": "CA1", "status": "pending", "failureCode": None, "completedAt": None}
SEGMENT = {"speaker": "speaker_0", "startSeconds": 0.42, "endSeconds": 2.11, "text": "안녕하세요"}
MESSAGE = {
    "messageId": "MG1", "status": "failed", "failureCode": "brand_new", "deliveryConfirmed": None, "type": "alimtalk", "direction": "outbound",
    "from": "+827000000000", "to": "+821000000000", "text": None, "alimtalk": {"channelId": "ch", "templateId": None, "body": "본문"}, "brandMessage": None, "fallbackMessageId": "MG2", "fallbackOfMessageId": None,
    "createdAt": "2026-12-28T08:28:33.000Z", "updatedAt": "2026-12-28T08:28:38.000Z", "futureField": 1,
}


class _Server(ThreadingHTTPServer):
    requests: list[tuple[str, dict[str, str]]]
    bodies: list[Any]
    fail_first: bool
    storage: str


class _Handler(BaseHTTPRequestHandler):
    server: _Server

    def log_message(self, *_: Any) -> None: ...

    def _recording(self) -> None:
        if not self.path.endswith("/content"):
            return self._json(200, {"callId": "CA1", "status": "completed"})
        if "saving" in self.path:
            return self._json(409, {"error": "녹음을 저장하고 있습니다", "code": "recording_not_ready"})
        self.send_response(302)
        self.send_header("Location", self.server.storage)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def do_GET(self) -> None:
        self.server.requests.append((self.path, dict(self.headers)))
        if self.server.fail_first:
            self.server.fail_first = False
            return self._json(503, {"error": "잠시 뒤", "code": "temporarily_unavailable"})
        if self.path.startswith("/v3/calls/"):
            return self._json(404, {"error": "통화를 찾을 수 없습니다", "code": "call_not_found"})
        if self.path.startswith("/v3/recordings/"):
            return self._recording()
        if self.path.startswith("/v3/transcripts/"):
            return self._json(200, {**TRANSCRIPT, "status": "completed", "completedAt": "2026-12-28T08:31:02.000Z", "segments": [SEGMENT]})
        if self.path.startswith("/v3/messages/"):
            return self._json(200, MESSAGE)
        last = "cursor=next" in self.path
        return self._json(200, {"data": [MESSAGE if self.path.startswith("/v3/messages") else CALL], "nextCursor": None if last else "next"})

    def do_POST(self) -> None:
        self.server.requests.append((self.path, dict(self.headers)))
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.server.bodies.append(body)
        if self.path == "/v3/messages":
            if self.server.fail_first:
                return self._json(503, {"error": "잠시 뒤", "code": "temporarily_unavailable"})
            return self._json(201, {**MESSAGE, "type": "text", "status": "queued", "alimtalk": None, "text": {"format": "mms", "subject": None, "body": "본문", "media": [{"path": "/v1/x"}]}})
        if self.path == "/v3/calls":
            if self.server.fail_first:
                self.server.fail_first = False
                return self._json(503, {"error": "잠시 뒤", "code": "temporarily_unavailable"})
            return self._json(201, {**CALL, "status": "queued", "failureCode": None, "callerAccess": None, "metadata": body.get("metadata"), "transfers": []})
        if body["callId"] == "saving":
            return self._json(409, {"error": "녹음을 저장하고 있습니다", "code": "recording_not_ready"})
        if body["callId"] == "none":
            return self._json(422, {"error": "통화 녹음이 없습니다", "code": "no_recording"})
        return self._json(200 if body["callId"] == "again" else 201, {**TRANSCRIPT, "callId": body["callId"]})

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
    httpd.requests, httpd.bodies, httpd.fail_first = [], [], False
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


def test_전사를_만들고_읽는다(server: _Server) -> None:
    transcripts = KAT(**_options(server)).v3beta.transcripts
    assert transcripts.create(call_id="CA1", idempotency_key="key-1").status == "pending"
    path, headers = server.requests[0]
    assert (path, headers["Idempotency-Key"], server.bodies) == ("/v3/transcripts", "key-1", [{"callId": "CA1"}])
    assert transcripts.create(call_id="again").call_id == "again"
    assert "Idempotency-Key" not in server.requests[1][1]

    transcript = transcripts.get("CA1")
    assert server.requests[2][0] == "/v3/transcripts/CA1"
    assert transcript.status == "completed"
    assert transcript.segments is not None
    assert (transcript.segments[0].start_seconds, transcript.segments[0].text) == (0.42, "안녕하세요")


def test_전사_오류는_상태별_클래스와_code_를_주고_다시_보내지_않는다(server: _Server) -> None:
    from koreaaitel.v3beta.errors import ConflictError, UnprocessableEntityError

    transcripts = KAT(**_options(server)).v3beta.transcripts
    with pytest.raises(ConflictError) as conflict:
        transcripts.create(call_id="saving")
    assert conflict.value.body.code == "recording_not_ready"
    with pytest.raises(UnprocessableEntityError) as unprocessable:
        transcripts.create(call_id="none")
    assert unprocessable.value.body.code == "no_recording"
    assert len(server.requests) == 2


async def test_비동기로_전사를_만들고_읽는다(server: _Server) -> None:
    transcripts = AsyncKAT(**_options(server)).v3beta.transcripts
    assert (await transcripts.create(call_id="CA1")).status == "pending"
    assert (await transcripts.get("CA1")).status == "completed"


def test_메시지_목록은_다음_페이지까지_읽고_단건도_읽는다(server: _Server) -> None:
    messages = KAT(**_options(server)).v3beta.messages
    found = list(messages.list(status=["failed"], type=["text", "alimtalk"], text_format=["sms"], created_after="2026-12-28T00:00:00Z", limit=1))
    assert [(m.message_id, m.failure_code, m.type) for m in found] == [("MG1", "brand_new", "alimtalk")] * 2
    first, second = (path for path, _ in server.requests)
    assert first == "/v3/messages?status=failed&type=text&type=alimtalk&textFormat=sms&createdAfter=2026-12-28T00%3A00%3A00Z&limit=1"
    assert second == first + "&cursor=next"

    message = messages.get("MG1")
    assert server.requests[2][0] == "/v3/messages/MG1"
    assert (message.from_, message.delivery_confirmed, message.alimtalk.channel_id, message.alimtalk.template_id, message.text, message.fallback_message_id) == ("+827000000000", None, "ch", None, None, "MG2")


async def test_비동기로_메시지를_읽는다(server: _Server) -> None:
    messages = AsyncKAT(**_options(server)).v3beta.messages
    assert [m.message_id async for m in messages.list(limit=1)] == ["MG1", "MG1"]
    assert (await messages.get("MG1")).alimtalk.body == "본문"


def test_메시지를_보낸다(server: _Server) -> None:
    from koreaaitel.v3beta.types import CreateMessagesRequestAlimtalk, CreateMessagesRequestFallback, CreateMessagesRequestText

    messages = KAT(**_options(server)).v3beta.messages
    text = CreateMessagesRequestText(body="본문", media_urls=["https://example.com/a.jpg"])
    sent = messages.create(from_="07000000000", to="01000000000", type="text", text=text, idempotency_key="key-1")
    assert (sent.status, sent.text.format, sent.text.media[0].path, sent.alimtalk) == ("queued", "mms", "/v1/x", None)
    alimtalk = CreateMessagesRequestAlimtalk(channel_id="ch", template_id="tp", variables={"고객명": "홍길동"})
    messages.create(from_="07000000000", to="01000000000", type="alimtalk", alimtalk=alimtalk, fallback=CreateMessagesRequestFallback())
    # 넣지 않은 필드는 보내지 않는다. 서버는 null 을 받지 않는다.
    number = {"from": "07000000000", "to": "01000000000"}
    assert server.bodies == [
        {**number, "type": "text", "text": {"body": "본문", "mediaUrls": ["https://example.com/a.jpg"]}},
        {**number, "type": "alimtalk", "alimtalk": {"channelId": "ch", "templateId": "tp", "variables": {"고객명": "홍길동"}}, "fallback": {"type": "text"}},
    ]
    assert server.requests[0][1]["Idempotency-Key"] == "key-1"
    assert "Idempotency-Key" not in server.requests[1][1]


async def test_메시지_보내기는_5xx_에도_다시_보내지_않는다(server: _Server) -> None:
    """키 없이 보낸 요청을 다시 보내면 두 번 나갈 수 있다."""
    from koreaaitel.v3beta.errors import ServiceUnavailableError
    from koreaaitel.v3beta.types import CreateMessagesRequestText

    server.fail_first = True
    message: dict[str, Any] = {"from_": "07000000000", "to": "01000000000", "type": "text", "text": CreateMessagesRequestText(body="본문")}
    with pytest.raises(ServiceUnavailableError):
        KAT(**_options(server)).v3beta.messages.create(**message)
    assert len(server.requests) == 1
    with pytest.raises(ServiceUnavailableError):
        await AsyncKAT(**_options(server, max_retries=5)).v3beta.messages.create(**message)
    assert len(server.requests) == 2


NUMBERS = {"from": "+827000000000", "to": "+821000000000"}
VOICEML = {"type": "voiceml", "voiceml": {"url": "https://example.com/voiceml"}}


def test_전화를_건다(server: _Server) -> None:
    from koreaaitel.v3beta.types import (
        CreateCallsRequestHandler,
        CreateCallsRequestHandlerAgent,
        CreateCallsRequestHandlerVoiceml,
        CreateCallsRequestStatusCallback,
    )

    calls = KAT(**_options(server)).v3beta.calls
    number = {"from_": NUMBERS["from"], "to": NUMBERS["to"]}
    agent = CreateCallsRequestHandlerAgent(agent_id="ag", instruction="확인", variables={"customerName": "홍길동", "party_size": 4, "vip": True})
    made = calls.create(
        **number, handler=CreateCallsRequestHandler(type="agent", agent=agent), ring_timeout_seconds=45, max_duration_seconds=600, send_digits="ww1#",
        record=False, metadata={"orderId": "A-1", "order_id": "B-2"}, status_callback=CreateCallsRequestStatusCallback(url="https://example.com/s", events=["completed"]),
        idempotency_key="key-1",
    )
    assert (made.call_id, made.status, made.failure_code, made.metadata) == ("CA1", "queued", None, {"orderId": "A-1", "order_id": "B-2"})
    calls.create(**number, handler=CreateCallsRequestHandler(type="voiceml", voiceml=CreateCallsRequestHandlerVoiceml(url=VOICEML["voiceml"]["url"])))
    # 이름은 그대로, 넣지 않은 필드는 보내지 않는다. 서버는 모르는 이름과 null 을 받지 않는다.
    assert server.bodies == [
        {
            **NUMBERS, "handler": {"type": "agent", "agent": {"agentId": "ag", "instruction": "확인", "variables": {"customerName": "홍길동", "party_size": 4, "vip": True}}},
            "ringTimeoutSeconds": 45, "maxDurationSeconds": 600, "sendDigits": "ww1#", "record": False, "metadata": {"orderId": "A-1", "order_id": "B-2"},
            "statusCallback": {"url": "https://example.com/s", "events": ["completed"]},
        },
        {**NUMBERS, "handler": VOICEML},
    ]
    assert server.requests[0][1]["Idempotency-Key"] == "key-1"
    assert "Idempotency-Key" not in server.requests[1][1]


async def test_전화_걸기는_멱등_키가_있을_때만_다시_보낸다(server: _Server) -> None:
    """키 없이 다시 보내면 전화가 두 번 갈 수 있다."""
    from koreaaitel.v3beta.errors import ServiceUnavailableError

    call: dict[str, Any] = {"from_": NUMBERS["from"], "to": NUMBERS["to"], "handler": VOICEML}
    server.fail_first = True
    with pytest.raises(ServiceUnavailableError):
        KAT(**_options(server)).v3beta.calls.create(**call)
    assert len(server.requests) == 1
    server.fail_first = True
    with pytest.raises(ServiceUnavailableError):
        await AsyncKAT(**_options(server)).v3beta.calls.create(**call)
    assert len(server.requests) == 2

    server.fail_first = True
    assert KAT(**_options(server)).v3beta.calls.create(**call, idempotency_key="key-1").call_id == "CA1"
    assert [headers.get("Idempotency-Key") for _, headers in server.requests] == [None, None, "key-1", "key-1"]


def test_전화_걸기는_응답이_끊기면_키가_없을_때_다시_보내지_않는다() -> None:
    sent: list[str | None] = []

    def drop(request: httpx.Request) -> httpx.Response:
        sent.append(request.headers.get("idempotency-key"))
        raise httpx.ReadError("dropped", request=request)

    client = KAT(api_key="sk", account_id="AC1", http_client=httpx.Client(transport=httpx.MockTransport(drop)))
    with pytest.raises(Exception):
        client.v3beta.calls.create(from_=NUMBERS["from"], to=NUMBERS["to"], handler=VOICEML)
    assert sent == [None]
    with pytest.raises(Exception):
        client.v3beta.calls.create(from_=NUMBERS["from"], to=NUMBERS["to"], handler=VOICEML, idempotency_key="key-1")
    assert set(sent[1:]) == {"key-1"} and len(sent) > 2


def test_시각은_datetime_이고_조회_조건은_문자열도_받는다(server: _Server) -> None:
    import datetime as dt

    calls = KAT(**_options(server)).v3beta.calls
    found = next(iter(calls.list(started_after="2026-12-28T00:00:00Z", limit=1)))
    assert found.started_at == dt.datetime(2026, 12, 28, 8, 28, 33, tzinfo=dt.timezone.utc)
    next(iter(calls.list(started_after=dt.datetime(2026, 12, 28, tzinfo=dt.timezone.utc), limit=1)))
    assert [path for path, _ in server.requests] == ["/v3/calls?startedAfter=2026-12-28T00%3A00%3A00Z&limit=1"] * 2


def test_ID_는_경로_한_칸으로만_보낸다(server: _Server) -> None:
    v3 = KAT(**_options(server)).v3beta
    for get, name in ((v3.messages.get, "messages"), (v3.transcripts.get, "transcripts"), (v3.recordings.get, "recordings")):
        get("../../v1/x?y=1")
        assert server.requests[-1][0] == f"/v3/{name}/..%2F..%2Fv1%2Fx%3Fy%3D1"
    sent = len(server.requests)
    for get in (v3.calls.get, v3.messages.get, v3.transcripts.get, v3.recordings.get, lambda i: list(v3.recordings.download(i))):
        for value in ("", ".", ".."):
            with pytest.raises(ValueError):
                get(value)
    assert len(server.requests) == sent


WAV = b"RIFF" + bytes(range(256)) * 1000


class _StorageHandler(BaseHTTPRequestHandler):
    server: _Server

    def log_message(self, *_: Any) -> None: ...

    def do_GET(self) -> None:
        self.server.requests.append((self.path, dict(self.headers)))
        self.send_response(200)
        self.send_header("Content-Type", "audio/wav")
        self.send_header("Content-Length", str(len(WAV)))
        self.end_headers()
        self.wfile.write(WAV)


@pytest.fixture
def storage(server: _Server) -> Iterator[_Server]:
    """녹음 파일을 주는 서버. API 서버와 주소가 달라 API 키를 받으면 안 된다."""
    files = _Server(("127.0.0.1", 0), _StorageHandler)
    files.requests = []
    server.storage = f"http://127.0.0.1:{files.server_port}/CA1.wav?signature=x"
    threading.Thread(target=files.serve_forever, daemon=True).start()
    yield files
    files.shutdown()
    files.server_close()


def test_녹음_상태를_읽고_파일을_받는다(server: _Server, storage: _Server) -> None:
    recordings = KAT(**_options(server)).v3beta.recordings
    assert recordings.get("CA1").status == "completed"
    assert b"".join(recordings.download("CA1")) == WAV
    assert [path for path, _ in server.requests] == ["/v3/recordings/CA1", "/v3/recordings/CA1/content"]
    ((path, headers),) = storage.requests
    assert path == "/CA1.wav?signature=x"
    assert "authorization" not in {name.lower() for name in headers}


async def test_비동기로_녹음을_받는다(server: _Server, storage: _Server) -> None:
    recordings = AsyncKAT(**_options(server)).v3beta.recordings
    assert (await recordings.get("CA1")).status == "completed"
    assert b"".join([chunk async for chunk in recordings.download("CA1")]) == WAV
    assert "authorization" not in {name.lower() for name in storage.requests[0][1]}


def test_저장_중인_녹음은_상태별_클래스와_code_를_주고_다시_보내지_않는다(server: _Server) -> None:
    from koreaaitel.v3beta.errors import ConflictError

    with pytest.raises(ConflictError) as raised:
        list(KAT(**_options(server)).v3beta.recordings.download("saving"))
    assert raised.value.body.code == "recording_not_ready"
    assert len(server.requests) == 1

import http.server
import threading

import httpx
import pytest
import respx

from koreaaitel import KAT, AsyncKAT, ConflictError

BASE = "https://api.koreaaitel.com"
FAX = {
    "faxId": "FX1", "callId": "CA1", "direction": "outbound", "documentId": "FD1", "from": "07012345678", "to": "0212345678",
    "status": "queued", "pages": 0, "partial": False, "remoteStationId": None, "failureReason": None,
    "startedAt": "2026-12-30T00:00:00.000Z", "completedAt": None,
}
DOCUMENT = {"documentId": "FD1", "fileName": "견적서.pdf", "pages": 3, "createdAt": "2026-12-30T00:00:00.000Z"}


@pytest.fixture
def client():
    with KAT(api_key="sk_test", account_id="AC1", base_url=BASE, max_retries=1) as c:
        yield c


@respx.mock
def test_upload_document_is_multipart(client):
    route = respx.post(f"{BASE}/v2/fax-documents").mock(return_value=httpx.Response(201, json=DOCUMENT))
    document = client.faxes.upload_document(file=b"%PDF-1.4", filename="견적서.pdf")
    assert (document.document_id, document.pages) == ("FD1", 3)
    request = route.calls[0].request
    assert request.headers["content-type"].startswith("multipart/form-data; boundary=")
    assert b'name="file"' in request.content and "견적서.pdf".encode() in request.content and b"%PDF-1.4" in request.content


@respx.mock
def test_send_retries_with_the_same_idempotency_key(client, monkeypatch):
    monkeypatch.setattr("koreaaitel._base_client.time.sleep", lambda _: None)
    route = respx.post(f"{BASE}/v2/faxes").mock(side_effect=[httpx.Response(503), httpx.Response(201, json=FAX)] * 2)
    fax = client.faxes.send(from_="07012345678", to="0212345678", document_id="FD1")
    assert (fax.fax_id, fax.from_, fax.status) == ("FX1", "07012345678", "queued")
    client.faxes.send(from_="07012345678", to="0212345678", document_id="FD1")
    import json
    keys = [json.loads(c.request.content)["idempotencyKey"] for c in route.calls]
    assert keys[0] == keys[1] != keys[2] == keys[3]


@respx.mock
def test_send_passes_the_given_key(client):
    import json
    route = respx.post(f"{BASE}/v2/faxes").mock(return_value=httpx.Response(201, json=FAX))
    client.faxes.send(from_="07012345678", to="0212345678", document_id="FD1", idempotency_key="order-1")
    assert json.loads(route.calls[0].request.content) == {
        "from": "07012345678", "to": "0212345678", "documentId": "FD1", "idempotencyKey": "order-1",
    }


@respx.mock
def test_list_iter_and_get(client):
    route = respx.get(f"{BASE}/v2/faxes").mock(side_effect=[
        httpx.Response(200, json={"data": [FAX], "nextCursor": "c2"}), httpx.Response(200, json={"data": [FAX], "nextCursor": None}),
    ])
    assert len(list(client.faxes.iter(direction="outbound", limit=1))) == 2
    assert dict(route.calls[0].request.url.params) == {"direction": "outbound", "limit": "1"}
    assert dict(route.calls[1].request.url.params) == {"direction": "outbound", "limit": "1", "cursor": "c2"}
    # 서버가 상태를 늘려도 조회가 깨지지 않는다.
    respx.get(f"{BASE}/v2/faxes/FX1").mock(return_value=httpx.Response(200, json={**FAX, "status": "new-status"}))
    assert client.faxes.get("FX1").status == "new-status"


@respx.mock
def test_download_not_ready(client, monkeypatch):
    monkeypatch.setattr("koreaaitel._base_client.time.sleep", lambda _: None)
    respx.get(f"{BASE}/v2/faxes/FX1/content").mock(return_value=httpx.Response(409, json={"error": "x", "code": "fax_not_ready"}))
    with pytest.raises(ConflictError):
        client.faxes.download("FX1")


@pytest.fixture
def servers():
    """API 서버가 다른 곳(저장소)으로 넘긴다. 저장소가 받은 헤더를 남긴다."""
    seen: list[dict[str, str]] = []

    class Storage(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            seen.append({k.lower(): v for k, v in self.headers.items()})
            self.send_response(200)
            self.send_header("Content-Type", "application/pdf")
            self.end_headers()
            self.wfile.write(b"%PDF-1.4")

        def log_message(self, *_):
            pass

    storage = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Storage)

    class Api(Storage):
        def do_GET(self):
            assert self.headers["Authorization"] == "Bearer sk_test"
            self.send_response(302)
            self.send_header("Location", f"http://127.0.0.1:{storage.server_port}/doc.pdf")
            self.end_headers()

    api = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Api)
    for s in (storage, api):
        threading.Thread(target=s.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{api.server_port}", seen
    for s in (storage, api):
        s.shutdown()
        s.server_close()


def test_download_follows_redirect_without_the_api_key(servers):
    base, seen = servers
    with KAT(api_key="sk_test", account_id="AC1", base_url=base) as c:
        content = c.faxes.download("FX1")
    assert (content.data, content.content_type) == (b"%PDF-1.4", "application/pdf")
    assert "authorization" not in seen[0]


async def test_async(servers):
    base, seen = servers
    async with AsyncKAT(api_key="sk_test", account_id="AC1", base_url=base) as c:
        assert (await c.faxes.download("FX1")).data == b"%PDF-1.4"
    assert "authorization" not in seen[0]
    with respx.mock:
        respx.post(f"{BASE}/v2/fax-documents").mock(return_value=httpx.Response(201, json=DOCUMENT))
        respx.post(f"{BASE}/v2/faxes").mock(return_value=httpx.Response(201, json=FAX))
        respx.get(f"{BASE}/v2/faxes").mock(return_value=httpx.Response(200, json={"data": [FAX], "nextCursor": None}))
        async with AsyncKAT(api_key="sk_test", account_id="AC1", base_url=BASE) as c:
            document = await c.faxes.upload_document(file=b"%PDF-1.4", filename="a.pdf")
            assert (await c.faxes.send(from_="070", to="02", document_id=document.document_id)).fax_id == "FX1"
            assert [f.fax_id async for f in c.faxes.iter()] == ["FX1"]


@respx.mock
def test_number_fax_enabled(client):
    import json
    route = respx.put(f"{BASE}/v1/accounts/AC1/numbers/07012345678").mock(
        return_value=httpx.Response(200, json={"number": "07012345678", "faxEnabled": False}))
    assert client.numbers.update("07012345678", fax_enabled=False).fax_enabled is False
    assert json.loads(route.calls[0].request.content) == {"faxEnabled": False}

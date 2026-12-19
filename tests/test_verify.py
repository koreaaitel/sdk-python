import json

import httpx
import pytest

from koreaaitel import KAT, AsyncKAT
from koreaaitel._exceptions import KATError
from koreaaitel.types.verify import DuplicateSession, IssuedSession

sid = "VS_" + "a" * 32
db = "DB_" + "b" * 32
cid = "VC_" + "c" * 32
owner = {"app_id": "demo", "external_user_id": "user-1"}
params = dict(**owner, key_fingerprint="a" * 64, idempotency_key="req-1", phone_number="01000000000", platform="ios")
base = {
    "appId": "demo",
    "externalUserId": "user-1",
    "verificationSessionId": sid,
    "platform": "ios",
    "expiresAt": "later",
}
session = dict(
    **base,
    policyId="mobile_basic",
    policyVersion=1,
    channel="sms_inbound",
    phoneNumber="010****0000",
    status="pending",
    phoneNumberVerified=False,
    deviceBound=False,
    deviceBindingId=None,
    verifiedAt=None,
)
ticket = dict(**session, sessionToken="vst_" + "x" * 43)
binding = dict(**base, deviceBindingId=db, verifiedAt="now", revokedAt=None, lastAuthenticatedAt=None, status="active")
challenge = "kat-binding-v1." + "x" * 43
proof = {"challenge_id": cid, "challenge": challenge, "signature": "MEYCIQ=="}


def transport(requests):
    def respond(req):
        requests.append(req)
        path = req.url.path
        if path == "/v2/verification-sessions":
            assert "X-Verify-App-Id" not in req.headers
            assert json.loads(req.content) == {
                "appId": "demo",
                "externalUserId": "user-1",
                "keyFingerprint": "a" * 64,
                "phoneNumber": "01000000000",
                "idempotencyKey": "req-1",
                "platform": "ios",
            }
            return (
                httpx.Response(201, json=ticket)
                if len(requests) == 1
                else httpx.Response(200, json={"verificationSessionId": sid})
            )
        assert req.headers["X-Verify-App-Id"] == "demo"
        assert req.headers["X-Verify-User-Id"] == "user-1"
        if path == "/v2/verification-sessions/" + sid:
            return httpx.Response(200, json={**session, "status": "canceled" if req.method == "DELETE" else "pending"})
        if path == "/v2/device-bindings":
            assert req.url.params["after"] == db
            return httpx.Response(200, json={"data": [binding], "nextCursor": None})
        if path == "/v2/device-bindings/" + db:
            return httpx.Response(200, json={**binding, "status": "revoked" if req.method == "DELETE" else "active"})
        root = "/v2/device-bindings/" + db + "/challenges"
        if path == root:
            assert json.loads(req.content) == {"idempotencyKey": "action-1"}
            return httpx.Response(
                201, json={"deviceBindingId": db, "challengeId": cid, "challenge": challenge, "expiresAt": "later"}
            )
        assert path == root + "/" + cid + "/verify"
        assert json.loads(req.content) == {"challenge": challenge, "signature": proof["signature"]}
        return httpx.Response(200, json=dict(**binding, challengeId=cid, bindingVerified=True))

    return httpx.MockTransport(respond)


def test_scoped_routes():
    requests = []
    with httpx.Client(base_url="https://example.invalid", transport=transport(requests)) as http:
        sdk = KAT(api_key="test", account_id="AC", http_client=http).verify
        issued = sdk.create_session(**params)
        assert isinstance(issued, IssuedSession)
        assert issued.session_token not in repr(issued)
        assert isinstance(sdk.create_session(**params), DuplicateSession)
        assert sdk.get_session(sid, **owner).status == "pending"
        assert sdk.cancel_session(sid, **owner).status == "canceled"
        assert sdk.list_bindings(after=db, **owner).data[0].device_binding_id == db
        assert sdk.get_binding(db, **owner).status == "active"
        assert sdk.create_binding_challenge(db, idempotency_key="action-1", **owner).challenge_id == cid
        assert sdk.verify_binding(db, **owner, **proof).binding_verified
        assert sdk.revoke_binding(db, **owner).status == "revoked"
        assert [r.method for r in requests] == ["POST", "POST", "GET", "DELETE", "GET", "GET", "POST", "POST", "DELETE"]


@pytest.mark.asyncio
async def test_async_routes():
    async with httpx.AsyncClient(base_url="https://example.invalid", transport=transport([])) as http:
        sdk = AsyncKAT(api_key="test", account_id="AC", http_client=http).verify
        assert isinstance(await sdk.create_session(**params), IssuedSession)
        assert isinstance(await sdk.create_session(**params), DuplicateSession)
        assert (await sdk.get_session(sid, **owner)).status == "pending"
        assert (await sdk.cancel_session(sid, **owner)).status == "canceled"
        assert (await sdk.list_bindings(after=db, **owner)).next_cursor is None
        assert (await sdk.get_binding(db, **owner)).status == "active"
        assert (await sdk.create_binding_challenge(db, idempotency_key="action-1", **owner)).challenge == challenge
        assert (await sdk.verify_binding(db, **owner, **proof)).binding_verified
        assert (await sdk.revoke_binding(db, **owner)).status == "revoked"


def test_fail_closed():
    replies = iter(
        [
            {**binding, "externalUserId": "other"},
            {**session, "status": "verified"},
            dict(**binding, challengeId=cid, bindingVerified=False),
        ]
    )
    with httpx.Client(
        base_url="https://example.invalid",
        transport=httpx.MockTransport(lambda r: httpx.Response(200, json=next(replies))),
    ) as http:
        sdk = KAT(api_key="test", account_id="AC", http_client=http).verify
        with pytest.raises(ValueError):
            sdk.get_session("../other", **owner)
        with pytest.raises(ValueError):
            sdk.create_session(**{**params, "key_fingerprint": "bad"})
        with pytest.raises(KATError):
            sdk.get_binding(db, **owner)
        with pytest.raises(KATError):
            sdk.get_session(sid, **owner)
        with pytest.raises(KATError):
            sdk.verify_binding(db, **owner, **proof)


def test_no_post_retry():
    requests = []

    def respond(req):
        requests.append(req)
        return httpx.Response(503, json={"code": "verify_unavailable"})

    with httpx.Client(base_url="https://example.invalid", transport=httpx.MockTransport(respond)) as http:
        sdk = KAT(api_key="test", account_id="AC", http_client=http).verify
        with pytest.raises(KATError):
            sdk.create_session(**params)
        with pytest.raises(KATError):
            sdk.verify_binding(db, **owner, **proof)
        assert len(requests) == 2


rid = "CR_" + "d" * 32
reg = dict(**owner, device_binding_id=db, shared_number="07000000000")


def registration_transport():
    path = "/v2/caller-registrations"
    expected = iter(
        [
            ("POST", path, "active"),
            ("GET", path + "/" + rid, "stopped"),
            ("POST", path + "/" + rid + "/suspend", "suspended"),
            ("DELETE", path + "/" + rid, "revoked"),
        ]
    )

    def respond(req):
        method, url, status = next(expected)
        assert (req.method, req.url.path) == (method, url)
        assert req.headers["X-Verify-App-Id"] == "demo"
        assert req.headers["X-Verify-User-Id"] == "user-1"
        if url == path:
            assert json.loads(req.content) == {"deviceBindingId": db, "sharedNumber": "07000000000"}
        return httpx.Response(200, json={"registrationId": rid, "status": status})

    return httpx.MockTransport(respond)


def test_registration():
    with httpx.Client(base_url="https://example.invalid", transport=registration_transport()) as http:
        sdk = KAT(api_key="test", account_id="AC", http_client=http).verify
        assert sdk.create_caller_registration(**reg).registration_id == rid
        assert sdk.get_caller_registration(rid, **owner).status == "stopped"
        assert sdk.suspend_caller_registration(rid, **owner).status == "suspended"
        assert sdk.revoke_caller_registration(rid, **owner).status == "revoked"


@pytest.mark.asyncio
async def test_registration_async():
    async with httpx.AsyncClient(base_url="https://example.invalid", transport=registration_transport()) as http:
        sdk = AsyncKAT(api_key="test", account_id="AC", http_client=http).verify
        assert (await sdk.create_caller_registration(**reg)).registration_id == rid
        assert (await sdk.get_caller_registration(rid, **owner)).status == "stopped"
        assert (await sdk.suspend_caller_registration(rid, **owner)).status == "suspended"
        assert (await sdk.revoke_caller_registration(rid, **owner)).status == "revoked"


def test_registration_rejections():
    calls = []

    def respond(req):
        calls.append(req)
        if len(calls) <= 2:
            return httpx.Response(200, json={"registrationId": rid, "status": "active"})
        return httpx.Response(503, json={})

    with httpx.Client(base_url="https://example.invalid", transport=httpx.MockTransport(respond)) as http:
        sdk = KAT(api_key="test", account_id="AC", http_client=http).verify
        with pytest.raises(ValueError):
            sdk.create_caller_registration(**dict(reg, shared_number="01000000000"))
        with pytest.raises(ValueError):
            sdk.get_caller_registration("../", **owner)
        assert not calls
        with pytest.raises(KATError):
            sdk.get_caller_registration("CR_" + "a" * 32, **owner)
        with pytest.raises(KATError):
            sdk.revoke_caller_registration(rid, **owner)
        for action in [
            lambda: sdk.create_caller_registration(**reg),
            lambda: sdk.suspend_caller_registration(rid, **owner),
            lambda: sdk.revoke_caller_registration(rid, **owner),
        ]:
            with pytest.raises(KATError):
                action()
        assert len(calls) == 5

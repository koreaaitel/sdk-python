import json

import httpx
import pytest

from koreaaitel import KAT, AsyncKAT


def respond(request):
    body = json.loads(request.content) if request.content else {}
    assert request.url.path.startswith("/v1/accounts/AC_test/")
    if request.url.path.endswith("actions/conference"):
        assert request.headers["Idempotency-Key"] == "promote"
        assert body["callerEndConferenceOnExit"] and body["agentEndConferenceOnExit"]
        assert body["statusCallback"] == "https://example.com/events"
        return httpx.Response(202, json={"conferenceId": "CF1", "operationId": "OP1"})
    if request.url.path.endswith("/participants"):
        assert body == {"from": "07012345678", "to": "01000000000"}
        assert request.headers["Idempotency-Key"] == "invite"
        return httpx.Response(
            202, json={"conferenceId": "CF1", "operationId": "OP2", "participantId": "CP1", "callId": "CA2"}
        )
    assert request.url.path.endswith("/queues/QU1/members/Front")
    assert request.headers["Idempotency-Key"] == "move"
    assert body == {"url": "https://example.com/next"}
    return httpx.Response(202, json={"entryId": "QE1", "callId": "CA1", "status": "accepted"})


def test_conference_and_queue():
    with httpx.Client(base_url="https://example.com", transport=httpx.MockTransport(respond)) as http:
        client = KAT(api_key="fixture", account_id="AC_test", http_client=http)
        op = client.conferences.promote(
            "CA1", recording_consent=True, status_callback="https://example.com/events", idempotency_key="promote"
        )
        invite = client.conferences.invite(
            op.conference_id, to="01000000000", from_="07012345678", idempotency_key="invite"
        )
        assert invite.operation_id == "OP2"
        assert (
            client.queues.move("QU1", "Front", url="https://example.com/next", idempotency_key="move").entry_id == "QE1"
        )
        with pytest.raises(ValueError):
            client.queues.get("../other")


@pytest.mark.asyncio
async def test_async_account():
    async with httpx.AsyncClient(base_url="https://example.com", transport=httpx.MockTransport(respond)) as http:
        client = AsyncKAT(api_key="fixture", account_id="AC_other", http_client=http).accounts("AC_test")
        op = await client.conferences.promote(
            "CA1", recording_consent=True, status_callback="https://example.com/events", idempotency_key="promote"
        )
        assert op.conference_id == "CF1"
        moved = await client.queues.move("QU1", "Front", url="https://example.com/next", idempotency_key="move")
        assert moved.entry_id == "QE1"

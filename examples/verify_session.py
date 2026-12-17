"""Server only. Obtain app_id and external_user_id from the authenticated session."""

import json
import re

from koreaaitel import KAT


def create_session(client: KAT, app_id, external_user_id, body):
    result = client.verify.create_session(
        app_id=app_id,
        external_user_id=external_user_id,
        platform=body["platform"],
        phone_number=body["phoneNumber"],
        key_fingerprint=body["keyFingerprint"],
        idempotency_key=body["idempotencyKey"],
    )
    return result.model_dump(by_alias=True, include={"verification_session_id", "session_token"})


def event_key(client: KAT, config, params, signature):
    """Reject duplicate form keys before parsing. Store the key and reconciliation job atomically."""
    url, key = config["url"], config["signingKey"]
    account, app = config["accountId"], config["appId"]
    if not all((url, key, signature, account, app)):
        raise ValueError("Missing configuration")
    client.webhooks.verify(url=url, signing_key=key, params=params, signature=signature)
    if params.get("AccountId") != account or params.get("AppId") != app:
        raise ValueError("Wrong scope")
    event = params["Event"]
    if re.fullmatch(r"verification_session\.(verified|failed|expired|canceled)", event) and re.fullmatch(
        r"VS_[a-f0-9]{32}", params.get("VerificationSessionId", "")
    ):
        pieces = [account, app, params["VerificationSessionId"], event]
    elif (
        re.fullmatch(r"device_binding\.(created|revoked|expired|suspended|verified)", event)
        and re.fullmatch(r"DB_[a-f0-9]{32}", params.get("DeviceBindingId", ""))
        and re.fullmatch(r"BE_[a-f0-9]{32}", params.get("BindingEventId", ""))
    ):
        pieces = [account, app, params["BindingEventId"]]
    else:
        raise ValueError("Unexpected event")
    return json.dumps(pieces, separators=(",", ":"))


def server_client():
    return KAT(max_retries=0, timeout=15)

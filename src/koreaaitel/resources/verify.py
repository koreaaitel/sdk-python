from __future__ import annotations

import re
from typing import Literal

from .._exceptions import KATError
from .._resource import AsyncAPIResource, SyncAPIResource
from ..types.verify import (
    BindingChallenge,
    BindingPage,
    CallerRegistration,
    DeviceBinding,
    DuplicateSession,
    IssuedSession,
    SessionResponse,
    VerificationSession,
    VerifiedBinding,
    VerifyOwner,
)

_IDENTIFIER = r"[A-Za-z0-9_.:@-]{1,128}"
_REGISTRATIONS = "/v2/caller-registrations"
_CR = r"CR_[a-f0-9]{32}"
_DB = r"DB_[a-f0-9]{32}"
_VS = r"VS_[a-f0-9]{32}"


def _valid(value: str, pattern: str = _IDENTIFIER) -> str:
    if not re.fullmatch(pattern, value):
        raise ValueError("Invalid Verify parameter")
    return value


def _headers(app: str, user: str) -> dict[str, str]:
    return {"X-Verify-App-Id": _valid(app), "X-Verify-User-Id": _valid(user)}


def _check(condition: bool) -> None:
    if not condition:
        raise KATError("Unexpected Verify response")


def _owner(value: VerifyOwner, app: str, user: str) -> None:
    _check(value.app_id == app and value.external_user_id == user)


def _session(value: VerificationSession, app: str, user: str, session_id: str) -> VerificationSession:
    _owner(value, app, user)
    _check(
        value.verification_session_id == session_id
        and (value.status == "verified")
        == value.phone_number_verified
        == value.device_bound
        == (value.device_binding_id is not None)
    )
    return value


def _binding(value: DeviceBinding, app: str, user: str, binding_id: str) -> DeviceBinding:
    _owner(value, app, user)
    _check(value.device_binding_id == binding_id)
    return value


class Verify(SyncAPIResource):
    def create_caller_registration(
        self, *, app_id: str, external_user_id: str, device_binding_id: str, shared_number: str
    ) -> CallerRegistration:
        """Preview. Associate a verified device with a shared number without calling."""
        value = self._client._post(
            _REGISTRATIONS,
            body={
                "deviceBindingId": _valid(device_binding_id, _DB),
                "sharedNumber": _valid(shared_number, r"070[0-9]{8}"),
            },
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        _check(value.status == "active")
        return value

    def get_caller_registration(
        self, registration_id: str, *, app_id: str, external_user_id: str
    ) -> CallerRegistration:
        value = self._client._request(
            "GET",
            _REGISTRATIONS + "/" + _valid(registration_id, _CR),
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        if value is None:
            raise KATError("Missing caller registration")
        _check(value.registration_id == registration_id)
        return value

    def suspend_caller_registration(
        self, registration_id: str, *, app_id: str, external_user_id: str
    ) -> CallerRegistration:
        value = self._client._request(
            "POST",
            _REGISTRATIONS + "/" + _valid(registration_id, _CR) + "/suspend",
            body={},
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        if value is None:
            raise KATError("Missing caller registration")
        _check(value.registration_id == registration_id and value.status in ("suspended", "revoked"))
        return value

    def revoke_caller_registration(
        self, registration_id: str, *, app_id: str, external_user_id: str
    ) -> CallerRegistration:
        value = self._client._request(
            "DELETE",
            _REGISTRATIONS + "/" + _valid(registration_id, _CR),
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        if value is None:
            raise KATError("Missing caller registration")
        _check(value.registration_id == registration_id and value.status == "revoked")
        return value

    def create_session(
        self,
        *,
        app_id: str,
        external_user_id: str,
        phone_number: str,
        platform: Literal["ios", "android"],
        key_fingerprint: str,
        idempotency_key: str,
    ) -> IssuedSession | DuplicateSession:
        """Only the first response contains a session token."""
        response = self._client._post(
            "/v2/verification-sessions",
            cast_to=SessionResponse,
            max_retries=0,
            body={
                "appId": _valid(app_id),
                "externalUserId": _valid(external_user_id),
                "phoneNumber": _valid(phone_number, r"010[0-9]{8}"),
                "platform": _valid(platform, "ios|android"),
                "keyFingerprint": _valid(key_fingerprint, r"[a-f0-9]{64}"),
                "idempotencyKey": _valid(idempotency_key),
            },
        )
        value = response.root
        if isinstance(value, IssuedSession):
            _session(value, app_id, external_user_id, value.verification_session_id)
            _check(value.platform == platform and value.status == "pending")
        return value

    def get_session(self, session_id: str, *, app_id: str, external_user_id: str) -> VerificationSession:
        value = self._client._get(
            "/v2/verification-sessions/" + _valid(session_id, _VS),
            cast_to=VerificationSession,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _session(value, app_id, external_user_id, session_id)

    def cancel_session(self, session_id: str, *, app_id: str, external_user_id: str) -> VerificationSession:
        value = self._client._delete_with_response(
            "/v2/verification-sessions/" + _valid(session_id, _VS),
            cast_to=VerificationSession,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _session(value, app_id, external_user_id, session_id)

    def list_bindings(self, *, app_id: str, external_user_id: str, after: str | None = None) -> BindingPage:
        page = self._client._get(
            "/v2/device-bindings",
            cast_to=BindingPage,
            query={"after": _valid(after, _DB)} if after is not None else None,
            extra_headers=_headers(app_id, external_user_id),
        )
        for item in page.data:
            _owner(item, app_id, external_user_id)
        return page

    def get_binding(self, binding_id: str, *, app_id: str, external_user_id: str) -> DeviceBinding:
        value = self._client._get(
            "/v2/device-bindings/" + _valid(binding_id, _DB),
            cast_to=DeviceBinding,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _binding(value, app_id, external_user_id, binding_id)

    def revoke_binding(self, binding_id: str, *, app_id: str, external_user_id: str) -> DeviceBinding:
        value = self._client._delete_with_response(
            "/v2/device-bindings/" + _valid(binding_id, _DB),
            cast_to=DeviceBinding,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _binding(value, app_id, external_user_id, binding_id)

    def create_binding_challenge(
        self, binding_id: str, *, app_id: str, external_user_id: str, idempotency_key: str | None = None
    ) -> BindingChallenge:
        path = "/v2/device-bindings/" + _valid(binding_id, _DB) + "/challenges"
        value = self._client._post(
            path,
            body={} if idempotency_key is None else {"idempotencyKey": _valid(idempotency_key)},
            cast_to=BindingChallenge,
            max_retries=0,
            extra_headers=_headers(app_id, external_user_id),
        )
        _check(value.device_binding_id == binding_id)
        return value

    def verify_binding(
        self, binding_id: str, *, app_id: str, external_user_id: str, challenge_id: str, challenge: str, signature: str
    ) -> VerifiedBinding:
        path = "/v2/device-bindings/" + _valid(binding_id, _DB) + "/challenges/"
        value = self._client._post(
            path + _valid(challenge_id, r"VC_[a-f0-9]{32}") + "/verify",
            cast_to=VerifiedBinding,
            max_retries=0,
            extra_headers=_headers(app_id, external_user_id),
            body={
                "challenge": _valid(challenge, r"kat-binding-v1\.[A-Za-z0-9_-]{43}"),
                "signature": _valid(signature, r"[A-Za-z0-9+/]{1,100}={0,2}"),
            },
        )
        _binding(value, app_id, external_user_id, binding_id)
        _check(value.challenge_id == challenge_id and value.binding_verified and value.status == "active")
        return value


class AsyncVerify(AsyncAPIResource):
    async def create_caller_registration(
        self, *, app_id: str, external_user_id: str, device_binding_id: str, shared_number: str
    ) -> CallerRegistration:
        """Preview. Associate a verified device with a shared number without calling."""
        value = await self._client._post(
            _REGISTRATIONS,
            body={
                "deviceBindingId": _valid(device_binding_id, _DB),
                "sharedNumber": _valid(shared_number, r"070[0-9]{8}"),
            },
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        _check(value.status == "active")
        return value

    async def get_caller_registration(
        self, registration_id: str, *, app_id: str, external_user_id: str
    ) -> CallerRegistration:
        value = await self._client._request(
            "GET",
            _REGISTRATIONS + "/" + _valid(registration_id, _CR),
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        if value is None:
            raise KATError("Missing caller registration")
        _check(value.registration_id == registration_id)
        return value

    async def suspend_caller_registration(
        self, registration_id: str, *, app_id: str, external_user_id: str
    ) -> CallerRegistration:
        value = await self._client._request(
            "POST",
            _REGISTRATIONS + "/" + _valid(registration_id, _CR) + "/suspend",
            body={},
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        if value is None:
            raise KATError("Missing caller registration")
        _check(value.registration_id == registration_id and value.status in ("suspended", "revoked"))
        return value

    async def revoke_caller_registration(
        self, registration_id: str, *, app_id: str, external_user_id: str
    ) -> CallerRegistration:
        value = await self._client._request(
            "DELETE",
            _REGISTRATIONS + "/" + _valid(registration_id, _CR),
            extra_headers=_headers(app_id, external_user_id),
            cast_to=CallerRegistration,
            max_retries=0,
        )
        if value is None:
            raise KATError("Missing caller registration")
        _check(value.registration_id == registration_id and value.status == "revoked")
        return value

    async def create_session(
        self,
        *,
        app_id: str,
        external_user_id: str,
        phone_number: str,
        platform: Literal["ios", "android"],
        key_fingerprint: str,
        idempotency_key: str,
    ) -> IssuedSession | DuplicateSession:
        """Only the first response contains a session token."""
        response = await self._client._post(
            "/v2/verification-sessions",
            cast_to=SessionResponse,
            max_retries=0,
            body={
                "appId": _valid(app_id),
                "externalUserId": _valid(external_user_id),
                "phoneNumber": _valid(phone_number, r"010[0-9]{8}"),
                "platform": _valid(platform, "ios|android"),
                "keyFingerprint": _valid(key_fingerprint, r"[a-f0-9]{64}"),
                "idempotencyKey": _valid(idempotency_key),
            },
        )
        value = response.root
        if isinstance(value, IssuedSession):
            _session(value, app_id, external_user_id, value.verification_session_id)
            _check(value.platform == platform and value.status == "pending")
        return value

    async def get_session(self, session_id: str, *, app_id: str, external_user_id: str) -> VerificationSession:
        value = await self._client._get(
            "/v2/verification-sessions/" + _valid(session_id, _VS),
            cast_to=VerificationSession,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _session(value, app_id, external_user_id, session_id)

    async def cancel_session(self, session_id: str, *, app_id: str, external_user_id: str) -> VerificationSession:
        value = await self._client._delete_with_response(
            "/v2/verification-sessions/" + _valid(session_id, _VS),
            cast_to=VerificationSession,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _session(value, app_id, external_user_id, session_id)

    async def list_bindings(self, *, app_id: str, external_user_id: str, after: str | None = None) -> BindingPage:
        page = await self._client._get(
            "/v2/device-bindings",
            cast_to=BindingPage,
            query={"after": _valid(after, _DB)} if after is not None else None,
            extra_headers=_headers(app_id, external_user_id),
        )
        for item in page.data:
            _owner(item, app_id, external_user_id)
        return page

    async def get_binding(self, binding_id: str, *, app_id: str, external_user_id: str) -> DeviceBinding:
        value = await self._client._get(
            "/v2/device-bindings/" + _valid(binding_id, _DB),
            cast_to=DeviceBinding,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _binding(value, app_id, external_user_id, binding_id)

    async def revoke_binding(self, binding_id: str, *, app_id: str, external_user_id: str) -> DeviceBinding:
        value = await self._client._delete_with_response(
            "/v2/device-bindings/" + _valid(binding_id, _DB),
            cast_to=DeviceBinding,
            extra_headers=_headers(app_id, external_user_id),
        )
        return _binding(value, app_id, external_user_id, binding_id)

    async def create_binding_challenge(
        self, binding_id: str, *, app_id: str, external_user_id: str, idempotency_key: str | None = None
    ) -> BindingChallenge:
        path = "/v2/device-bindings/" + _valid(binding_id, _DB) + "/challenges"
        value = await self._client._post(
            path,
            body={} if idempotency_key is None else {"idempotencyKey": _valid(idempotency_key)},
            cast_to=BindingChallenge,
            max_retries=0,
            extra_headers=_headers(app_id, external_user_id),
        )
        _check(value.device_binding_id == binding_id)
        return value

    async def verify_binding(
        self, binding_id: str, *, app_id: str, external_user_id: str, challenge_id: str, challenge: str, signature: str
    ) -> VerifiedBinding:
        path = "/v2/device-bindings/" + _valid(binding_id, _DB) + "/challenges/"
        value = await self._client._post(
            path + _valid(challenge_id, r"VC_[a-f0-9]{32}") + "/verify",
            cast_to=VerifiedBinding,
            max_retries=0,
            extra_headers=_headers(app_id, external_user_id),
            body={
                "challenge": _valid(challenge, r"kat-binding-v1\.[A-Za-z0-9_-]{43}"),
                "signature": _valid(signature, r"[A-Za-z0-9+/]{1,100}={0,2}"),
            },
        )
        _binding(value, app_id, external_user_id, binding_id)
        _check(value.challenge_id == challenge_id and value.binding_verified and value.status == "active")
        return value

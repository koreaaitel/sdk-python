from __future__ import annotations

from typing import Literal, Union

from pydantic import ConfigDict, Field, RootModel, StrictBool

from .._models import BaseModel


class VerifyOwner(BaseModel):
    app_id: str
    external_user_id: str
    platform: Literal["ios", "android"]
    verification_session_id: str = Field(pattern=r"^VS_[a-f0-9]{32}$")


class VerificationSession(VerifyOwner):
    policy_id: Literal["mobile_basic"]
    policy_version: Literal[1]
    channel: Literal["sms_inbound"]
    phone_number: str
    status: Literal["pending", "verified", "failed", "expired", "canceled"]
    phone_number_verified: StrictBool
    device_bound: StrictBool
    device_binding_id: str | None = Field(pattern=r"^DB_[a-f0-9]{32}$")
    expires_at: str
    verified_at: str | None


class IssuedSession(VerificationSession):
    session_token: str = Field(pattern=r"^vst_[A-Za-z0-9_-]{43}$", repr=False)


class DuplicateSession(BaseModel):
    model_config = ConfigDict(extra="forbid")
    verification_session_id: str = Field(pattern=r"^VS_[a-f0-9]{32}$")


class SessionResponse(RootModel[Union[IssuedSession, DuplicateSession]]):
    pass


class DeviceBinding(VerifyOwner):
    device_binding_id: str = Field(pattern=r"^DB_[a-f0-9]{32}$")
    status: Literal["active", "suspended", "expired", "revoked"]
    verified_at: str
    expires_at: str
    revoked_at: str | None
    last_authenticated_at: str | None


class BindingPage(BaseModel):
    data: list[DeviceBinding]
    next_cursor: str | None = Field(pattern=r"^DB_[a-f0-9]{32}$")


class BindingChallenge(BaseModel):
    device_binding_id: str
    challenge_id: str = Field(pattern=r"^VC_[a-f0-9]{32}$")
    challenge: str = Field(pattern=r"^kat-binding-v1\.[A-Za-z0-9_-]{43}$", repr=False)
    expires_at: str


class VerifiedBinding(DeviceBinding):
    binding_verified: StrictBool
    challenge_id: str

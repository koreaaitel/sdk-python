from __future__ import annotations

from typing import Literal, Optional, Union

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
    device_binding_id: Optional[str] = Field(pattern=r"^DB_[a-f0-9]{32}$")
    expires_at: str
    verified_at: Optional[str]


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
    revoked_at: Optional[str]
    last_authenticated_at: Optional[str]


class BindingPage(BaseModel):
    data: list[DeviceBinding]
    next_cursor: Optional[str] = Field(pattern=r"^DB_[a-f0-9]{32}$")


class BindingChallenge(BaseModel):
    device_binding_id: str
    challenge_id: str = Field(pattern=r"^VC_[a-f0-9]{32}$")
    challenge: str = Field(pattern=r"^kat-binding-v1\.[A-Za-z0-9_-]{43}$", repr=False)
    expires_at: str


class VerifiedBinding(DeviceBinding):
    binding_verified: StrictBool
    challenge_id: str


class CallerRegistration(BaseModel):
    model_config = ConfigDict(extra="forbid")
    registration_id: str = Field(pattern=r"^CR_[a-f0-9]{32}$")
    status: Literal["active", "stopped", "suspended", "revoked", "expired"]

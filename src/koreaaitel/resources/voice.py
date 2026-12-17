from __future__ import annotations

import builtins
import re
from typing import Literal, Optional

from .._models import BaseModel
from .._resource import AsyncAPIResource, SyncAPIResource


def _segment(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_.:-]{1,128}", value) or value in (".", ".."):
        raise ValueError("invalid voice resource key")
    return value


class VoiceQueue(BaseModel):
    queue_id: str
    friendly_name: str
    number: str
    max_size: int
    max_wait_seconds: int
    current_size: int
    average_wait_time: int
    agent_ids: builtins.list[str]


class QueueList(BaseModel):
    queues: list[VoiceQueue]
    next: Optional[str]


class QueueMember(BaseModel):
    entry_id: str
    call_id: str
    state: str
    position: int
    wait_time: int


class QueueMembers(BaseModel):
    members: list[QueueMember]


class QueueMove(BaseModel):
    entry_id: str
    call_id: str
    status: str


class QueueDeletion(BaseModel):
    queue_id: str
    deleted: bool


class QueueAgent(BaseModel):
    state: str
    version: int
    expires_at: str


class Conference(BaseModel):
    conference_id: str
    call_id: str
    status: str
    participant_count: int
    friendly_name: Optional[str] = None


class ConferenceList(BaseModel):
    conferences: list[Conference]
    next: Optional[str]


class Participant(BaseModel):
    participant_id: str
    call_id: str
    label: str
    muted: bool
    hold: bool
    end_conference_on_exit: bool


class Participants(BaseModel):
    participants: list[Participant]


class Promotion(BaseModel):
    conference_id: str
    operation_id: str


class Invitation(BaseModel):
    conference_id: str
    operation_id: str
    participant_id: str
    call_id: str


class Operation(BaseModel):
    conference_id: str
    operation_id: str
    status: str
    type: str
    call_id: Optional[str] = None
    participant_id: Optional[str] = None


class VoiceStatus(BaseModel):
    status: str


class Queues(SyncAPIResource):
    def list(self, *, before: str | None = None) -> QueueList:
        result = self._client._request(
            "GET",
            f"{self._base_path}/queues",
            cast_to=QueueList,
            query={k: v for k, v in {"before": before}.items() if v is not None},
        )
        assert result is not None
        return result

    def get(self, queue_id: str) -> VoiceQueue:
        result = self._client._request(
            "GET",
            f"{self._base_path}/queues/{_segment(queue_id)}",
            cast_to=VoiceQueue,
        )
        assert result is not None
        return result

    def create(
        self,
        *,
        number: str,
        friendly_name: str,
        max_size: int | None = None,
        max_wait_seconds: int | None = None,
        agent_ids: builtins.list[str] | None = None,
    ) -> VoiceQueue:
        result = self._client._request(
            "POST",
            f"{self._base_path}/queues",
            cast_to=VoiceQueue,
            body={
                k: v
                for k, v in {
                    "number": number,
                    "friendlyName": friendly_name,
                    "maxSize": max_size,
                    "maxWaitSeconds": max_wait_seconds,
                    "agentIds": agent_ids,
                }.items()
                if v is not None
            },
            max_retries=0,
        )
        assert result is not None
        return result

    def update(
        self,
        queue_id: str,
        *,
        max_size: int | None = None,
        max_wait_seconds: int | None = None,
        agent_ids: builtins.list[str] | None = None,
    ) -> VoiceQueue:
        result = self._client._request(
            "PATCH",
            f"{self._base_path}/queues/{_segment(queue_id)}",
            cast_to=VoiceQueue,
            body={
                k: v
                for k, v in {"maxSize": max_size, "maxWaitSeconds": max_wait_seconds, "agentIds": agent_ids}.items()
                if v is not None
            },
            max_retries=0,
        )
        assert result is not None
        return result

    def delete(self, queue_id: str) -> QueueDeletion:
        result = self._client._request(
            "DELETE",
            f"{self._base_path}/queues/{_segment(queue_id)}",
            cast_to=QueueDeletion,
            max_retries=0,
        )
        assert result is not None
        return result

    def members(self, queue_id: str) -> QueueMembers:
        result = self._client._request(
            "GET",
            f"{self._base_path}/queues/{_segment(queue_id)}/members",
            cast_to=QueueMembers,
        )
        assert result is not None
        return result

    def member(self, queue_id: str, member_key: str) -> QueueMember:
        result = self._client._request(
            "GET",
            f"{self._base_path}/queues/{_segment(queue_id)}/members/{_segment(member_key)}",
            cast_to=QueueMember,
        )
        assert result is not None
        return result

    def move(
        self,
        queue_id: str,
        member_key: str,
        *,
        idempotency_key: str,
        url: str,
        method: Literal["GET", "POST"] | None = None,
    ) -> QueueMove:
        result = self._client._request(
            "POST",
            f"{self._base_path}/queues/{_segment(queue_id)}/members/{_segment(member_key)}",
            cast_to=QueueMove,
            body={k: v for k, v in {"url": url, "method": method}.items() if v is not None},
            extra_headers={"Idempotency-Key": _segment(idempotency_key)},
        )
        assert result is not None
        return result

    def availability(self, agent_id: str) -> QueueAgent:
        result = self._client._request(
            "GET",
            f"{self._base_path}/queue-agents/{_segment(agent_id)}/availability",
            cast_to=QueueAgent,
        )
        assert result is not None
        return result

    def set_availability(
        self, agent_id: str, *, state: Literal["ready", "away", "wrap-up"], version: int
    ) -> QueueAgent:
        result = self._client._request(
            "PUT",
            f"{self._base_path}/queue-agents/{_segment(agent_id)}/availability",
            cast_to=QueueAgent,
            body={k: v for k, v in {"state": state, "version": version}.items() if v is not None},
            max_retries=0,
        )
        assert result is not None
        return result


class AsyncQueues(AsyncAPIResource):
    async def list(self, *, before: str | None = None) -> QueueList:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/queues",
            cast_to=QueueList,
            query={k: v for k, v in {"before": before}.items() if v is not None},
        )
        assert result is not None
        return result

    async def get(self, queue_id: str) -> VoiceQueue:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/queues/{_segment(queue_id)}",
            cast_to=VoiceQueue,
        )
        assert result is not None
        return result

    async def create(
        self,
        *,
        number: str,
        friendly_name: str,
        max_size: int | None = None,
        max_wait_seconds: int | None = None,
        agent_ids: builtins.list[str] | None = None,
    ) -> VoiceQueue:
        result = await self._client._request(
            "POST",
            f"{self._base_path}/queues",
            cast_to=VoiceQueue,
            body={
                k: v
                for k, v in {
                    "number": number,
                    "friendlyName": friendly_name,
                    "maxSize": max_size,
                    "maxWaitSeconds": max_wait_seconds,
                    "agentIds": agent_ids,
                }.items()
                if v is not None
            },
            max_retries=0,
        )
        assert result is not None
        return result

    async def update(
        self,
        queue_id: str,
        *,
        max_size: int | None = None,
        max_wait_seconds: int | None = None,
        agent_ids: builtins.list[str] | None = None,
    ) -> VoiceQueue:
        result = await self._client._request(
            "PATCH",
            f"{self._base_path}/queues/{_segment(queue_id)}",
            cast_to=VoiceQueue,
            body={
                k: v
                for k, v in {"maxSize": max_size, "maxWaitSeconds": max_wait_seconds, "agentIds": agent_ids}.items()
                if v is not None
            },
            max_retries=0,
        )
        assert result is not None
        return result

    async def delete(self, queue_id: str) -> QueueDeletion:
        result = await self._client._request(
            "DELETE",
            f"{self._base_path}/queues/{_segment(queue_id)}",
            cast_to=QueueDeletion,
            max_retries=0,
        )
        assert result is not None
        return result

    async def members(self, queue_id: str) -> QueueMembers:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/queues/{_segment(queue_id)}/members",
            cast_to=QueueMembers,
        )
        assert result is not None
        return result

    async def member(self, queue_id: str, member_key: str) -> QueueMember:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/queues/{_segment(queue_id)}/members/{_segment(member_key)}",
            cast_to=QueueMember,
        )
        assert result is not None
        return result

    async def move(
        self,
        queue_id: str,
        member_key: str,
        *,
        idempotency_key: str,
        url: str,
        method: Literal["GET", "POST"] | None = None,
    ) -> QueueMove:
        result = await self._client._request(
            "POST",
            f"{self._base_path}/queues/{_segment(queue_id)}/members/{_segment(member_key)}",
            cast_to=QueueMove,
            body={k: v for k, v in {"url": url, "method": method}.items() if v is not None},
            extra_headers={"Idempotency-Key": _segment(idempotency_key)},
        )
        assert result is not None
        return result

    async def availability(self, agent_id: str) -> QueueAgent:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/queue-agents/{_segment(agent_id)}/availability",
            cast_to=QueueAgent,
        )
        assert result is not None
        return result

    async def set_availability(
        self, agent_id: str, *, state: Literal["ready", "away", "wrap-up"], version: int
    ) -> QueueAgent:
        result = await self._client._request(
            "PUT",
            f"{self._base_path}/queue-agents/{_segment(agent_id)}/availability",
            cast_to=QueueAgent,
            body={k: v for k, v in {"state": state, "version": version}.items() if v is not None},
            max_retries=0,
        )
        assert result is not None
        return result


class Conferences(SyncAPIResource):
    def list(self, *, before: str | None = None, status: str | None = None) -> ConferenceList:
        result = self._client._request(
            "GET",
            f"{self._base_path}/conferences",
            cast_to=ConferenceList,
            query={k: v for k, v in {"before": before, "status": status}.items() if v is not None},
        )
        assert result is not None
        return result

    def get(self, conference_id: str) -> Conference:
        result = self._client._request(
            "GET",
            f"{self._base_path}/conferences/{_segment(conference_id)}",
            cast_to=Conference,
        )
        assert result is not None
        return result

    def promote(
        self,
        call_id: str,
        *,
        idempotency_key: str,
        recording_consent: Literal[True],
        status_callback: str | None = None,
        status_callback_method: Literal["GET", "POST"] | None = None,
        status_callback_event: str | None = None,
    ) -> Promotion:
        if recording_consent is not True:
            raise ValueError("Recording consent must be confirmed")
        result = self._client._request(
            "POST",
            f"{self._base_path}/calls/{_segment(call_id)}/actions/conference",
            cast_to=Promotion,
            body={
                k: v
                for k, v in {
                    "recordingConsent": recording_consent,
                    "statusCallback": status_callback,
                    "statusCallbackMethod": status_callback_method,
                    "statusCallbackEvent": status_callback_event,
                    "callerEndConferenceOnExit": True,
                    "agentEndConferenceOnExit": True,
                }.items()
                if v is not None
            },
            extra_headers={"Idempotency-Key": _segment(idempotency_key)},
        )
        assert result is not None
        return result

    def participants(self, conference_id: str) -> Participants:
        result = self._client._request(
            "GET",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants",
            cast_to=Participants,
        )
        assert result is not None
        return result

    def participant(self, conference_id: str, participant_key: str) -> Participant:
        result = self._client._request(
            "GET",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants/{_segment(participant_key)}",
            cast_to=Participant,
        )
        assert result is not None
        return result

    def invite(
        self,
        conference_id: str,
        *,
        idempotency_key: str,
        agent_id: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        label: str | None = None,
        end_conference_on_exit: bool | None = None,
    ) -> Invitation:
        if not ((agent_id and to is None and from_ is None) or (agent_id is None and to and from_)):
            raise ValueError("Specify agent_id or both to and from_")
        result = self._client._request(
            "POST",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants",
            cast_to=Invitation,
            body={
                k: v
                for k, v in {
                    "agentId": agent_id,
                    "to": to,
                    "from": from_,
                    "label": label,
                    "endConferenceOnExit": end_conference_on_exit,
                }.items()
                if v is not None
            },
            extra_headers={"Idempotency-Key": _segment(idempotency_key)},
        )
        assert result is not None
        return result

    def update_participant(
        self,
        conference_id: str,
        participant_key: str,
        *,
        muted: bool | None = None,
        hold: bool | None = None,
        end_conference_on_exit: bool | None = None,
    ) -> Participant:
        result = self._client._request(
            "PATCH",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants/{_segment(participant_key)}",
            cast_to=Participant,
            body={
                k: v
                for k, v in {"muted": muted, "hold": hold, "endConferenceOnExit": end_conference_on_exit}.items()
                if v is not None
            },
            max_retries=0,
        )
        assert result is not None
        return result

    def remove_participant(self, conference_id: str, participant_key: str) -> VoiceStatus:
        result = self._client._request(
            "DELETE",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants/{_segment(participant_key)}",
            cast_to=VoiceStatus,
            max_retries=0,
        )
        assert result is not None
        return result

    def complete(self, conference_id: str) -> VoiceStatus:
        result = self._client._request(
            "PATCH",
            f"{self._base_path}/conferences/{_segment(conference_id)}",
            cast_to=VoiceStatus,
            body={k: v for k, v in {"status": "completed"}.items() if v is not None},
            max_retries=0,
        )
        assert result is not None
        return result

    def operation(self, operation_id: str) -> Operation:
        result = self._client._request(
            "GET",
            f"{self._base_path}/operations/{_segment(operation_id)}",
            cast_to=Operation,
        )
        assert result is not None
        return result

    def cancel(self, operation_id: str) -> VoiceStatus:
        result = self._client._request(
            "POST",
            f"{self._base_path}/operations/{_segment(operation_id)}/actions/cancel",
            cast_to=VoiceStatus,
            max_retries=0,
        )
        assert result is not None
        return result


class AsyncConferences(AsyncAPIResource):
    async def list(self, *, before: str | None = None, status: str | None = None) -> ConferenceList:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/conferences",
            cast_to=ConferenceList,
            query={k: v for k, v in {"before": before, "status": status}.items() if v is not None},
        )
        assert result is not None
        return result

    async def get(self, conference_id: str) -> Conference:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/conferences/{_segment(conference_id)}",
            cast_to=Conference,
        )
        assert result is not None
        return result

    async def promote(
        self,
        call_id: str,
        *,
        idempotency_key: str,
        recording_consent: Literal[True],
        status_callback: str | None = None,
        status_callback_method: Literal["GET", "POST"] | None = None,
        status_callback_event: str | None = None,
    ) -> Promotion:
        if recording_consent is not True:
            raise ValueError("Recording consent must be confirmed")
        result = await self._client._request(
            "POST",
            f"{self._base_path}/calls/{_segment(call_id)}/actions/conference",
            cast_to=Promotion,
            body={
                k: v
                for k, v in {
                    "recordingConsent": recording_consent,
                    "statusCallback": status_callback,
                    "statusCallbackMethod": status_callback_method,
                    "statusCallbackEvent": status_callback_event,
                    "callerEndConferenceOnExit": True,
                    "agentEndConferenceOnExit": True,
                }.items()
                if v is not None
            },
            extra_headers={"Idempotency-Key": _segment(idempotency_key)},
        )
        assert result is not None
        return result

    async def participants(self, conference_id: str) -> Participants:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants",
            cast_to=Participants,
        )
        assert result is not None
        return result

    async def participant(self, conference_id: str, participant_key: str) -> Participant:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants/{_segment(participant_key)}",
            cast_to=Participant,
        )
        assert result is not None
        return result

    async def invite(
        self,
        conference_id: str,
        *,
        idempotency_key: str,
        agent_id: str | None = None,
        to: str | None = None,
        from_: str | None = None,
        label: str | None = None,
        end_conference_on_exit: bool | None = None,
    ) -> Invitation:
        if not ((agent_id and to is None and from_ is None) or (agent_id is None and to and from_)):
            raise ValueError("Specify agent_id or both to and from_")
        result = await self._client._request(
            "POST",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants",
            cast_to=Invitation,
            body={
                k: v
                for k, v in {
                    "agentId": agent_id,
                    "to": to,
                    "from": from_,
                    "label": label,
                    "endConferenceOnExit": end_conference_on_exit,
                }.items()
                if v is not None
            },
            extra_headers={"Idempotency-Key": _segment(idempotency_key)},
        )
        assert result is not None
        return result

    async def update_participant(
        self,
        conference_id: str,
        participant_key: str,
        *,
        muted: bool | None = None,
        hold: bool | None = None,
        end_conference_on_exit: bool | None = None,
    ) -> Participant:
        result = await self._client._request(
            "PATCH",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants/{_segment(participant_key)}",
            cast_to=Participant,
            body={
                k: v
                for k, v in {"muted": muted, "hold": hold, "endConferenceOnExit": end_conference_on_exit}.items()
                if v is not None
            },
            max_retries=0,
        )
        assert result is not None
        return result

    async def remove_participant(self, conference_id: str, participant_key: str) -> VoiceStatus:
        result = await self._client._request(
            "DELETE",
            f"{self._base_path}/conferences/{_segment(conference_id)}/participants/{_segment(participant_key)}",
            cast_to=VoiceStatus,
            max_retries=0,
        )
        assert result is not None
        return result

    async def complete(self, conference_id: str) -> VoiceStatus:
        result = await self._client._request(
            "PATCH",
            f"{self._base_path}/conferences/{_segment(conference_id)}",
            cast_to=VoiceStatus,
            body={k: v for k, v in {"status": "completed"}.items() if v is not None},
            max_retries=0,
        )
        assert result is not None
        return result

    async def operation(self, operation_id: str) -> Operation:
        result = await self._client._request(
            "GET",
            f"{self._base_path}/operations/{_segment(operation_id)}",
            cast_to=Operation,
        )
        assert result is not None
        return result

    async def cancel(self, operation_id: str) -> VoiceStatus:
        result = await self._client._request(
            "POST",
            f"{self._base_path}/operations/{_segment(operation_id)}/actions/cancel",
            cast_to=VoiceStatus,
            max_retries=0,
        )
        assert result is not None
        return result

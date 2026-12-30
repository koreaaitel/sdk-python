from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from typing import Any
from urllib.parse import quote
from uuid import uuid4

import httpx

from .._resource import AsyncAPIResource, SyncAPIResource
from .._utils import strip_not_given
from ..types.fax import Fax, FaxContent, FaxDirection, FaxDocument, FaxPage

_PATH = "/v2/faxes"
_DOCUMENTS_PATH = "/v2/fax-documents"

_DOC = """팩스 리소스. 유료 요금제에서 국내 팩스 번호로 PDF 를 보냅니다.

Example::

    with open("estimate.pdf", "rb") as f:
        document = client.faxes.upload_document(file=f.read(), filename="estimate.pdf")
    fax = client.faxes.send(from_="07012345678", to="0212345678", document_id=document.document_id)
"""

_UPLOAD_DOC = """보낼 PDF 를 올립니다. 10MB, 50장까지입니다.

        Args:
            file: PDF 내용.
            filename: 팩스 내역에 보일 파일 이름.
        """

_SEND_DOC = """올린 문서를 팩스 한 곳에 보냅니다. 상대가 받은 장마다 요금이 붙습니다.

        응답은 접수된 상태(``queued``)입니다. 결과는 ``get()`` 이나 ``fax.sent``·``fax.failed`` 웹훅으로 확인합니다.

        Args:
            from_: 보내는 번호. 계정에 있는 070·지역번호·대표번호.
            to: 받는 팩스 번호(국내).
            document_id: ``upload_document()`` 응답의 ``document_id``.
            idempotency_key: 같은 값으로 다시 부르면 새로 보내지 않고 처음 보낸 팩스를 돌려줍니다.
                생략하면 호출마다 새 값을 넣어, SDK 가 자동으로 재시도해도 두 번 보내지 않습니다.
        """

_LIST_DOC = """주고받은 팩스를 최신순으로 조회합니다.

        Args:
            direction: ``inbound`` = 받은 팩스, ``outbound`` = 보낸 팩스. 생략하면 모두.
            limit: 한 번에 받을 개수(1~100, 기본 20).
            cursor: 앞 응답의 ``next_cursor``.
        """

_ITER_DOC = """다음 페이지까지 이어서 하나씩 돌려줍니다."""
_GET_DOC = """팩스 하나의 상태와 장수를 조회합니다."""
_DOWNLOAD_DOC = """팩스 문서(PDF)를 받습니다. 문서는 90일 동안 보관합니다.

        Raises:
            ConflictError: 아직 받는 중(``fax_not_ready``).
            NotFoundError: 팩스가 없거나 문서가 지워짐(``fax_content_not_found``).
        """


def _file(file: bytes, filename: str) -> dict[str, Any]:
    return {"file": (filename, file, "application/pdf")}


def _send_body(from_: str, to: str, document_id: str, idempotency_key: str | None) -> dict[str, Any]:
    return {"from": from_, "to": to, "documentId": document_id, "idempotencyKey": idempotency_key or str(uuid4())}


def _query(direction: FaxDirection | None, limit: int | None, cursor: str | None) -> dict[str, Any] | None:
    return strip_not_given({"direction": direction, "limit": limit, "cursor": cursor}) or None


def _fax_path(fax_id: str) -> str:
    return f"{_PATH}/{quote(fax_id, safe='')}"


def _content(response: httpx.Response) -> FaxContent:
    return FaxContent(data=response.content, content_type=response.headers.get("content-type", "application/pdf"))


class Faxes(SyncAPIResource):
    __doc__ = _DOC

    def upload_document(
        self, *, file: bytes, filename: str,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> FaxDocument:
        return self._client._post(
            _DOCUMENTS_PATH, files=_file(file, filename), cast_to=FaxDocument, extra_headers=extra_headers, timeout=timeout,
        )

    upload_document.__doc__ = _UPLOAD_DOC

    def send(
        self, *, from_: str, to: str, document_id: str, idempotency_key: str | None = None,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> Fax:
        return self._client._post(
            _PATH, body=_send_body(from_, to, document_id, idempotency_key), cast_to=Fax,
            extra_headers=extra_headers, timeout=timeout,
        )

    send.__doc__ = _SEND_DOC

    def get(
        self, fax_id: str, *,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> Fax:
        return self._client._get(_fax_path(fax_id), cast_to=Fax, extra_headers=extra_headers, timeout=timeout)

    get.__doc__ = _GET_DOC

    def download(
        self, fax_id: str, *,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> FaxContent:
        return _content(self._client._get_raw(
            f"{_fax_path(fax_id)}/content", extra_headers=extra_headers, timeout=timeout, follow_redirects=True,
        ))

    download.__doc__ = _DOWNLOAD_DOC

    def iter(self, *, direction: FaxDirection | None = None, limit: int | None = None) -> Iterator[Fax]:
        cursor: str | None = None
        while True:
            page = self.list(direction=direction, limit=limit, cursor=cursor)
            yield from page.data
            cursor = page.next_cursor
            if cursor is None:
                return

    iter.__doc__ = _ITER_DOC

    def list(
        self, *, direction: FaxDirection | None = None, limit: int | None = None, cursor: str | None = None,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> FaxPage:
        return self._client._get(
            _PATH, query=_query(direction, limit, cursor), cast_to=FaxPage, extra_headers=extra_headers, timeout=timeout,
        )

    list.__doc__ = _LIST_DOC


class AsyncFaxes(AsyncAPIResource):
    __doc__ = _DOC

    async def upload_document(
        self, *, file: bytes, filename: str,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> FaxDocument:
        return await self._client._post(
            _DOCUMENTS_PATH, files=_file(file, filename), cast_to=FaxDocument, extra_headers=extra_headers, timeout=timeout,
        )

    upload_document.__doc__ = _UPLOAD_DOC

    async def send(
        self, *, from_: str, to: str, document_id: str, idempotency_key: str | None = None,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> Fax:
        return await self._client._post(
            _PATH, body=_send_body(from_, to, document_id, idempotency_key), cast_to=Fax,
            extra_headers=extra_headers, timeout=timeout,
        )

    send.__doc__ = _SEND_DOC

    async def get(
        self, fax_id: str, *,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> Fax:
        return await self._client._get(_fax_path(fax_id), cast_to=Fax, extra_headers=extra_headers, timeout=timeout)

    get.__doc__ = _GET_DOC

    async def download(
        self, fax_id: str, *,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> FaxContent:
        return _content(await self._client._get_raw(
            f"{_fax_path(fax_id)}/content", extra_headers=extra_headers, timeout=timeout, follow_redirects=True,
        ))

    download.__doc__ = _DOWNLOAD_DOC

    async def iter(self, *, direction: FaxDirection | None = None, limit: int | None = None) -> AsyncIterator[Fax]:
        cursor: str | None = None
        while True:
            page = await self.list(direction=direction, limit=limit, cursor=cursor)
            for fax in page.data:
                yield fax
            cursor = page.next_cursor
            if cursor is None:
                return

    iter.__doc__ = _ITER_DOC

    async def list(
        self, *, direction: FaxDirection | None = None, limit: int | None = None, cursor: str | None = None,
        extra_headers: dict[str, str] | None = None, timeout: float | httpx.Timeout | None = None,
    ) -> FaxPage:
        return await self._client._get(
            _PATH, query=_query(direction, limit, cursor), cast_to=FaxPage, extra_headers=extra_headers, timeout=timeout,
        )

    list.__doc__ = _LIST_DOC

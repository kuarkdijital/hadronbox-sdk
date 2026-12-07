"""Asynchronous HTTP layer (httpx.AsyncClient): same retries, errors and timeouts as the synchronous transport."""

from __future__ import annotations

import asyncio
import codecs
from typing import Any, AsyncIterable, AsyncIterator, Awaitable, Callable, Mapping, Optional

import httpx

from ._transport import (
    MAX_ERROR_BODY,
    NETWORK_ERRORS,
    Operation,
    RawResponse,
    TransportBase,
    _is_timeout,
    _lower_headers,
    _reason,
    decode_success,
    set_idle_timeout,
)
from .errors import HadronboxConnectionError

#: async (method, url, headers, body, timeout) -> RawResponse.
AsyncSender = Callable[[str, str, Mapping[str, str], Optional[bytes], float], Awaitable[RawResponse]]


async def _no_close() -> None:
    return None


class AsyncStreamResponse:
    """Open streaming answer of a stream operation, asynchronous form of :class:`hadronbox.StreamResponse`.

    ``async for chunk in response`` yields ``bytes`` as the server sends them; :meth:`aiter_lines` yields decoded lines.
    Close it with :meth:`aclose` (or ``async with``). Every failure while reading raises
    :class:`HadronboxConnectionError`; nothing is retried once the headers have arrived.
    """

    def __init__(
        self,
        status: int,
        headers: Mapping[str, str],
        chunks: AsyncIterable[bytes],
        close: Optional[Callable[[], Awaitable[None]]] = None,
        *,
        operation_id: str = "stream",
    ) -> None:
        self.status = status
        #: Header names lower-cased.
        self.headers = headers
        self.operation_id = operation_id
        self._chunks: AsyncIterator[bytes] = chunks.__aiter__()
        self._close = close or _no_close
        self.closed = False

    async def __aiter__(self) -> AsyncIterator[bytes]:
        try:
            async for chunk in self._chunks:
                if chunk:
                    yield chunk
        except NETWORK_ERRORS as error:
            await self.aclose()
            reason = "no data within the idle timeout" if _is_timeout(error) else _reason(error)
            raise HadronboxConnectionError(f"{self.operation_id}: stream failed: {reason}", self.operation_id) from error
        await self.aclose()

    async def aiter_lines(self) -> AsyncIterator[str]:
        """Decoded (UTF-8) lines without the line break, as they arrive."""
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        pending = ""
        async for chunk in self:
            pending += decoder.decode(chunk)
            *lines, pending = pending.split("\n")
            for line in lines:
                yield line[:-1] if line.endswith("\r") else line
        pending += decoder.decode(b"", final=True)
        if pending:
            yield pending[:-1] if pending.endswith("\r") else pending

    async def aread(self) -> bytes:
        """The rest of the body (waits until the stream ends)."""
        return b"".join([chunk async for chunk in self])

    async def aclose(self) -> None:
        if self.closed:
            return
        self.closed = True
        await self._close()

    async def __aenter__(self) -> "AsyncStreamResponse":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()


#: async (method, url, headers, body, timeout, idle_timeout) -> AsyncStreamResponse.
AsyncStreamSender = Callable[
    [str, str, Mapping[str, str], Optional[bytes], float, Optional[float]], Awaitable[AsyncStreamResponse]
]


async def _one_chunk(data: bytes) -> AsyncIterator[bytes]:
    yield data


def async_httpx_sender(client: httpx.AsyncClient) -> AsyncSender:
    """Sender over an ``httpx.AsyncClient`` (redirects are never followed)."""

    async def send(method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float) -> RawResponse:
        response = await client.request(
            method, url, headers=dict(headers), content=body, timeout=timeout, follow_redirects=False
        )
        return RawResponse(response.status_code, _lower_headers(response.headers), response.content)

    return send


def async_httpx_stream_sender(client: httpx.AsyncClient) -> AsyncStreamSender:
    """Stream sender over an ``httpx.AsyncClient``: returns once the headers have arrived."""

    async def send(
        method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float, idle_timeout: Optional[float]
    ) -> AsyncStreamResponse:
        request = client.build_request(method, url, headers=dict(headers), content=body, timeout=httpx.Timeout(timeout))
        response = await client.send(request, stream=True, follow_redirects=False)
        lowered = _lower_headers(response.headers)
        if not 200 <= response.status_code < 300:
            try:
                data = b""
                async for chunk in response.aiter_raw():
                    data += chunk
                    if len(data) >= MAX_ERROR_BODY:
                        break
            finally:
                await response.aclose()
            return AsyncStreamResponse(response.status_code, lowered, _one_chunk(data[:MAX_ERROR_BODY]))
        set_idle_timeout(response, idle_timeout)
        return AsyncStreamResponse(response.status_code, lowered, response.aiter_raw(), response.aclose)

    return send


def async_stream_sender_from(sender: AsyncSender) -> AsyncStreamSender:
    """Adapts a buffered :data:`AsyncSender` (tests) to stream operations: the body arrives as one chunk."""

    async def send(
        method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float, idle_timeout: Optional[float]
    ) -> AsyncStreamResponse:
        raw = await sender(method, url, headers, body, timeout)
        return AsyncStreamResponse(raw.status, raw.headers, _one_chunk(raw.body))

    return send


class AsyncTransport(TransportBase):
    """Asynchronous transport."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        user_agent: str,
        timeout: float,
        max_retries: int,
        max_retry_delay: float,
        sender: AsyncSender,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        stream_sender: Optional[AsyncStreamSender] = None,
        stream_idle_timeout: Optional[float] = None,
    ) -> None:
        super().__init__(
            api_key=api_key,
            base_url=base_url,
            user_agent=user_agent,
            timeout=timeout,
            max_retries=max_retries,
            max_retry_delay=max_retry_delay,
            stream_idle_timeout=stream_idle_timeout,
        )
        self._sender = sender
        self._stream_sender = stream_sender or async_stream_sender_from(sender)
        self._sleep = sleep

    async def request(
        self,
        operation: Operation,
        *,
        path_params: Mapping[str, Any],
        query: Mapping[str, Any],
        body: Any,
        timeout: Optional[float] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> Any:
        url, request_headers, payload = self._prepare(operation, path_params, query, body, headers)
        per_attempt = self._attempt_timeout(timeout)

        attempt = 0
        while True:
            try:
                response = await self._sender(operation.method, url, request_headers, payload, per_attempt)
            except NETWORK_ERRORS as error:
                await self._sleep(self._network_retry_delay(operation, error, attempt))
                attempt += 1
                continue

            if 200 <= response.status < 300:
                self._warn_deprecation(operation, response.headers)
                if operation.response == "stream":
                    return AsyncStreamResponse(
                        response.status, response.headers, _one_chunk(response.body), operation_id=operation.id
                    )
                return decode_success(operation, response)

            await self._sleep(self._status_retry_delay(operation, response, attempt))
            attempt += 1

    async def stream(
        self,
        operation: Operation,
        *,
        path_params: Mapping[str, Any],
        query: Mapping[str, Any],
        body: Any,
        timeout: Optional[float] = None,
        idle_timeout: Optional[float] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> AsyncStreamResponse:
        """Stream operation: returns once the headers have arrived (same rules as the synchronous transport)."""
        url, request_headers, payload = self._prepare(operation, path_params, query, body, headers)
        per_attempt = self._attempt_timeout(timeout)
        idle = self._idle_timeout(idle_timeout)

        attempt = 0
        while True:
            try:
                response = await self._stream_sender(operation.method, url, request_headers, payload, per_attempt, idle)
            except NETWORK_ERRORS as error:
                await self._sleep(self._network_retry_delay(operation, error, attempt))
                attempt += 1
                continue

            if 200 <= response.status < 300:
                self._warn_deprecation(operation, response.headers)
                response.operation_id = operation.id
                return response

            try:
                raw = RawResponse(response.status, response.headers, (await response.aread())[:MAX_ERROR_BODY])
            except HadronboxConnectionError:
                raw = RawResponse(response.status, response.headers, b"")
            finally:
                await response.aclose()
            await self._sleep(self._status_retry_delay(operation, raw, attempt))
            attempt += 1

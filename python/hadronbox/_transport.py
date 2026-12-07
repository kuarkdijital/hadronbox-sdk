"""Hand-written HTTP layer: auth, retries, errors, deprecation warnings (no endpoint knowledge).

Endpoints come from the generated route table (``_generated.OPERATIONS``). The default HTTP client is httpx; the
``sender`` hooks let tests (or a custom stack) replace it. A stdlib-only sender (urllib) is kept as well.
"""

from __future__ import annotations

import codecs
import email.utils
import http.client
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import warnings
from dataclasses import dataclass
from typing import Any, Callable, Iterable, Iterator, Mapping, Optional, Tuple, Type

import httpx

from ._model import to_json
from .errors import (
    HadronboxApiError,
    HadronboxConfigError,
    HadronboxConnectionError,
    HadronboxRateLimitError,
)

#: 503 + Retry-After is retried only for these (the server answered, so it did not apply the change).
IDEMPOTENT = frozenset({"GET", "PUT", "DELETE"})
#: A network error (no answer) is retried only for these. DELETE is left out on purpose: if the first attempt reached
#: the server, the repeat answers 404 although the delete succeeded; the caller gets HadronboxConnectionError instead
#: and can check the resource itself.
NETWORK_RETRY = frozenset({"GET", "PUT"})
#: Errors that mean "no (complete) HTTP answer": socket/DNS/TLS/timeouts (OSError, URLError, httpx.TransportError) and
#: malformed or cut answers (http.client.HTTPException: IncompleteRead, BadStatusLine, RemoteDisconnected).
NETWORK_ERRORS: Tuple[Type[BaseException], ...] = (OSError, urllib.error.URLError, http.client.HTTPException, httpx.TransportError)
BASE_BACKOFF = 0.5
#: Read size for stream bodies; chunks are handed over as the server sends them.
STREAM_CHUNK = 64 * 1024
#: Error bodies of stream operations are read up to this size (the envelope is small).
MAX_ERROR_BODY = 1024 * 1024
#: Headers the caller may not set per request (the transport owns them).
_RESERVED_HEADERS = frozenset({"accept", "authorization", "user-agent", "content-type", "content-length", "host"})


@dataclass(frozen=True)
class Operation:
    """One row of the generated route table; ``path`` is relative to the versioned base URL."""

    id: str
    method: str
    path: str
    path_params: Tuple[str, ...]
    response: str  # "json" | "empty" | "stream" | "binary" (application/octet-stream, returned as bytes)


@dataclass(frozen=True)
class RawResponse:
    """HTTP answer as received (header names lower-cased)."""

    status: int
    headers: Mapping[str, str]
    body: bytes


#: (method, url, headers, body, timeout) -> RawResponse. Raises OSError-like errors when no answer arrives.
Sender = Callable[[str, str, Mapping[str, str], Optional[bytes], float], RawResponse]


def _is_timeout(error: BaseException) -> bool:
    return isinstance(error, (TimeoutError, httpx.TimeoutException))


def _reason(error: BaseException) -> str:
    return str(getattr(error, "reason", None) or error) or type(error).__name__


class StreamResponse:
    """Open streaming answer of a stream operation (``sandboxes.stream_output``, ``text/event-stream``).

    Iterate it for ``bytes`` chunks as the server sends them, or use :meth:`iter_lines`; close it when done (it is a
    context manager and closes itself at the end of the body). Every failure while reading (idle timeout, connection
    reset, cut body) raises :class:`HadronboxConnectionError`; nothing is retried once the headers have arrived.
    Iterating a second time yields nothing: the body is read once.
    """

    def __init__(
        self,
        status: int,
        headers: Mapping[str, str],
        chunks: Iterable[bytes],
        close: Optional[Callable[[], None]] = None,
        *,
        operation_id: str = "stream",
    ) -> None:
        self.status = status
        #: Header names lower-cased.
        self.headers = headers
        self.operation_id = operation_id
        self._chunks: Iterator[bytes] = iter(chunks)
        self._close = close
        self.closed = False

    def __iter__(self) -> Iterator[bytes]:
        try:
            for chunk in self._chunks:
                if chunk:
                    yield chunk
        except NETWORK_ERRORS as error:
            self.close()
            reason = "no data within the idle timeout" if _is_timeout(error) else _reason(error)
            raise HadronboxConnectionError(f"{self.operation_id}: stream failed: {reason}", self.operation_id) from error
        self.close()

    def iter_lines(self) -> Iterator[str]:
        """Decoded (UTF-8) lines without the line break, as they arrive; a final line without a break is yielded too."""
        decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")
        pending = ""
        for chunk in self:
            pending += decoder.decode(chunk)
            *lines, pending = pending.split("\n")
            for line in lines:
                yield line[:-1] if line.endswith("\r") else line
        pending += decoder.decode(b"", final=True)
        if pending:
            yield pending[:-1] if pending.endswith("\r") else pending

    def read(self) -> bytes:
        """The rest of the body (blocks until the stream ends)."""
        return b"".join(self)

    def close(self) -> None:
        if self.closed:
            return
        self.closed = True
        if self._close is not None:
            self._close()

    def __enter__(self) -> "StreamResponse":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()


#: (method, url, headers, body, timeout, idle_timeout) -> StreamResponse. ``timeout`` bounds connect + headers,
#: ``idle_timeout`` (None: no limit) each read of the body. Raises like :data:`Sender` when no answer arrives.
StreamSender = Callable[[str, str, Mapping[str, str], Optional[bytes], float, Optional[float]], StreamResponse]


# ---------------------------------------------------------------------------------------------------------------
# httpx senders (default)
# ---------------------------------------------------------------------------------------------------------------


def _lower_headers(headers: httpx.Headers) -> dict[str, str]:
    return {key.lower(): value for key, value in headers.items()}


def set_idle_timeout(response: httpx.Response, idle_timeout: Optional[float]) -> None:
    """After the headers: bound each read of the body by ``idle_timeout`` instead of the header timeout.

    httpx hands the request's timeout dictionary to httpcore, which reads the ``read`` value again when the body starts.
    If that ever changes, body reads keep the header timeout (stricter, never unbounded).
    """
    timeouts = response.request.extensions.get("timeout")
    if isinstance(timeouts, dict):
        timeouts["read"] = idle_timeout


def httpx_sender(client: httpx.Client) -> Sender:
    """Sender over an ``httpx.Client`` (redirects are never followed: they would carry the Authorization header)."""

    def send(method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float) -> RawResponse:
        response = client.request(method, url, headers=dict(headers), content=body, timeout=timeout, follow_redirects=False)
        return RawResponse(response.status_code, _lower_headers(response.headers), response.content)

    return send


def httpx_stream_sender(client: httpx.Client) -> StreamSender:
    """Stream sender over an ``httpx.Client``: returns once the headers have arrived; the body is read incrementally."""

    def send(
        method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float, idle_timeout: Optional[float]
    ) -> StreamResponse:
        request = client.build_request(method, url, headers=dict(headers), content=body, timeout=httpx.Timeout(timeout))
        response = client.send(request, stream=True, follow_redirects=False)
        lowered = _lower_headers(response.headers)
        if not 200 <= response.status_code < 300:
            try:
                data = b""
                for chunk in response.iter_raw():
                    data += chunk
                    if len(data) >= MAX_ERROR_BODY:
                        break
            finally:
                response.close()
            return StreamResponse(response.status_code, lowered, [data[:MAX_ERROR_BODY]])
        set_idle_timeout(response, idle_timeout)
        return StreamResponse(response.status_code, lowered, response.iter_raw(), response.close)

    return send


# ---------------------------------------------------------------------------------------------------------------
# urllib senders (stdlib only; pass them as sender / stream_sender to avoid httpx at runtime)
# ---------------------------------------------------------------------------------------------------------------


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    """Never follow redirects: urllib would forward the Authorization header to the new location."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        return None


_OPENER = urllib.request.build_opener(_NoRedirect)


def urllib_sender(method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float) -> RawResponse:
    """Stdlib sender (urllib). HTTP error statuses are returned, not raised."""
    request = urllib.request.Request(url, data=body, method=method, headers=dict(headers))
    try:
        with _OPENER.open(request, timeout=timeout) as response:
            return RawResponse(response.status, {k.lower(): v for k, v in response.headers.items()}, response.read())
    except urllib.error.HTTPError as error:
        with error:
            return RawResponse(error.code, {k.lower(): v for k, v in error.headers.items()}, error.read())


def _set_read_timeout(response: Any, seconds: Optional[float]) -> None:
    """After the headers: give each socket read its own (idle) timeout instead of the connect timeout.

    urllib passes ``timeout`` to the socket, where it bounds connect and every later read. CPython's HTTPResponse reads
    through ``fp`` (a buffered SocketIO); its socket is ``fp.raw._sock``. If that layout ever changes, reads keep the
    connect timeout (stricter, never unbounded).
    """
    sock = getattr(getattr(getattr(response, "fp", None), "raw", None), "_sock", None)
    if sock is not None and hasattr(sock, "settimeout"):
        sock.settimeout(seconds)


def _read_chunks(response: Any) -> Iterator[bytes]:
    while True:
        chunk = response.read1(STREAM_CHUNK)
        if not chunk:
            return
        yield chunk


def urllib_stream_sender(
    method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float, idle_timeout: Optional[float]
) -> StreamResponse:
    """Stdlib stream sender (urllib): returns as soon as the headers have arrived; the body is read incrementally."""
    request = urllib.request.Request(url, data=body, method=method, headers=dict(headers))
    try:
        response = _OPENER.open(request, timeout=timeout)
    except urllib.error.HTTPError as error:
        with error:
            return StreamResponse(error.code, {k.lower(): v for k, v in error.headers.items()}, [error.read(MAX_ERROR_BODY)])
    try:
        _set_read_timeout(response, idle_timeout)
    except OSError:
        response.close()
        raise
    return StreamResponse(response.status, {k.lower(): v for k, v in response.headers.items()}, _read_chunks(response), response.close)


def stream_sender_from(sender: Sender) -> StreamSender:
    """Adapts a buffered :data:`Sender` (tests, custom transports) to stream operations: the body arrives as one chunk."""

    def send(
        method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float, idle_timeout: Optional[float]
    ) -> StreamResponse:
        raw = sender(method, url, headers, body, timeout)
        return StreamResponse(raw.status, raw.headers, [raw.body])

    return send


# ---------------------------------------------------------------------------------------------------------------
# Request building and error mapping (shared by the sync and async transports)
# ---------------------------------------------------------------------------------------------------------------


def normalize_base_url(raw: str) -> str:
    """https only (http just for localhost); no credentials, query or fragment; no trailing slash."""
    parsed = urllib.parse.urlsplit(raw)
    local = parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if not parsed.netloc or not (parsed.scheme == "https" or (parsed.scheme == "http" and local)):
        raise HadronboxConfigError("base_url must be an https URL (http is only allowed for localhost)")
    if parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise HadronboxConfigError("base_url must not contain credentials, a query or a fragment")
    return raw.rstrip("/")


def build_path(operation: Operation, path_params: Mapping[str, Any]) -> str:
    """Fill ``{name}`` placeholders; each value is one encoded path segment ('', '.', '..' rejected)."""
    path = operation.path
    for name in operation.path_params:
        value = path_params.get(name)
        text = "" if value is None else str(value)
        if text in ("", ".", ".."):
            raise HadronboxConfigError(f'{operation.id}: path parameter "{name}" must be a non-empty id')
        path = path.replace("{" + name + "}", urllib.parse.quote(text, safe=""))
    return path


def _query_value(value: Any) -> str:
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def build_query(query: Mapping[str, Any]) -> str:
    pairs = [(key, _query_value(value)) for key, value in query.items() if value is not None]
    return "?" + urllib.parse.urlencode(pairs) if pairs else ""


def parse_retry_after(value: Optional[str], now: Optional[float] = None) -> Optional[float]:
    """``Retry-After`` as delta seconds or HTTP-date -> seconds (None when absent or unparsable)."""
    if value is None or not value.strip():
        return None
    text = value.strip()
    if text.isdigit():
        return float(text)
    try:
        when = email.utils.parsedate_to_datetime(text)
    except (TypeError, ValueError):
        return None
    if when is None:
        return None
    current = time.time() if now is None else now
    return max(0.0, when.timestamp() - current)


_ACCEPT = {"stream": "text/event-stream", "binary": "application/octet-stream"}
_HEADER_NAME = re.compile(r"^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")


def _parse_body(raw: bytes) -> Any:
    if not raw:
        return None
    text = raw.decode("utf-8", errors="replace")
    try:
        return json.loads(text)
    except ValueError:
        return text


def to_api_error(operation_id: str, response: RawResponse, retry_after: Optional[float]) -> HadronboxApiError:
    body = _parse_body(response.body)
    envelope = body if isinstance(body, dict) else {}
    details = envelope.get("details") if isinstance(envelope.get("details"), dict) else None
    if retry_after is None and details is not None and isinstance(details.get("retryAfterSeconds"), (int, float)):
        retry_after = float(details["retryAfterSeconds"])
    message = envelope.get("message")
    if isinstance(message, list) and message and all(isinstance(item, str) for item in message):
        message = "; ".join(message)  # VALIDATION: one entry per invalid field
    kwargs: dict[str, Any] = {
        "status": response.status,
        "operation_id": operation_id,
        "message": message if isinstance(message, str) and message else f"HTTP {response.status}",
        "code": envelope.get("code") if isinstance(envelope.get("code"), str) else None,
        "error": envelope.get("error") if isinstance(envelope.get("error"), str) else None,
        "details": details,
        "retry_after": retry_after,
        "request_id": response.headers.get("x-request-id"),
        "body": body,
    }
    if response.status == 429:
        return HadronboxRateLimitError(**kwargs)
    return HadronboxApiError(**kwargs)


def decode_success(operation: Operation, response: RawResponse) -> Any:
    """Value of a 2xx answer of a non-stream request."""
    if operation.response == "empty":
        return None
    if operation.response == "binary":
        return response.body
    return _parse_body(response.body)


class TransportBase:
    """Configuration, request building, retry decisions and deprecation warnings (no I/O)."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        user_agent: str,
        timeout: float,
        max_retries: int,
        max_retry_delay: float,
        stream_idle_timeout: Optional[float] = None,
    ) -> None:
        self._api_key = api_key
        self.base_url = base_url
        self._user_agent = user_agent
        self._timeout = timeout
        self._max_retries = max_retries
        self._max_retry_delay = max_retry_delay
        self._stream_idle_timeout = stream_idle_timeout
        self._warned: set[str] = set()

    def _prepare(
        self,
        operation: Operation,
        path_params: Mapping[str, Any],
        query: Mapping[str, Any],
        body: Any,
        extra_headers: Optional[Mapping[str, str]] = None,
    ) -> tuple[str, dict[str, str], Optional[bytes]]:
        url = self.base_url + build_path(operation, path_params) + build_query(query)
        headers: dict[str, str] = {}
        for name, value in (extra_headers or {}).items():
            if not _HEADER_NAME.match(name) or name.lower() in _RESERVED_HEADERS:
                raise HadronboxConfigError(f"header {name!r} cannot be set per request")
            if re.search(r"[\x00-\x1f\x7f]", value):
                raise HadronboxConfigError(f"header {name!r} must not contain control characters")
            headers[name] = value
        headers.update(
            {
                "Authorization": f"Bearer {self._api_key}",
                "Accept": _ACCEPT.get(operation.response, "application/json"),
                "User-Agent": self._user_agent,
            }
        )
        if operation.response == "stream":
            # Compressed event streams are buffered by some stacks; ask for the plain body.
            headers.setdefault("Accept-Encoding", "identity")
        payload: Optional[bytes] = None
        if isinstance(body, (bytes, bytearray, memoryview)):
            # File upload (application/octet-stream): sent as is.
            headers["Content-Type"] = "application/octet-stream"
            payload = bytes(body)
        elif body is not None:
            headers["Content-Type"] = "application/json"
            payload = json.dumps(to_json(body), separators=(",", ":")).encode("utf-8")
        return url, headers, payload

    def _attempt_timeout(self, timeout: Optional[float]) -> float:
        if timeout is not None and (isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0):
            raise HadronboxConfigError("timeout must be > 0")
        return self._timeout if timeout is None else float(timeout)

    def _idle_timeout(self, idle_timeout: Optional[float]) -> Optional[float]:
        idle = self._stream_idle_timeout if idle_timeout is None else idle_timeout
        if idle is not None and idle <= 0:
            raise HadronboxConfigError("idle_timeout must be > 0")
        return idle

    def _network_retry_delay(self, operation: Operation, error: BaseException, attempt: int) -> float:
        """Seconds to wait before retrying after a network error, or raises HadronboxConnectionError."""
        # A request that may have reached the server is retried only when repeating it is harmless.
        if operation.method in NETWORK_RETRY and attempt < self._max_retries:
            return self._backoff(attempt)
        raise HadronboxConnectionError(f"{operation.id}: {_reason(error)}", operation.id) from error

    def _status_retry_delay(self, operation: Operation, response: RawResponse, attempt: int) -> float:
        """Seconds to wait before retrying an error answer, or raises the mapped API error."""
        retry_after = parse_retry_after(response.headers.get("retry-after"))
        error = to_api_error(operation.id, response, retry_after)
        # 429 = not processed, safe to repeat for every method. 503 + Retry-After only for idempotent methods.
        retryable = response.status == 429 or (
            response.status == 503 and retry_after is not None and operation.method in IDEMPOTENT
        )
        if not retryable or attempt >= self._max_retries:
            raise error
        delay = retry_after if retry_after is not None else self._backoff(attempt)
        if delay > self._max_retry_delay:
            raise error
        return delay

    def _backoff(self, attempt: int) -> float:
        return float(min(BASE_BACKOFF * 2**attempt, self._max_retry_delay))

    def _warn_deprecation(self, operation: Operation, headers: Mapping[str, str]) -> None:
        """Warn once per operation when the server marks it deprecated."""
        deprecation = headers.get("deprecation")
        if deprecation is None or operation.id in self._warned:
            return
        self._warned.add(operation.id)
        sunset = headers.get("sunset")
        link = headers.get("link")
        message = f"{operation.method} {operation.path} ({operation.id}) is deprecated (Deprecation: {deprecation})"
        if sunset:
            message += f"; sunset {sunset}"
        if link:
            message += f"; see {link}"
        warnings.warn(message, DeprecationWarning, stacklevel=4)


class Transport(TransportBase):
    """Synchronous transport."""

    def __init__(
        self,
        *,
        api_key: str,
        base_url: str,
        user_agent: str,
        timeout: float,
        max_retries: int,
        max_retry_delay: float,
        sender: Sender,
        sleep: Callable[[float], None],
        stream_sender: Optional[StreamSender] = None,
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
        self._stream_sender = stream_sender or stream_sender_from(sender)
        self._sleep = sleep

    def request(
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
                response = self._sender(operation.method, url, request_headers, payload, per_attempt)
            except NETWORK_ERRORS as error:
                self._sleep(self._network_retry_delay(operation, error, attempt))
                attempt += 1
                continue

            if 200 <= response.status < 300:
                self._warn_deprecation(operation, response.headers)
                if operation.response == "stream":
                    return StreamResponse(response.status, response.headers, [response.body], operation_id=operation.id)
                return decode_success(operation, response)

            self._sleep(self._status_retry_delay(operation, response, attempt))
            attempt += 1

    def stream(
        self,
        operation: Operation,
        *,
        path_params: Mapping[str, Any],
        query: Mapping[str, Any],
        body: Any,
        timeout: Optional[float] = None,
        idle_timeout: Optional[float] = None,
        headers: Optional[Mapping[str, str]] = None,
    ) -> StreamResponse:
        """Stream operation: returns once the headers have arrived.

        ``timeout`` bounds connect + headers per attempt; ``idle_timeout`` (default: the client's stream idle timeout)
        each read of the body. Retries (network error before the headers, 429, 503 + Retry-After) follow the same rules
        as :meth:`request`; after a 2xx nothing is retried.
        """
        url, request_headers, payload = self._prepare(operation, path_params, query, body, headers)
        per_attempt = self._attempt_timeout(timeout)
        idle = self._idle_timeout(idle_timeout)

        attempt = 0
        while True:
            try:
                response = self._stream_sender(operation.method, url, request_headers, payload, per_attempt, idle)
            except NETWORK_ERRORS as error:
                self._sleep(self._network_retry_delay(operation, error, attempt))
                attempt += 1
                continue

            if 200 <= response.status < 300:
                self._warn_deprecation(operation, response.headers)
                response.operation_id = operation.id
                return response

            try:
                raw = RawResponse(response.status, response.headers, b"".join(response)[:MAX_ERROR_BODY])
            except HadronboxConnectionError:
                raw = RawResponse(response.status, response.headers, b"")
            finally:
                response.close()
            self._sleep(self._status_retry_delay(operation, raw, attempt))
            attempt += 1

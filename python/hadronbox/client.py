"""hadronbox public API clients (synchronous and asynchronous)."""

from __future__ import annotations

import asyncio
import os
import re
import time
from typing import TYPE_CHECKING, Any, Awaitable, Callable, Optional, Sequence

import httpx

from ._async_transport import (
    AsyncSender,
    AsyncStreamSender,
    AsyncTransport,
    async_httpx_sender,
    async_httpx_stream_sender,
    async_stream_sender_from,
)
from ._generated import AsyncGeneratedResources, GeneratedResources
from ._transport import (
    Sender,
    StreamSender,
    Transport,
    httpx_sender,
    httpx_stream_sender,
    normalize_base_url,
    stream_sender_from,
)
from ._version import __version__
from .errors import HadronboxConfigError

if TYPE_CHECKING:
    from .sandbox import AsyncSandbox, Sandbox

#: Versioned base URL of the public API (the SDK only talks to /v1).
DEFAULT_BASE_URL = "https://api.hadronbox.tr/v1"
DEFAULT_TIMEOUT = 30.0
#: Longest wait (seconds) for the next chunk of a stream body (``sandboxes.stream_output``). The API sends a ``: ping``
#: heartbeat comment every 15 s while the stream is open, so any value above ~30 s only ends a dead connection. 60 s =
#: four missed heartbeats: a dead connection is noticed within a minute.
DEFAULT_STREAM_IDLE_TIMEOUT = 60.0
DEFAULT_MAX_RETRIES = 2
DEFAULT_MAX_RETRY_DELAY = 60.0
#: The server derives the ``sdk-py`` client family from this prefix.
USER_AGENT = f"hadronbox-sdk-py/{__version__}"


def _number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _settings(
    api_key: Optional[str],
    base_url: Optional[str],
    timeout: float,
    max_retries: int,
    max_retry_delay: float,
    user_agent_suffix: Optional[str],
    stream_idle_timeout: Optional[float],
) -> dict[str, Any]:
    key = api_key or os.environ.get("HADRONBOX_API_KEY") or ""
    if not key:
        raise HadronboxConfigError("api_key is required (argument api_key or HADRONBOX_API_KEY)")
    if "\r" in key or "\n" in key:
        raise HadronboxConfigError("api_key must not contain line breaks")
    if isinstance(max_retries, bool) or not isinstance(max_retries, int) or max_retries < 0:
        raise HadronboxConfigError("max_retries must be a non-negative integer")
    if not _number(timeout) or timeout <= 0 or not _number(max_retry_delay) or max_retry_delay < 0:
        raise HadronboxConfigError("timeout must be > 0 and max_retry_delay >= 0")
    if stream_idle_timeout is not None and (not _number(stream_idle_timeout) or stream_idle_timeout <= 0):
        raise HadronboxConfigError("stream_idle_timeout must be > 0 (or None for no limit)")
    if user_agent_suffix is not None and re.search(r"[\x00-\x1f\x7f]", user_agent_suffix):
        raise HadronboxConfigError("user_agent_suffix must not contain control characters (CR, LF, ...)")
    return {
        "api_key": key,
        "base_url": normalize_base_url(base_url or os.environ.get("HADRONBOX_BASE_URL") or DEFAULT_BASE_URL),
        "user_agent": f"{USER_AGENT} {user_agent_suffix}" if user_agent_suffix else USER_AGENT,
        "timeout": float(timeout),
        "max_retries": max_retries,
        "max_retry_delay": float(max_retry_delay),
        "stream_idle_timeout": stream_idle_timeout,
    }


class Hadronbox(GeneratedResources):
    """Synchronous client for the hadronbox public API v1.

    >>> hb = Hadronbox()  # api_key defaults to HADRONBOX_API_KEY
    >>> with hb.create_sandbox(name="web-1") as sbx:   # waits until running, deleted at the end of the block
    ...     print(sbx.exec("uname -a").stdout)

    The generated resources (``hb.sandboxes``, ``hb.ports``, ``hb.snapshots``, ``hb.services`` ...) map one method to
    one endpoint; :meth:`create_sandbox` / :meth:`sandbox` return a :class:`hadronbox.Sandbox` with the helpers.

    Retries: 429 (honouring ``Retry-After``) for every method; 503 + ``Retry-After`` for GET/PUT/DELETE; network
    errors for GET/PUT only (a DELETE that may have gone through is not repeated: the repeat would answer 404). A
    ``Retry-After`` longer than ``max_retry_delay`` seconds is not waited for.

    ``timeout`` (seconds, > 0) bounds each attempt; for stream operations only connect + response headers.
    ``stream_idle_timeout`` (seconds, > 0, or None for no limit; default 60) bounds the wait for each chunk of a stream
    body; the API's 15 s heartbeat keeps a quiet command's stream alive.
    ``http_client`` lets you pass your own ``httpx.Client`` (proxies, custom TLS); the SDK then does not close it.
    ``sender`` / ``stream_sender`` replace the HTTP layer entirely (tests, or ``hadronbox.urllib_sender`` for a
    stdlib-only stack); with only ``sender`` given, stream bodies arrive in one chunk.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        max_retry_delay: float = DEFAULT_MAX_RETRY_DELAY,
        user_agent_suffix: Optional[str] = None,
        http_client: Optional[httpx.Client] = None,
        sender: Optional[Sender] = None,
        sleep: Callable[[float], None] = time.sleep,
        stream_sender: Optional[StreamSender] = None,
        stream_idle_timeout: Optional[float] = DEFAULT_STREAM_IDLE_TIMEOUT,
    ) -> None:
        settings = _settings(api_key, base_url, timeout, max_retries, max_retry_delay, user_agent_suffix, stream_idle_timeout)
        self.base_url: str = settings.pop("base_url")
        self._owned_client: Optional[httpx.Client] = None
        if sender is None:
            client = http_client
            if client is None:
                client = self._owned_client = httpx.Client(follow_redirects=False)
            sender = httpx_sender(client)
            stream_sender = stream_sender or httpx_stream_sender(client)
        elif stream_sender is None:
            stream_sender = stream_sender_from(sender)
        self._transport = Transport(
            base_url=self.base_url, sender=sender, sleep=sleep, stream_sender=stream_sender, **settings
        )
        self._sleep = sleep
        super().__init__(self._transport)

    # -- high-level helpers -------------------------------------------------------------------------------------

    def create_sandbox(
        self,
        name: str,
        *,
        size: Optional[str] = None,
        template_code: Optional[str] = None,
        snapshot_id: Optional[str] = None,
        tools: Optional[Sequence[str]] = None,
        env: Optional[dict[str, str]] = None,
        auto_pause: Optional[bool] = None,
        idle_timeout_minutes: Optional[int] = None,
        sandbox_id: Optional[str] = None,
        wait: bool = True,
        wait_timeout: float = 300.0,
        poll_interval: float = 2.0,
    ) -> "Sandbox":
        """Create a machine; by default wait until it is ``running`` (see :class:`hadronbox.Sandbox`)."""
        from .sandbox import Sandbox

        return Sandbox._create(
            self,
            name,
            size=size,
            template_code=template_code,
            snapshot_id=snapshot_id,
            tools=tools,
            env=env,
            auto_pause=auto_pause,
            idle_timeout_minutes=idle_timeout_minutes,
            sandbox_id=sandbox_id,
            wait=wait,
            wait_timeout=wait_timeout,
            poll_interval=poll_interval,
        )

    def sandbox(self, sandbox_id: str) -> "Sandbox":
        """Handle of an existing machine (fetches it once; raises HadronboxApiError SANDBOX_NOT_FOUND if missing)."""
        from .sandbox import Sandbox

        return Sandbox._connect(self, sandbox_id)

    # -- lifecycle ----------------------------------------------------------------------------------------------

    def close(self) -> None:
        """Close the HTTP connection pool the client created (a client passed as ``http_client`` stays open)."""
        if self._owned_client is not None:
            self._owned_client.close()

    def __enter__(self) -> "Hadronbox":
        return self

    def __exit__(self, *exc_info: object) -> None:
        self.close()


class AsyncHadronbox(AsyncGeneratedResources):
    """Asynchronous client for the hadronbox public API v1 (``httpx.AsyncClient``).

    >>> async with AsyncHadronbox() as hb:
    ...     async with await hb.create_sandbox(name="web-1") as sbx:
    ...         result = await sbx.exec("python3 --version")

    Same options, retries and errors as :class:`Hadronbox`; every resource method is a coroutine and stream operations
    return :class:`hadronbox.AsyncStreamResponse`.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        *,
        base_url: Optional[str] = None,
        timeout: float = DEFAULT_TIMEOUT,
        max_retries: int = DEFAULT_MAX_RETRIES,
        max_retry_delay: float = DEFAULT_MAX_RETRY_DELAY,
        user_agent_suffix: Optional[str] = None,
        http_client: Optional[httpx.AsyncClient] = None,
        sender: Optional[AsyncSender] = None,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
        stream_sender: Optional[AsyncStreamSender] = None,
        stream_idle_timeout: Optional[float] = DEFAULT_STREAM_IDLE_TIMEOUT,
    ) -> None:
        settings = _settings(api_key, base_url, timeout, max_retries, max_retry_delay, user_agent_suffix, stream_idle_timeout)
        self.base_url: str = settings.pop("base_url")
        self._owned_client: Optional[httpx.AsyncClient] = None
        if sender is None:
            client = http_client
            if client is None:
                client = self._owned_client = httpx.AsyncClient(follow_redirects=False)
            sender = async_httpx_sender(client)
            stream_sender = stream_sender or async_httpx_stream_sender(client)
        elif stream_sender is None:
            stream_sender = async_stream_sender_from(sender)
        self._transport = AsyncTransport(
            base_url=self.base_url, sender=sender, sleep=sleep, stream_sender=stream_sender, **settings
        )
        self._sleep = sleep
        super().__init__(self._transport)

    async def create_sandbox(
        self,
        name: str,
        *,
        size: Optional[str] = None,
        template_code: Optional[str] = None,
        snapshot_id: Optional[str] = None,
        tools: Optional[Sequence[str]] = None,
        env: Optional[dict[str, str]] = None,
        auto_pause: Optional[bool] = None,
        idle_timeout_minutes: Optional[int] = None,
        sandbox_id: Optional[str] = None,
        wait: bool = True,
        wait_timeout: float = 300.0,
        poll_interval: float = 2.0,
    ) -> "AsyncSandbox":
        """Create a machine; by default wait until it is ``running`` (see :class:`hadronbox.AsyncSandbox`)."""
        from .sandbox import AsyncSandbox

        return await AsyncSandbox._create(
            self,
            name,
            size=size,
            template_code=template_code,
            snapshot_id=snapshot_id,
            tools=tools,
            env=env,
            auto_pause=auto_pause,
            idle_timeout_minutes=idle_timeout_minutes,
            sandbox_id=sandbox_id,
            wait=wait,
            wait_timeout=wait_timeout,
            poll_interval=poll_interval,
        )

    async def sandbox(self, sandbox_id: str) -> "AsyncSandbox":
        """Handle of an existing machine (fetches it once)."""
        from .sandbox import AsyncSandbox

        return await AsyncSandbox._connect(self, sandbox_id)

    async def aclose(self) -> None:
        """Close the HTTP connection pool the client created (a client passed as ``http_client`` stays open)."""
        if self._owned_client is not None:
            await self._owned_client.aclose()

    async def __aenter__(self) -> "AsyncHadronbox":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        await self.aclose()

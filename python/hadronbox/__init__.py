"""hadronbox - Python SDK for the hadronbox.tr public API v1 (0.x until the API is GA)."""

from ._async_transport import AsyncStreamResponse
from ._generated import *  # noqa: F401,F403 - generated route table, models and resources
from ._generated import __all__ as _generated_all
from ._transport import Operation, RawResponse, StreamResponse, urllib_sender, urllib_stream_sender
from ._version import __version__
from .client import DEFAULT_BASE_URL, DEFAULT_STREAM_IDLE_TIMEOUT, USER_AGENT, AsyncHadronbox, Hadronbox
from .errors import (
    CommandExitError,
    HadronboxApiError,
    HadronboxConfigError,
    HadronboxConnectionError,
    HadronboxError,
    HadronboxRateLimitError,
    HadronboxTimeoutError,
    SandboxStateError,
)
from .sandbox import (
    AsyncSandbox,
    AsyncSandboxDesktop,
    AsyncSandboxFiles,
    AsyncSandboxPorts,
    AsyncSandboxServices,
    CommandResult,
    DesktopScreenshot,
    FileEntry,
    Sandbox,
    SandboxDesktop,
    SandboxFiles,
    SandboxPorts,
    SandboxServices,
)
from .sse import ServerSentEvent, aiter_events, iter_events

__all__ = [
    "DEFAULT_BASE_URL",
    "DEFAULT_STREAM_IDLE_TIMEOUT",
    "USER_AGENT",
    "AsyncHadronbox",
    "AsyncSandbox",
    "AsyncSandboxDesktop",
    "AsyncSandboxFiles",
    "AsyncSandboxPorts",
    "AsyncSandboxServices",
    "AsyncStreamResponse",
    "CommandExitError",
    "CommandResult",
    "DesktopScreenshot",
    "FileEntry",
    "Hadronbox",
    "HadronboxApiError",
    "HadronboxConfigError",
    "HadronboxConnectionError",
    "HadronboxError",
    "HadronboxRateLimitError",
    "HadronboxTimeoutError",
    "Operation",
    "RawResponse",
    "Sandbox",
    "SandboxDesktop",
    "SandboxFiles",
    "SandboxPorts",
    "SandboxServices",
    "SandboxStateError",
    "ServerSentEvent",
    "StreamResponse",
    "__version__",
    "aiter_events",
    "iter_events",
    "urllib_sender",
    "urllib_stream_sender",
    *_generated_all,
]

"""Errors raised by the hadronbox SDK."""

from __future__ import annotations

from typing import Any, Mapping, Optional


class HadronboxError(Exception):
    """Base class of every error the SDK raises."""


class HadronboxConfigError(HadronboxError):
    """Invalid configuration (missing API key, bad base URL) or argument (empty path segment)."""


class HadronboxConnectionError(HadronboxError):
    """The request produced no HTTP answer: network failure, DNS, TLS or timeout."""

    def __init__(self, message: str, operation_id: str) -> None:
        super().__init__(message)
        self.operation_id = operation_id


class HadronboxApiError(HadronboxError):
    """Non-2xx answer, mapped from the public error envelope ``{ statusCode, error, code, message, details? }``.

    ``code`` is the contract (published codes never change; unknown new codes are possible - handle them by
    ``status``). ``message`` is human-readable only.
    """

    def __init__(
        self,
        *,
        status: int,
        operation_id: str,
        message: str,
        code: Optional[str] = None,
        error: Optional[str] = None,
        details: Optional[Mapping[str, Any]] = None,
        retry_after: Optional[float] = None,
        request_id: Optional[str] = None,
        body: Any = None,
    ) -> None:
        super().__init__(f"{operation_id}: {status} {code or ''} {message}".replace("  ", " ").strip())
        self.status = status
        self.operation_id = operation_id
        self.message = message
        self.code = code
        self.error = error
        self.details = details
        #: Seconds from ``Retry-After`` (or ``details.retryAfterSeconds``), if the server sent one.
        self.retry_after = retry_after
        #: ``X-Request-Id`` answer header; quote it to support.
        self.request_id = request_id
        self.body = body


class HadronboxRateLimitError(HadronboxApiError):
    """429 (RATE_LIMITED, SANDBOX_HOST_BUSY, ...) after the SDK's retries were used up or the wait was too long."""


class HadronboxTimeoutError(HadronboxError):
    """A helper waited longer than its timeout: ``Sandbox.wait_until_running``, a snapshot wait or ``exec(timeout=)``."""


class SandboxStateError(HadronboxError):
    """The machine reached a state the helper cannot continue from (``error``, ``stopped``, deleted) while waiting."""

    def __init__(self, message: str, *, sandbox_id: str, status: str, reason: Optional[str] = None) -> None:
        super().__init__(message)
        self.sandbox_id = sandbox_id
        self.status = status
        #: ``statusReason`` / ``pausedReason`` of the machine, when the API gave one.
        self.reason = reason


class CommandExitError(HadronboxError):
    """``exec(check=True)``: the command ended with a non-zero exit code. ``result`` holds its output."""

    def __init__(self, result: Any) -> None:
        super().__init__(f"command exited with code {result.exit_code}")
        self.result = result
        self.exit_code = result.exit_code

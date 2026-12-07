"""High-level helpers over the generated resources: a machine handle with exec, files, ports, services and snapshots.

Nothing here knows an endpoint path: every call goes through the generated resources (or the generated route table for
the output stream), so the helpers follow the OpenAPI contract like the rest of the SDK.
"""

from __future__ import annotations

import asyncio
import base64
import inspect
import os
import shlex
import time
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, Awaitable, BinaryIO, Callable, Dict, List, Optional, Sequence, Union

from ._generated import (
    OPERATIONS,
    DesktopActionResult,
    ExposedPort,
    Machine,
    MachineDetail,
    MachineService,
    MachineServiceLogs,
    Snapshot,
    WriteFile,
)
from .errors import CommandExitError, HadronboxApiError, HadronboxConnectionError, HadronboxTimeoutError, SandboxStateError
from .sse import SSE_DATA_ENCODING_HEADER, SseParser, ServerSentEvent, stream_encoding

if TYPE_CHECKING:
    from .client import AsyncHadronbox, Hadronbox

#: Largest ``timeout`` of one command (the API caps a command at one hour).
MAX_COMMAND_TIMEOUT = 3600.0
#: Extra seconds the SDK waits beyond a command's ``timeout`` so the machine can report the kill first.
COMMAND_TIMEOUT_GRACE = 10.0
#: ``files.write`` sends text up to this many UTF-8 bytes as JSON; anything larger goes through the raw upload.
MAX_JSON_WRITE_BYTES = 1024 * 1024
#: States a machine does not leave on its own while a helper waits for ``running``.
_TERMINAL = frozenset({"error", "stopped"})

OutputCallback = Callable[[str], Any]
FileData = Union[bytes, bytearray, memoryview, str, "os.PathLike[str]", BinaryIO]


@dataclass(frozen=True)
class CommandResult:
    """Outcome of :meth:`Sandbox.exec`. ``exit_code`` is None when the machine reported no numeric code."""

    exit_code: Optional[int]
    stdout: str
    stderr: str
    execution_id: str

    @property
    def ok(self) -> bool:
        return self.exit_code == 0


@dataclass(frozen=True)
class FileEntry:
    """One entry of :meth:`SandboxFiles.list`. ``type``: ``file``, ``dir``, ``symlink`` or ``other``."""

    name: str
    path: str
    type: str
    size: int


_FIND_TYPES = {"f": "file", "d": "dir", "l": "symlink"}


def _create_body(
    name: str,
    *,
    size: Optional[str],
    template_code: Optional[str],
    snapshot_id: Optional[str],
    tools: Optional[Sequence[str]],
    env: Optional[Dict[str, str]],
    auto_pause: Optional[bool],
    idle_timeout_minutes: Optional[int],
    sandbox_id: Optional[str],
) -> Dict[str, Any]:
    body: Dict[str, Any] = {"name": name}
    optional = {
        "size": size,
        "templateCode": template_code,
        "snapshotId": snapshot_id,
        "autoPause": auto_pause,
        "idleTimeoutMinutes": idle_timeout_minutes,
        "sandboxId": sandbox_id,
    }
    body.update({key: value for key, value in optional.items() if value is not None})
    if tools is not None:
        body["tools"] = list(tools)
    if env is not None:
        body["env"] = [{"key": key, "value": value} for key, value in env.items()]
    return body


def _exec_body(command: str, timeout: Optional[float]) -> Dict[str, Any]:
    body: Dict[str, Any] = {"command": command}
    if timeout is not None:
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or not 0 < timeout <= MAX_COMMAND_TIMEOUT:
            raise ValueError(f"timeout must be > 0 and <= {MAX_COMMAND_TIMEOUT:g} seconds")
        body["timeoutMs"] = max(1, int(timeout * 1000))
    return body


def _exit_code(data: str) -> Optional[int]:
    text = data.strip()
    try:
        return int(text)
    except ValueError:
        return None


def _state_error(machine: Any) -> SandboxStateError:
    reason = getattr(machine, "status_reason", None) or getattr(machine, "paused_reason", None)
    return SandboxStateError(
        f"machine {machine.sandbox_id} is {machine.status}" + (f" ({reason})" if reason else ""),
        sandbox_id=machine.sandbox_id,
        status=machine.status,
        reason=reason,
    )


def _list_command(path: str) -> str:
    target = f"./{path}" if path.startswith("-") else path
    return f"find {shlex.quote(target)} -mindepth 1 -maxdepth 1 -printf '%y\\t%s\\t%f\\0'"


def _parse_listing(path: str, stdout: str) -> List[FileEntry]:
    entries = []
    base = path.rstrip("/") or "/"
    for record in stdout.split("\0"):
        if not record:
            continue
        kind, size, name = (record.split("\t", 2) + ["", ""])[:3]
        joined = name if base == "." else f"{base}/{name}" if base != "/" else f"/{name}"
        entries.append(FileEntry(name=name, path=joined, type=_FIND_TYPES.get(kind, "other"), size=int(size or 0)))
    return sorted(entries, key=lambda entry: entry.name)


def _remove_command(path: str, recursive: bool) -> str:
    return f"rm {'-rf' if recursive else '-f'} -- {shlex.quote(path)}"


def _read_local(data: FileData) -> bytes:
    if isinstance(data, (bytes, bytearray, memoryview)):
        return bytes(data)
    if isinstance(data, str):
        return data.encode("utf-8")
    if isinstance(data, os.PathLike):
        with open(data, "rb") as handle:
            return handle.read()
    return data.read()


class _Collector:
    """Accumulates the output events of one execution and calls the callbacks."""

    def __init__(self, execution_id: str) -> None:
        self.execution_id = execution_id
        self.stdout: List[str] = []
        self.stderr: List[str] = []
        self.exit_code: Optional[int] = None
        self.done = False

    def handle(self, event: ServerSentEvent) -> Optional[str]:
        """Records the event; returns the stream (``stdout``/``stderr``) and data for the callback, if any."""
        if event.event == "stdout":
            self.stdout.append(event.data)
        elif event.event == "stderr":
            self.stderr.append(event.data)
        elif event.event == "exit":
            self.exit_code = _exit_code(event.data)
            self.done = True
        elif event.event == "error":
            raise HadronboxConnectionError(
                "sandboxes.streamOutput: the output stream reported an error", "sandboxes.streamOutput"
            )
        return event.event if event.event in ("stdout", "stderr") else None

    def result(self, check: bool) -> CommandResult:
        if not self.done:
            raise HadronboxConnectionError(
                "sandboxes.streamOutput: the output stream ended without an exit status", "sandboxes.streamOutput"
            )
        result = CommandResult(self.exit_code, "".join(self.stdout), "".join(self.stderr), self.execution_id)
        if check and result.exit_code != 0:
            raise CommandExitError(result)
        return result


# ---------------------------------------------------------------------------------------------------------------
# Synchronous
# ---------------------------------------------------------------------------------------------------------------


class Sandbox:
    """A hadronbox machine. Get one with ``Hadronbox.create_sandbox()`` or ``Hadronbox.sandbox(id)``.

    Used as a context manager it deletes the machine when the block ends (``destroy_on_exit=False`` keeps it).
    """

    def __init__(self, client: "Hadronbox", info: Union[Machine, MachineDetail], *, destroy_on_exit: bool = True) -> None:
        self.client = client
        #: Last known state (``Machine`` or ``MachineDetail``); :meth:`refresh` updates it.
        self.info: Any = info
        self.destroy_on_exit = destroy_on_exit
        self.files = SandboxFiles(self)
        self.ports = SandboxPorts(self)
        self.services = SandboxServices(self)
        #: Desktop automation (computer use) of a desktop machine: screenshots and mouse / keyboard actions.
        self.desktop = SandboxDesktop(self)

    @property
    def id(self) -> str:
        return str(self.info.sandbox_id)

    @property
    def status(self) -> str:
        return str(self.info.status)

    def __repr__(self) -> str:
        return f"Sandbox(id={self.id!r}, name={self.info.name!r}, status={self.status!r})"

    @classmethod
    def _create(cls, client: "Hadronbox", name: str, *, wait: bool, wait_timeout: float, poll_interval: float, **fields: Any) -> "Sandbox":
        created = client.sandboxes.create(_create_body(name, **fields)).data
        sandbox = cls(client, created)
        if wait:
            sandbox.wait_until_running(timeout=wait_timeout, poll_interval=poll_interval)
        return sandbox

    @classmethod
    def _connect(cls, client: "Hadronbox", sandbox_id: str) -> "Sandbox":
        return cls(client, client.sandboxes.get(sandbox_id).data, destroy_on_exit=False)

    # -- lifecycle ----------------------------------------------------------------------------------------------

    def refresh(self) -> "Sandbox":
        self.info = self.client.sandboxes.get(self.id).data
        return self

    def wait_until_running(self, *, timeout: float = 300.0, poll_interval: float = 2.0) -> "Sandbox":
        """Poll until the machine is ``running``. Raises SandboxStateError (error/stopped) or HadronboxTimeoutError."""
        deadline = time.monotonic() + timeout
        while True:
            if self.status == "running":
                return self
            if self.status in _TERMINAL:
                raise _state_error(self.info)
            if time.monotonic() >= deadline:
                raise HadronboxTimeoutError(f"machine {self.id} is still {self.status} after {timeout:g} s")
            self.client._sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
            self.refresh()

    def pause(self) -> "Sandbox":
        """Pause (compute stops; the disk stays). :meth:`resume` continues it."""
        self.info = self.client.sandboxes.pause(self.id).data
        return self

    def resume(self) -> "Sandbox":
        """Resume a paused machine."""
        self.info = self.client.sandboxes.resume(self.id).data
        return self

    def stop(self) -> "Sandbox":
        """Stop the machine for good (a stopped machine cannot be resumed; use :meth:`pause` to continue later)."""
        self.info = self.client.sandboxes.stop(self.id).data
        return self

    def destroy(self) -> None:
        """Delete the machine. An already deleted machine (404 SANDBOX_NOT_FOUND) is not an error."""
        try:
            self.info = self.client.sandboxes.destroy(self.id).data
        except HadronboxApiError as error:
            if error.code != "SANDBOX_NOT_FOUND":
                raise

    def __enter__(self) -> "Sandbox":
        return self

    def __exit__(self, *exc_info: object) -> None:
        if self.destroy_on_exit:
            self.destroy()

    # -- commands -----------------------------------------------------------------------------------------------

    def exec(
        self,
        command: str,
        *,
        on_stdout: Optional[OutputCallback] = None,
        on_stderr: Optional[OutputCallback] = None,
        timeout: Optional[float] = None,
        check: bool = False,
        idle_timeout: Optional[float] = None,
    ) -> CommandResult:
        """Run a shell command in ``/workspace`` and wait for it; output is passed to the callbacks as it arrives.

        ``timeout`` (seconds, at most 3600) is sent to the machine, which kills the command when it passes; the SDK
        waits 10 s longer, then cancels the execution and raises HadronboxTimeoutError. Without ``timeout`` the command
        may run until the API's own limit. ``check=True`` raises CommandExitError for a non-zero exit code. stdin is
        not connected.
        """
        started = self.client.sandboxes.exec(self.id, _exec_body(command, timeout)).data
        deadline = None if timeout is None else time.monotonic() + timeout + COMMAND_TIMEOUT_GRACE
        collector = _Collector(started.execution_id)
        stream = self.client._transport.stream(
            OPERATIONS["sandboxes.streamOutput"],
            path_params={"id": self.id, "executionId": started.execution_id},
            query={},
            body=None,
            idle_timeout=idle_timeout,
            headers={SSE_DATA_ENCODING_HEADER: "json"},
        )
        with stream:
            parser = SseParser(stream_encoding(stream.headers))
            for line in stream.iter_lines():
                event = parser.feed(line)
                if event is not None:
                    kind = collector.handle(event)
                    callback = on_stdout if kind == "stdout" else on_stderr if kind == "stderr" else None
                    if callback is not None:
                        callback(event.data)
                    if collector.done:
                        break
                # Checked on every line, the 15 s heartbeat included, so a quiet command is noticed too.
                if deadline is not None and time.monotonic() > deadline:
                    self._cancel(started.execution_id)
                    raise HadronboxTimeoutError(f"command did not finish within {timeout:g} s (execution cancelled)")
            else:
                last = parser.flush()
                if last is not None:
                    collector.handle(last)
        return collector.result(check)

    def _cancel(self, execution_id: str) -> None:
        try:
            self.client.sandboxes.cancel_execution(self.id, execution_id, timeout=10)
        except Exception:  # best effort: the machine-side timeout still ends the command
            pass

    # -- snapshots ----------------------------------------------------------------------------------------------

    def snapshot(self, name: str, *, wait: bool = True, timeout: float = 900.0, poll_interval: float = 5.0) -> Snapshot:
        """Take a snapshot (the whole disk). With ``wait`` poll until it is ``ready`` (``failed`` raises)."""
        snapshot = self.client.snapshots.create({"sandboxId": self.id, "name": name}).data
        if not wait:
            return snapshot
        deadline = time.monotonic() + timeout
        while snapshot.status != "ready":
            if snapshot.status == "failed":
                raise SandboxStateError(
                    f"snapshot {snapshot.snapshot_id} failed" + (f" ({snapshot.status_reason})" if snapshot.status_reason else ""),
                    sandbox_id=self.id,
                    status="failed",
                    reason=snapshot.status_reason,
                )
            if time.monotonic() >= deadline:
                raise HadronboxTimeoutError(f"snapshot {snapshot.snapshot_id} is still {snapshot.status} after {timeout:g} s")
            self.client._sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
            snapshot = _find_snapshot(self.client.snapshots.list(search=name, limit=100).data, snapshot, self.id)
        return snapshot

    def preview_url(self, port: int, *, label: Optional[str] = None) -> str:
        """URL of the machine's preview port (exposed first if it is not yet). Preview links are private."""
        return self.ports.get_or_expose(port, label=label).url


def _find_snapshot(items: Sequence[Snapshot], previous: Snapshot, sandbox_id: str) -> Snapshot:
    for item in items:
        if item.snapshot_id == previous.snapshot_id:
            return item
    raise SandboxStateError(f"snapshot {previous.snapshot_id} is gone", sandbox_id=sandbox_id, status="deleted")


class SandboxFiles:
    """File helpers of a machine. Paths are relative to ``/workspace`` (the API does not allow leaving it)."""

    def __init__(self, sandbox: Sandbox) -> None:
        self._sandbox = sandbox

    def read(self, path: str) -> str:
        """A UTF-8 text file."""
        return self._sandbox.client.sandboxes.read_file(self._sandbox.id, path=path).data.content

    def read_bytes(self, path: str) -> bytes:
        """Any file as bytes (up to 100 MiB)."""
        return self._sandbox.client.sandboxes.download_file(self._sandbox.id, path=path)

    def write(self, path: str, content: Union[str, bytes]) -> WriteFile:
        """Create or replace a file (parent directories are created). Text up to 1 MiB goes as JSON, else raw upload."""
        if isinstance(content, str) and len(content.encode("utf-8")) <= MAX_JSON_WRITE_BYTES:
            return self._sandbox.client.sandboxes.write_file(self._sandbox.id, {"content": content}, path=path).data
        return self.upload(path, content)

    def upload(self, path: str, data: FileData) -> WriteFile:
        """Upload bytes, a local file path or a binary file object (up to 100 MiB; replaces the file atomically)."""
        return self._sandbox.client.sandboxes.upload_file(self._sandbox.id, _read_local(data), path=path).data

    def download(self, path: str, destination: Optional["os.PathLike[str] | str"] = None) -> bytes:
        """The file's bytes; also written to ``destination`` when given."""
        data = self.read_bytes(path)
        if destination is not None:
            with open(destination, "wb") as handle:
                handle.write(data)
        return data

    def list(self, path: str = ".") -> List[FileEntry]:
        """Entries of a directory (runs ``find`` in the machine; the API has no listing endpoint)."""
        result = self._sandbox.exec(_list_command(path), timeout=60, check=True)
        return _parse_listing(path, result.stdout)

    def remove(self, path: str, *, recursive: bool = False) -> None:
        """Delete a file (``recursive=True``: a directory tree). Runs ``rm`` in the machine; a missing path is fine."""
        self._sandbox.exec(_remove_command(path, recursive), timeout=120, check=True)


class SandboxPorts:
    """Preview ports of a machine (``https://<port>-<random>.hbox.tr``, private access)."""

    def __init__(self, sandbox: Sandbox) -> None:
        self._sandbox = sandbox

    def list(self) -> List[ExposedPort]:
        return list(self._sandbox.client.ports.list(self._sandbox.id).data)

    def expose(self, port: int, *, label: Optional[str] = None, auto_wake: Optional[bool] = None) -> ExposedPort:
        body: Dict[str, Any] = {"port": port}
        if label is not None:
            body["label"] = label
        if auto_wake is not None:
            body["autoWake"] = auto_wake
        return self._sandbox.client.ports.expose(self._sandbox.id, body).data

    def get_or_expose(self, port: int, *, label: Optional[str] = None) -> ExposedPort:
        for exposed in self.list():
            if exposed.port == port:
                return exposed
        return self.expose(port, label=label)

    def remove(self, port_id: str) -> None:
        self._sandbox.client.ports.remove(self._sandbox.id, port_id)


class SandboxServices:
    """Background services of a machine (supervised commands that keep running and restart on exit)."""

    def __init__(self, sandbox: Sandbox) -> None:
        self._sandbox = sandbox

    def list(self) -> List[MachineService]:
        return list(self._sandbox.client.services.list(self._sandbox.id).data)

    def create(
        self, name: str, command: str, *, cwd: Optional[str] = None, restart: Optional[str] = None, enabled: Optional[bool] = None
    ) -> MachineService:
        body: Dict[str, Any] = {"name": name, "command": command}
        body.update({k: v for k, v in {"cwd": cwd, "restart": restart, "enabled": enabled}.items() if v is not None})
        return self._sandbox.client.services.create(self._sandbox.id, body).data

    def start(self, name: str) -> MachineService:
        return self._sandbox.client.services.start(self._sandbox.id, name).data

    def stop(self, name: str) -> MachineService:
        return self._sandbox.client.services.stop(self._sandbox.id, name).data

    def restart(self, name: str) -> MachineService:
        return self._sandbox.client.services.restart(self._sandbox.id, name).data

    def logs(self, name: str, *, tail: Optional[int] = None) -> MachineServiceLogs:
        return self._sandbox.client.services.logs(self._sandbox.id, name, tail=tail).data

    def delete(self, name: str) -> None:
        self._sandbox.client.services.delete(self._sandbox.id, name)


_PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"


@dataclass(frozen=True)
class DesktopScreenshot:
    """A desktop screenshot: the PNG bytes and the image size (read from the PNG header)."""

    data: bytes
    width: int
    height: int

    def base64(self) -> str:
        """The PNG as base64 (e.g. for an ``image`` content block of a model request)."""
        return base64.b64encode(self.data).decode("ascii")


def png_size(data: bytes) -> "tuple[int, int]":
    """``(width, height)`` from the PNG IHDR chunk; ``ValueError`` when the bytes are not a PNG."""
    if len(data) < 24 or not data.startswith(_PNG_SIGNATURE):
        raise ValueError("screenshot is not a PNG image")
    return int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")


def _screenshot(data: bytes) -> DesktopScreenshot:
    width, height = png_size(data)
    return DesktopScreenshot(data=data, width=width, height=height)


def _position(x: Optional[int], y: Optional[int]) -> Dict[str, Any]:
    if x is None and y is None:
        return {}
    if x is None or y is None:
        raise ValueError("give both x and y, or neither")
    return {"x": x, "y": y}


def _click_action(button: str, clicks: int) -> str:
    if button == "right":
        return "right_click"
    if button == "middle":
        return "middle_click"
    return {1: "click", 2: "double_click", 3: "triple_click"}[clicks]


def _scroll_body(direction: str, amount: Optional[int], x: Optional[int], y: Optional[int]) -> Dict[str, Any]:
    body: Dict[str, Any] = {"action": "scroll", "direction": direction, **_position(x, y)}
    if amount is not None:
        body["amount"] = amount
    return body


class SandboxDesktop:
    """Desktop automation of a desktop machine (computer use), compatible with Anthropic's computer-use actions.

    Coordinates are full-size screen pixels (1280x800 on the default desktop); with ``scale`` < 100 the screenshot is
    smaller, so multiply its coordinates by 100 / scale. Needs a running desktop machine; errors:
    DESKTOP_NOT_AVAILABLE, DESKTOP_AUTOMATION_UNSUPPORTED (recreate the machine), DESKTOP_AUTOMATION_DISABLED.
    """

    def __init__(self, sandbox: Sandbox) -> None:
        self._sandbox = sandbox

    def screenshot(self, *, scale: Optional[int] = None) -> DesktopScreenshot:
        """PNG of the screen; ``scale`` 10-100 (percent) downsizes it. Never stored or logged by the API."""
        return _screenshot(self._sandbox.client.desktop.screenshot(self._sandbox.id, scale=scale))

    def action(self, action: str, **fields: Any) -> DesktopActionResult:
        """One raw action: ``action("click", x=10, y=20)``, ``action("type", text="hi")``, ``action("key", keys="Return")``."""
        body = {"action": action, **{k: v for k, v in fields.items() if v is not None}}
        return self._sandbox.client.desktop.action(self._sandbox.id, body).data

    def click(self, x: Optional[int] = None, y: Optional[int] = None, *, button: str = "left", clicks: int = 1) -> DesktopActionResult:
        return self.action(_click_action(button, clicks), **_position(x, y))

    def double_click(self, x: Optional[int] = None, y: Optional[int] = None) -> DesktopActionResult:
        return self.click(x, y, clicks=2)

    def move(self, x: int, y: int) -> DesktopActionResult:
        return self.action("move", x=x, y=y)

    def drag(self, start: "tuple[int, int]", end: "tuple[int, int]") -> DesktopActionResult:
        return self.action("drag", startX=start[0], startY=start[1], x=end[0], y=end[1])

    def type(self, text: str) -> DesktopActionResult:
        """Types text (up to 1000 characters; printable characters, newline and tab)."""
        return self.action("type", text=text)

    def key(self, keys: str) -> DesktopActionResult:
        """X keysym combo(s): ``Return``, ``ctrl+l``, ``ctrl+a BackSpace``."""
        return self.action("key", keys=keys)

    def scroll(self, direction: str = "down", *, amount: Optional[int] = None, x: Optional[int] = None, y: Optional[int] = None) -> DesktopActionResult:
        return self.action(**_scroll_body(direction, amount, x, y))

    def cursor_position(self) -> "tuple[int, int]":
        result = self.action("cursor_position")
        if result.cursor is None:
            raise ValueError("the API returned no cursor position")
        return result.cursor.x, result.cursor.y

    def wait(self, duration_ms: int) -> DesktopActionResult:
        """Waits on the API side (at most 10 000 ms)."""
        return self.action("wait", durationMs=duration_ms)


# ---------------------------------------------------------------------------------------------------------------
# Asynchronous
# ---------------------------------------------------------------------------------------------------------------


async def _call(callback: Optional[Callable[[str], Any]], data: str) -> None:
    if callback is None:
        return
    outcome = callback(data)
    if inspect.isawaitable(outcome):
        await outcome


class AsyncSandbox:
    """Asynchronous form of :class:`Sandbox` (``AsyncHadronbox.create_sandbox()`` / ``AsyncHadronbox.sandbox(id)``).

    ``async with`` deletes the machine when the block ends (``destroy_on_exit=False`` keeps it). Output callbacks may
    be plain functions or coroutines.
    """

    def __init__(self, client: "AsyncHadronbox", info: Union[Machine, MachineDetail], *, destroy_on_exit: bool = True) -> None:
        self.client = client
        self.info: Any = info
        self.destroy_on_exit = destroy_on_exit
        self.files = AsyncSandboxFiles(self)
        self.ports = AsyncSandboxPorts(self)
        self.services = AsyncSandboxServices(self)
        self.desktop = AsyncSandboxDesktop(self)

    @property
    def id(self) -> str:
        return str(self.info.sandbox_id)

    @property
    def status(self) -> str:
        return str(self.info.status)

    def __repr__(self) -> str:
        return f"AsyncSandbox(id={self.id!r}, name={self.info.name!r}, status={self.status!r})"

    @classmethod
    async def _create(
        cls, client: "AsyncHadronbox", name: str, *, wait: bool, wait_timeout: float, poll_interval: float, **fields: Any
    ) -> "AsyncSandbox":
        created = (await client.sandboxes.create(_create_body(name, **fields))).data
        sandbox = cls(client, created)
        if wait:
            await sandbox.wait_until_running(timeout=wait_timeout, poll_interval=poll_interval)
        return sandbox

    @classmethod
    async def _connect(cls, client: "AsyncHadronbox", sandbox_id: str) -> "AsyncSandbox":
        return cls(client, (await client.sandboxes.get(sandbox_id)).data, destroy_on_exit=False)

    async def refresh(self) -> "AsyncSandbox":
        self.info = (await self.client.sandboxes.get(self.id)).data
        return self

    async def wait_until_running(self, *, timeout: float = 300.0, poll_interval: float = 2.0) -> "AsyncSandbox":
        deadline = time.monotonic() + timeout
        while True:
            if self.status == "running":
                return self
            if self.status in _TERMINAL:
                raise _state_error(self.info)
            if time.monotonic() >= deadline:
                raise HadronboxTimeoutError(f"machine {self.id} is still {self.status} after {timeout:g} s")
            await self.client._sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
            await self.refresh()

    async def pause(self) -> "AsyncSandbox":
        self.info = (await self.client.sandboxes.pause(self.id)).data
        return self

    async def resume(self) -> "AsyncSandbox":
        self.info = (await self.client.sandboxes.resume(self.id)).data
        return self

    async def stop(self) -> "AsyncSandbox":
        self.info = (await self.client.sandboxes.stop(self.id)).data
        return self

    async def destroy(self) -> None:
        try:
            self.info = (await self.client.sandboxes.destroy(self.id)).data
        except HadronboxApiError as error:
            if error.code != "SANDBOX_NOT_FOUND":
                raise

    async def __aenter__(self) -> "AsyncSandbox":
        return self

    async def __aexit__(self, *exc_info: object) -> None:
        if self.destroy_on_exit:
            await self.destroy()

    async def exec(
        self,
        command: str,
        *,
        on_stdout: Optional[Callable[[str], Union[Any, Awaitable[Any]]]] = None,
        on_stderr: Optional[Callable[[str], Union[Any, Awaitable[Any]]]] = None,
        timeout: Optional[float] = None,
        check: bool = False,
        idle_timeout: Optional[float] = None,
    ) -> CommandResult:
        """Same as :meth:`Sandbox.exec`; the timeout is enforced with ``asyncio.wait_for``."""
        started = (await self.client.sandboxes.exec(self.id, _exec_body(command, timeout))).data
        collector = _Collector(started.execution_id)

        async def consume() -> None:
            stream = await self.client._transport.stream(
                OPERATIONS["sandboxes.streamOutput"],
                path_params={"id": self.id, "executionId": started.execution_id},
                query={},
                body=None,
                idle_timeout=idle_timeout,
                headers={SSE_DATA_ENCODING_HEADER: "json"},
            )
            async with stream:
                parser = SseParser(stream_encoding(stream.headers))
                async for line in stream.aiter_lines():
                    event = parser.feed(line)
                    if event is None:
                        continue
                    kind = collector.handle(event)
                    await _call(on_stdout if kind == "stdout" else on_stderr if kind == "stderr" else None, event.data)
                    if collector.done:
                        return
                last = parser.flush()
                if last is not None:
                    collector.handle(last)

        if timeout is None:
            await consume()
        else:
            try:
                await asyncio.wait_for(consume(), timeout + COMMAND_TIMEOUT_GRACE)
            except asyncio.TimeoutError:
                await self._cancel(started.execution_id)
                raise HadronboxTimeoutError(f"command did not finish within {timeout:g} s (execution cancelled)") from None
        return collector.result(check)

    async def _cancel(self, execution_id: str) -> None:
        try:
            await self.client.sandboxes.cancel_execution(self.id, execution_id, timeout=10)
        except Exception:  # best effort
            pass

    async def snapshot(self, name: str, *, wait: bool = True, timeout: float = 900.0, poll_interval: float = 5.0) -> Snapshot:
        snapshot = (await self.client.snapshots.create({"sandboxId": self.id, "name": name})).data
        if not wait:
            return snapshot
        deadline = time.monotonic() + timeout
        while snapshot.status != "ready":
            if snapshot.status == "failed":
                raise SandboxStateError(
                    f"snapshot {snapshot.snapshot_id} failed" + (f" ({snapshot.status_reason})" if snapshot.status_reason else ""),
                    sandbox_id=self.id,
                    status="failed",
                    reason=snapshot.status_reason,
                )
            if time.monotonic() >= deadline:
                raise HadronboxTimeoutError(f"snapshot {snapshot.snapshot_id} is still {snapshot.status} after {timeout:g} s")
            await self.client._sleep(min(poll_interval, max(0.0, deadline - time.monotonic())))
            snapshot = _find_snapshot((await self.client.snapshots.list(search=name, limit=100)).data, snapshot, self.id)
        return snapshot

    async def preview_url(self, port: int, *, label: Optional[str] = None) -> str:
        return (await self.ports.get_or_expose(port, label=label)).url


class AsyncSandboxFiles:
    """Asynchronous form of :class:`SandboxFiles`."""

    def __init__(self, sandbox: AsyncSandbox) -> None:
        self._sandbox = sandbox

    async def read(self, path: str) -> str:
        return (await self._sandbox.client.sandboxes.read_file(self._sandbox.id, path=path)).data.content

    async def read_bytes(self, path: str) -> bytes:
        return await self._sandbox.client.sandboxes.download_file(self._sandbox.id, path=path)

    async def write(self, path: str, content: Union[str, bytes]) -> WriteFile:
        if isinstance(content, str) and len(content.encode("utf-8")) <= MAX_JSON_WRITE_BYTES:
            return (await self._sandbox.client.sandboxes.write_file(self._sandbox.id, {"content": content}, path=path)).data
        return await self.upload(path, content)

    async def upload(self, path: str, data: FileData) -> WriteFile:
        return (await self._sandbox.client.sandboxes.upload_file(self._sandbox.id, _read_local(data), path=path)).data

    async def download(self, path: str, destination: Optional["os.PathLike[str] | str"] = None) -> bytes:
        data = await self.read_bytes(path)
        if destination is not None:
            with open(destination, "wb") as handle:
                handle.write(data)
        return data

    async def list(self, path: str = ".") -> List[FileEntry]:
        result = await self._sandbox.exec(_list_command(path), timeout=60, check=True)
        return _parse_listing(path, result.stdout)

    async def remove(self, path: str, *, recursive: bool = False) -> None:
        await self._sandbox.exec(_remove_command(path, recursive), timeout=120, check=True)


class AsyncSandboxPorts:
    """Asynchronous form of :class:`SandboxPorts`."""

    def __init__(self, sandbox: AsyncSandbox) -> None:
        self._sandbox = sandbox

    async def list(self) -> List[ExposedPort]:
        return list((await self._sandbox.client.ports.list(self._sandbox.id)).data)

    async def expose(self, port: int, *, label: Optional[str] = None, auto_wake: Optional[bool] = None) -> ExposedPort:
        body: Dict[str, Any] = {"port": port}
        if label is not None:
            body["label"] = label
        if auto_wake is not None:
            body["autoWake"] = auto_wake
        return (await self._sandbox.client.ports.expose(self._sandbox.id, body)).data

    async def get_or_expose(self, port: int, *, label: Optional[str] = None) -> ExposedPort:
        for exposed in await self.list():
            if exposed.port == port:
                return exposed
        return await self.expose(port, label=label)

    async def remove(self, port_id: str) -> None:
        await self._sandbox.client.ports.remove(self._sandbox.id, port_id)


class AsyncSandboxServices:
    """Asynchronous form of :class:`SandboxServices`."""

    def __init__(self, sandbox: AsyncSandbox) -> None:
        self._sandbox = sandbox

    async def list(self) -> List[MachineService]:
        return list((await self._sandbox.client.services.list(self._sandbox.id)).data)

    async def create(
        self, name: str, command: str, *, cwd: Optional[str] = None, restart: Optional[str] = None, enabled: Optional[bool] = None
    ) -> MachineService:
        body: Dict[str, Any] = {"name": name, "command": command}
        body.update({k: v for k, v in {"cwd": cwd, "restart": restart, "enabled": enabled}.items() if v is not None})
        return (await self._sandbox.client.services.create(self._sandbox.id, body)).data

    async def start(self, name: str) -> MachineService:
        return (await self._sandbox.client.services.start(self._sandbox.id, name)).data

    async def stop(self, name: str) -> MachineService:
        return (await self._sandbox.client.services.stop(self._sandbox.id, name)).data

    async def restart(self, name: str) -> MachineService:
        return (await self._sandbox.client.services.restart(self._sandbox.id, name)).data

    async def logs(self, name: str, *, tail: Optional[int] = None) -> MachineServiceLogs:
        return (await self._sandbox.client.services.logs(self._sandbox.id, name, tail=tail)).data

    async def delete(self, name: str) -> None:
        await self._sandbox.client.services.delete(self._sandbox.id, name)


class AsyncSandboxDesktop:
    """Asynchronous form of :class:`SandboxDesktop`."""

    def __init__(self, sandbox: AsyncSandbox) -> None:
        self._sandbox = sandbox

    async def screenshot(self, *, scale: Optional[int] = None) -> DesktopScreenshot:
        return _screenshot(await self._sandbox.client.desktop.screenshot(self._sandbox.id, scale=scale))

    async def action(self, action: str, **fields: Any) -> DesktopActionResult:
        body = {"action": action, **{k: v for k, v in fields.items() if v is not None}}
        return (await self._sandbox.client.desktop.action(self._sandbox.id, body)).data

    async def click(self, x: Optional[int] = None, y: Optional[int] = None, *, button: str = "left", clicks: int = 1) -> DesktopActionResult:
        return await self.action(_click_action(button, clicks), **_position(x, y))

    async def double_click(self, x: Optional[int] = None, y: Optional[int] = None) -> DesktopActionResult:
        return await self.click(x, y, clicks=2)

    async def move(self, x: int, y: int) -> DesktopActionResult:
        return await self.action("move", x=x, y=y)

    async def drag(self, start: "tuple[int, int]", end: "tuple[int, int]") -> DesktopActionResult:
        return await self.action("drag", startX=start[0], startY=start[1], x=end[0], y=end[1])

    async def type(self, text: str) -> DesktopActionResult:
        return await self.action("type", text=text)

    async def key(self, keys: str) -> DesktopActionResult:
        return await self.action("key", keys=keys)

    async def scroll(self, direction: str = "down", *, amount: Optional[int] = None, x: Optional[int] = None, y: Optional[int] = None) -> DesktopActionResult:
        return await self.action(**_scroll_body(direction, amount, x, y))

    async def cursor_position(self) -> "tuple[int, int]":
        result = await self.action("cursor_position")
        if result.cursor is None:
            raise ValueError("the API returned no cursor position")
        return result.cursor.x, result.cursor.y

    async def wait(self, duration_ms: int) -> DesktopActionResult:
        return await self.action("wait", durationMs=duration_ms)

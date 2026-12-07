"""AsyncHadronbox / AsyncSandbox: same behaviour as the synchronous client (fake API over httpx.MockTransport, plus a
loopback HTTP server for real incremental streaming). No pytest plugin: each test drives its own event loop."""

from __future__ import annotations

import asyncio
import http.server
import json
import threading
import time
from typing import Any, Awaitable, Callable, List

import httpx
import pytest

from hadronbox import (
    AsyncHadronbox,
    AsyncSandbox,
    AsyncStreamResponse,
    CommandExitError,
    HadronboxApiError,
    HadronboxConfigError,
    HadronboxConnectionError,
    HadronboxRateLimitError,
    HadronboxTimeoutError,
    SandboxStateError,
)

from .fake_api import FakeApi


def run(factory: Callable[[], Awaitable[Any]]) -> Any:
    return asyncio.run(factory())


def client_for(api: FakeApi, **kwargs: Any) -> AsyncHadronbox:
    sleeps: List[float] = kwargs.pop("sleeps", [])

    async def sleep(seconds: float) -> None:
        sleeps.append(seconds)

    return AsyncHadronbox(
        "hb_live_fake", http_client=httpx.AsyncClient(transport=api.transport()), sleep=sleep, **kwargs
    )


def test_requires_an_api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("HADRONBOX_API_KEY", raising=False)
    with pytest.raises(HadronboxConfigError):
        AsyncHadronbox()


def test_create_exec_files_and_destroy() -> None:
    api = FakeApi(polls_until_running=2)
    api.commands["pytest -q"] = [("stdout", "3 passed\n"), (":",), ("stderr", "warn\n"), ("exit", "0")]
    seen: List[str] = []

    async def on_stdout(data: str) -> None:  # coroutine callback
        seen.append(data)

    async def scenario() -> None:
        async with client_for(api) as hb:
            async with await hb.create_sandbox("web-1", tools=["python"]) as sbx:
                assert isinstance(sbx, AsyncSandbox)
                assert sbx.status == "running"
                result = await sbx.exec("pytest -q", on_stdout=on_stdout, on_stderr=seen.append, timeout=60)
                assert (result.exit_code, result.stdout, result.stderr) == (0, "3 passed\n", "warn\n")
                await sbx.files.write("a.txt", "selam")
                assert await sbx.files.read("a.txt") == "selam"
                await sbx.files.write("b.bin", b"\x01")
                assert await sbx.files.read_bytes("b.bin") == b"\x01"
                assert [e.name for e in await sbx.files.list()] == ["a.txt", "link", "src"]
                await sbx.files.remove("a.txt")
                assert (await sbx.preview_url(8080)).startswith("https://8080-")
                assert (await sbx.pause()).status == "paused"
                assert (await sbx.resume()).status == "running"

    run(scenario)
    assert seen == ["3 passed\n", "warn\n"]
    assert "POST /v1/sandboxes/sbx_1/destroy" in api.paths()


def test_wait_errors_and_connect() -> None:
    api = FakeApi(polls_until_running=1)

    async def scenario() -> None:
        async with client_for(api) as hb:
            api.final_status = "error"
            with pytest.raises(SandboxStateError):
                await hb.create_sandbox("bad")
            api.final_status = "running"
            api.polls_until_running = 10**6
            sbx = await hb.create_sandbox("slow", wait=False)
            with pytest.raises(HadronboxTimeoutError):
                await sbx.wait_until_running(timeout=0)
            again = await hb.sandbox(sbx.id)
            assert again.destroy_on_exit is False
            with pytest.raises(HadronboxApiError) as caught:
                await hb.sandbox("nope")
            assert caught.value.code == "SANDBOX_NOT_FOUND"

    run(scenario)


def test_exec_check_and_timeout_cancel() -> None:
    api = FakeApi()
    api.commands["false"] = [("exit", "2")]

    async def scenario() -> None:
        async with client_for(api) as hb:
            sbx = await hb.create_sandbox("web-1")
            with pytest.raises(CommandExitError):
                await sbx.exec("false", check=True)

            def slow_output(command: str) -> None:
                if command == "hang":
                    time.sleep(0)  # the async timeout below does the work

            api.output_hook = slow_output
            original = sbx.client._transport.stream

            async def hanging_stream(*args: Any, **kwargs: Any) -> AsyncStreamResponse:
                await asyncio.sleep(3600)
                return await original(*args, **kwargs)

            sbx.client._transport.stream = hanging_stream  # type: ignore[method-assign]
            import hadronbox.sandbox as module

            grace = module.COMMAND_TIMEOUT_GRACE
            module.COMMAND_TIMEOUT_GRACE = 0.0
            try:
                with pytest.raises(HadronboxTimeoutError):
                    await sbx.exec("hang", timeout=0.05)
            finally:
                module.COMMAND_TIMEOUT_GRACE = grace
            assert api.cancelled == ["exe_2"]

    run(scenario)


def test_snapshot_and_services() -> None:
    api = FakeApi()

    async def scenario() -> None:
        async with client_for(api) as hb:
            sbx = await hb.create_sandbox("web-1")
            assert (await sbx.snapshot("golden", poll_interval=0.1)).status == "ready"
            await sbx.services.create("api", "node server.js")
            assert (await sbx.services.stop("api")).enabled is False
            assert "listening" in (await sbx.services.logs("api")).output
            await sbx.services.delete("api")
            assert await sbx.services.list() == []

    run(scenario)


def test_retries_429_then_raises_rate_limit_error() -> None:
    attempts: List[int] = []

    def handler(request: httpx.Request) -> httpx.Response:
        attempts.append(1)
        return httpx.Response(429, json={"code": "RATE_LIMITED", "message": "slow down"}, headers={"retry-after": "2"})

    sleeps: List[float] = []

    async def sleep(seconds: float) -> None:
        sleeps.append(seconds)

    async def scenario() -> None:
        async with AsyncHadronbox(
            "k", http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)), sleep=sleep
        ) as hb:
            with pytest.raises(HadronboxRateLimitError) as caught:
                await hb.me.get()
            assert caught.value.retry_after == 2.0

    run(scenario)
    assert len(attempts) == 3
    assert sleeps == [2.0, 2.0]


def test_network_errors_follow_the_retry_rules() -> None:
    calls: List[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request.method)
        raise httpx.ConnectError("refused", request=request)

    async def no_sleep(_seconds: float) -> None:
        return None

    async def scenario() -> None:
        async with AsyncHadronbox(
            "k", http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler)), sleep=no_sleep
        ) as hb:
            with pytest.raises(HadronboxConnectionError):
                await hb.sandboxes.get("sbx_1")  # GET: retried twice
            with pytest.raises(HadronboxConnectionError):
                await hb.sandboxes.destroy("sbx_1")  # POST: never repeated

    run(scenario)
    assert calls == ["GET", "GET", "GET", "POST"]


class _SlowSse(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    gate = threading.Event()

    def do_GET(self) -> None:  # noqa: N802
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        try:
            self._chunk(b"event: stdout\ndata: one\n\n")
            if self.path.startswith("/v1/stall"):
                time.sleep(2)
            else:
                type(self).gate.wait(5)
                self._chunk(b"event: exit\ndata: 0\n\n")
            self.wfile.write(b"0\r\n\r\n")
        except (BrokenPipeError, ConnectionResetError):
            return

    def _chunk(self, data: bytes) -> None:
        self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
        self.wfile.flush()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return


@pytest.fixture(scope="module")
def sse_server():  # type: ignore[no-untyped-def]
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _SlowSse)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_address[1]}/v1"
    server.shutdown()
    server.server_close()


def test_async_stream_is_incremental_and_has_an_idle_timeout(sse_server: str) -> None:
    _SlowSse.gate.clear()

    async def scenario() -> None:
        async with AsyncHadronbox("k", base_url=f"{sse_server}/fast", timeout=0.5) as hb:
            stream = await hb.sandboxes.stream_output("sbx_1", "exe_1")
            async with stream:
                lines = stream.aiter_lines()
                assert await lines.__anext__() == "event: stdout"  # before the server sends the rest
                _SlowSse.gate.set()
                rest = [line async for line in lines]
            assert "data: 0" in rest
            assert stream.closed
        async with AsyncHadronbox("k", base_url=f"{sse_server}/stall", timeout=5) as hb:
            stream = await hb.sandboxes.stream_output("sbx_1", "exe_1", idle_timeout=0.3)
            chunks = stream.__aiter__()
            assert b"data: one" in await chunks.__anext__()
            with pytest.raises(HadronboxConnectionError, match="idle timeout"):
                await chunks.__anext__()

    run(scenario)


def test_extra_headers_are_validated() -> None:
    async def scenario() -> None:
        api = FakeApi()
        async with client_for(api) as hb:
            from hadronbox import OPERATIONS

            for bad in ({"Authorization": "x"}, {"X-Ok": "a\r\nb"}, {"bad header": "x"}):
                with pytest.raises(HadronboxConfigError):
                    await hb._transport.request(
                        OPERATIONS["me.get"], path_params={}, query={}, body=None, headers=bad
                    )

    run(scenario)


def test_async_deprecation_warning_once() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json={"data": {}, "meta": {}}, headers={"deprecation": "true", "sunset": "x"})

    async def scenario() -> None:
        async with AsyncHadronbox("k", http_client=httpx.AsyncClient(transport=httpx.MockTransport(handler))) as hb:
            with pytest.warns(DeprecationWarning, match="me.get"):
                await hb.me.get()
            await hb.me.get()  # second call: no new warning (filterwarnings=error would fail the test)

    run(scenario)
    assert json.dumps({}) == "{}"

"""Client behaviour: auth, base URL, request building, model parsing, error mapping, retries, deprecation (no network
except loopback HTTP servers for the httpx and urllib senders)."""

from __future__ import annotations

import http.client
import inspect
import http.server
import json
import os
import threading
import time
import unittest
import warnings
from email.utils import formatdate
from typing import Any, Optional
from unittest import mock

from hadronbox import (
    DEFAULT_BASE_URL,
    DEFAULT_STREAM_IDLE_TIMEOUT,
    USER_AGENT,
    CreateSandboxDto,
    Hadronbox,
    HadronboxApiError,
    HadronboxConfigError,
    HadronboxConnectionError,
    HadronboxRateLimitError,
    RawResponse,
    SandboxEnvVarDto,
    StreamResponse,
    UsageSummary,
    __version__,
)
from hadronbox._model import from_list, from_obj, to_json
from hadronbox._transport import build_query, normalize_base_url, parse_retry_after, urllib_sender, urllib_stream_sender

from .spec_mock import SpecMock, find_spec, load_spec

SPEC = load_spec() if find_spec() is not None else None


def error_response(status: int, code: Optional[str] = None, headers: Optional[dict[str, str]] = None, **extra: Any) -> RawResponse:
    body = {"statusCode": status, "error": "Err", "message": f"failed {status}", **extra}
    if code:
        body["code"] = code
    return RawResponse(status, headers or {}, json.dumps(body).encode())


class FakeSender:
    """Scripted answers (RawResponse or exception) in order; records each request."""

    def __init__(self, *answers: Any) -> None:
        self.answers = list(answers)
        self.requests: list[tuple[str, str, dict[str, str], Optional[bytes], float]] = []

    def __call__(self, method: str, url: str, headers: Any, body: Optional[bytes], timeout: float) -> RawResponse:
        self.requests.append((method, url, dict(headers), body, timeout))
        answer = self.answers.pop(0)
        if isinstance(answer, BaseException):
            raise answer
        return answer


OK_MACHINE = RawResponse(200, {}, json.dumps({"data": {"sandboxId": "sbx_1", "name": "web"}, "meta": {}}).encode())


class ConfigTest(unittest.TestCase):
    def test_requires_an_api_key(self) -> None:
        with mock.patch.dict(os.environ, {"HADRONBOX_API_KEY": ""}):
            with self.assertRaises(HadronboxConfigError):
                Hadronbox()

    def test_reads_api_key_and_base_url_from_the_environment(self) -> None:
        sender = FakeSender(OK_MACHINE)
        env = {"HADRONBOX_API_KEY": "hb_live_env", "HADRONBOX_BASE_URL": "http://localhost:8080/v1/"}
        with mock.patch.dict(os.environ, env):
            client = Hadronbox(sender=sender)
        self.assertEqual(client.base_url, "http://localhost:8080/v1")
        client.sandboxes.get("sbx_1")
        self.assertEqual(sender.requests[0][1], "http://localhost:8080/v1/sandboxes/sbx_1")
        self.assertEqual(sender.requests[0][2]["Authorization"], "Bearer hb_live_env")

    def test_default_base_url_and_user_agent(self) -> None:
        self.assertEqual(DEFAULT_BASE_URL, "https://api.hadronbox.tr/v1")
        self.assertEqual(USER_AGENT, f"hadronbox-sdk-py/{__version__}")
        sender = FakeSender(OK_MACHINE)
        Hadronbox("k", sender=sender, user_agent_suffix="my-app/1.0").sandboxes.get("x")
        self.assertTrue(sender.requests[0][1].startswith("https://api.hadronbox.tr/v1/"))
        self.assertEqual(sender.requests[0][2]["User-Agent"], f"{USER_AGENT} my-app/1.0")

    def test_rejects_unsafe_configuration(self) -> None:
        for kwargs in (
            {"api_key": "k\nX-Injected: 1"},
            {"api_key": "k", "max_retries": -1},
            {"api_key": "k", "max_retries": True},
            {"api_key": "k", "timeout": 0},
            {"api_key": "k", "max_retry_delay": -1},
        ):
            with self.subTest(kwargs), self.assertRaises(HadronboxConfigError):
                Hadronbox(**kwargs)

    def test_rejects_control_characters_in_the_user_agent_suffix_and_bad_timeouts(self) -> None:
        for suffix in ("my-app/1.0\r\nX-Evil: 1", "a\nb", "a\x00b", "a\x7f"):
            with self.assertRaises(HadronboxConfigError, msg=repr(suffix)):
                Hadronbox("k", user_agent_suffix=suffix)
        for kwargs in ({"timeout": 0}, {"timeout": -1}, {"timeout": True}, {"stream_idle_timeout": 0}, {"stream_idle_timeout": -5}):
            with self.assertRaises(HadronboxConfigError, msg=repr(kwargs)):
                Hadronbox("k", **kwargs)  # type: ignore[arg-type]
        Hadronbox("k", stream_idle_timeout=None, user_agent_suffix="my-app/1.0 (ci)")

    def test_default_stream_idle_timeout_is_60_seconds(self) -> None:
        # Four missed 15 s heartbeats.
        self.assertEqual(DEFAULT_STREAM_IDLE_TIMEOUT, 60.0)
        self.assertEqual(inspect.signature(Hadronbox.__init__).parameters["stream_idle_timeout"].default, 60.0)

    def test_base_url_must_be_https_except_localhost(self) -> None:
        self.assertEqual(normalize_base_url("https://api.example.com/v1/"), "https://api.example.com/v1")
        self.assertEqual(normalize_base_url("http://127.0.0.1:3000/v1"), "http://127.0.0.1:3000/v1")
        for bad in ("http://api.hadronbox.tr/v1", "ftp://x", "not a url", "https://u:p@h/v1", "https://h/v1?x=1", "https://h/v1#f"):
            with self.subTest(bad), self.assertRaises(HadronboxConfigError):
                normalize_base_url(bad)


class RequestTest(unittest.TestCase):
    def test_list_serialises_query_parameters(self) -> None:
        sender = FakeSender(RawResponse(200, {}, json.dumps({"data": [{"sandboxId": "a"}], "pagination": {"page": 2}}).encode()))
        page = Hadronbox("k", sender=sender).sandboxes.list(page=2.0, limit=10, sort_order="asc", status=None)
        method, url, headers, body, timeout = sender.requests[0]
        self.assertEqual((method, body, timeout), ("GET", None, 30.0))
        self.assertEqual(url, "https://api.hadronbox.tr/v1/sandboxes?limit=10&page=2&sortOrder=asc")
        self.assertEqual(headers["Accept"], "application/json")
        self.assertEqual(page.data[0].sandbox_id, "a")
        self.assertEqual(page.pagination.page, 2)
        self.assertIsNone(page.quota)

    def test_build_query_formats_booleans_and_skips_none(self) -> None:
        self.assertEqual(build_query({"a": True, "b": False, "c": None, "d": 1.5}), "?a=true&b=false&d=1.5")
        self.assertEqual(build_query({}), "")

    def test_create_accepts_a_dataclass_or_a_mapping(self) -> None:
        sender = FakeSender(OK_MACHINE, OK_MACHINE)
        client = Hadronbox("k", sender=sender)
        dto = CreateSandboxDto(name="web-1", env=[SandboxEnvVarDto(key="A", value="1")], auto_pause=False)
        created = client.sandboxes.create(dto)
        self.assertEqual(json.loads(sender.requests[0][3] or b""), {"name": "web-1", "env": [{"key": "A", "value": "1"}], "autoPause": False})
        self.assertEqual(sender.requests[0][2]["Content-Type"], "application/json")
        self.assertEqual(created.data.name, "web")
        client.sandboxes.create({"name": "web-2"})
        self.assertEqual(json.loads(sender.requests[1][3] or b""), {"name": "web-2"})

    def test_path_parameters_are_encoded_and_dot_segments_rejected(self) -> None:
        sender = FakeSender(OK_MACHINE)
        client = Hadronbox("k", sender=sender)
        client.sandboxes.get("a/b c")
        self.assertEqual(sender.requests[0][1], "https://api.hadronbox.tr/v1/sandboxes/a%2Fb%20c")
        for bad in ("", ".", ".."):
            with self.subTest(bad), self.assertRaises(HadronboxConfigError):
                client.sandboxes.get(bad)

    def test_exec_me_and_usage_parse_nested_models(self) -> None:
        usage = {
            "data": {
                "range": {"from": "2026-11-01", "to": "2026-11-14", "key": "14d"},
                "daily": [{"date": "2026-11-01", "hours": 1.5}, "junk"],
                "machineHours": 3,
                "extraFieldFromTheFuture": 1,
            },
            "meta": {"timestamp": "t"},
        }
        sender = FakeSender(
            RawResponse(201, {}, json.dumps({"data": {"executionId": "exe_1", "pid": 7}, "meta": {}}).encode()),
            RawResponse(200, {}, json.dumps({"data": {"auth": {"type": "api_key", "apiKey": {"id": "k1", "name": "ci"}}}}).encode()),
            RawResponse(200, {}, json.dumps(usage).encode()),
        )
        client = Hadronbox("k", sender=sender, timeout=5)
        started = client.sandboxes.exec("sbx_1", {"command": "ls"}, timeout=2)
        self.assertEqual((started.data.execution_id, started.data.pid), ("exe_1", 7))
        self.assertEqual(sender.requests[0][4], 2)
        me = client.me.get()
        self.assertEqual(me.data.auth.api_key.name, "ci")
        summary = client.usage.summary(range="14d")
        self.assertIn("?range=14d", sender.requests[2][1])
        self.assertIsInstance(summary.data, UsageSummary)
        self.assertEqual(summary.data.range.from_, "2026-11-01")
        self.assertEqual([d.hours for d in summary.data.daily], [1.5])
        self.assertEqual(summary.data.to_dict()["range"], {"from": "2026-11-01", "to": "2026-11-14", "key": "14d"})

    def test_empty_and_stream_answers(self) -> None:
        sender = FakeSender(RawResponse(204, {}, b""), RawResponse(200, {"content-type": "text/event-stream"}, b"event: exit\n\n"))
        client = Hadronbox("k", sender=sender)
        self.assertIsNone(client.snapshots.delete("snp_1"))
        stream = client.sandboxes.stream_output("sbx_1", "exe_1")
        self.assertIsInstance(stream, StreamResponse)
        self.assertEqual(stream.read(), b"event: exit\n\n")
        self.assertTrue(stream.closed)
        self.assertEqual(sender.requests[1][2]["Accept"], "text/event-stream")
        self.assertEqual(sender.requests[1][1], "https://api.hadronbox.tr/v1/sandboxes/sbx_1/executions/exe_1/output")

    def test_model_helpers(self) -> None:
        self.assertIsNone(from_obj(UsageSummary, "x"))
        self.assertIsNone(from_list(UsageSummary, None))
        self.assertEqual(to_json({"a": [CreateSandboxDto(name="n")]}), {"a": [{"name": "n"}]})


class ErrorTest(unittest.TestCase):
    def test_maps_the_error_envelope(self) -> None:
        sender = FakeSender(error_response(404, "SANDBOX_NOT_FOUND", {"x-request-id": "req-1"}, details={"id": "x"}))
        with self.assertRaises(HadronboxApiError) as caught:
            Hadronbox("k", sender=sender).sandboxes.get("x")
        error = caught.exception
        self.assertNotIsInstance(error, HadronboxRateLimitError)
        self.assertEqual((error.status, error.code, error.error, error.request_id), (404, "SANDBOX_NOT_FOUND", "Err", "req-1"))
        self.assertEqual(error.details, {"id": "x"})
        self.assertEqual(error.operation_id, "sandboxes.get")
        self.assertIn("SANDBOX_NOT_FOUND", str(error))

    def test_non_json_error_body_and_unknown_code(self) -> None:
        sender = FakeSender(RawResponse(502, {}, b"<html>bad gateway</html>"), error_response(418, "SOMETHING_NEW"))
        client = Hadronbox("k", sender=sender, max_retries=0)
        with self.assertRaises(HadronboxApiError) as caught:
            client.me.get()
        self.assertEqual((caught.exception.status, caught.exception.code, caught.exception.message), (502, None, "HTTP 502"))
        self.assertEqual(caught.exception.body, "<html>bad gateway</html>")
        with self.assertRaises(HadronboxApiError) as caught:
            client.me.get()
        self.assertEqual(caught.exception.code, "SOMETHING_NEW")

    def test_validation_message_list_is_joined(self) -> None:
        body = {"statusCode": 400, "error": "Bad Request", "code": "VALIDATION", "message": ["name must be a string", "x"]}
        sender = FakeSender(RawResponse(400, {}, json.dumps(body).encode()))
        with self.assertRaises(HadronboxApiError) as caught:
            Hadronbox("k", sender=sender).sandboxes.create({"name": "w"})
        self.assertEqual(caught.exception.code, "VALIDATION")
        self.assertEqual(caught.exception.message, "name must be a string; x")

    def test_http_client_exceptions_become_connection_errors(self) -> None:
        sleeps: list[float] = []
        sender = FakeSender(http.client.IncompleteRead(b"par"), OK_MACHINE, http.client.BadStatusLine("x"))
        client = Hadronbox("k", sender=sender, sleep=sleeps.append)
        self.assertEqual(client.sandboxes.get("a").data.sandbox_id, "sbx_1")  # GET retried after IncompleteRead
        with self.assertRaises(HadronboxConnectionError):
            client.sandboxes.create({"name": "w"})  # POST: not retried
        self.assertEqual(len(sender.requests), 3)

    def test_delete_is_not_retried_after_a_network_error(self) -> None:
        sleeps: list[float] = []
        sender = FakeSender(ConnectionResetError("reset"))
        with self.assertRaises(HadronboxConnectionError):
            Hadronbox("k", sender=sender, sleep=sleeps.append).sandboxes.destroy("a")
        self.assertEqual(len(sender.requests), 1)
        self.assertEqual(sleeps, [])

    def test_retries_429_after_retry_after_then_succeeds(self) -> None:
        sleeps: list[float] = []
        sender = FakeSender(error_response(429, "RATE_LIMITED", {"retry-after": "2"}), OK_MACHINE)
        result = Hadronbox("k", sender=sender, sleep=sleeps.append).sandboxes.create({"name": "w"})
        self.assertEqual(result.data.sandbox_id, "sbx_1")
        self.assertEqual(sleeps, [2.0])
        self.assertEqual(len(sender.requests), 2)

    def test_429_without_retry_after_uses_backoff_and_gives_up(self) -> None:
        sleeps: list[float] = []
        sender = FakeSender(*(error_response(429, "SANDBOX_HOST_BUSY") for _ in range(3)))
        with self.assertRaises(HadronboxRateLimitError) as caught:
            Hadronbox("k", sender=sender, sleep=sleeps.append).sandboxes.exec("s", {"command": "x"})
        self.assertEqual(sleeps, [0.5, 1.0])
        self.assertEqual(caught.exception.code, "SANDBOX_HOST_BUSY")

    def test_does_not_wait_longer_than_max_retry_delay(self) -> None:
        sleeps: list[float] = []
        sender = FakeSender(error_response(429, "RATE_LIMITED", {"retry-after": "120"}))
        with self.assertRaises(HadronboxRateLimitError) as caught:
            Hadronbox("k", sender=sender, sleep=sleeps.append).me.get()
        self.assertEqual((sleeps, caught.exception.retry_after), ([], 120.0))

    def test_503_retry_after_is_retried_only_for_idempotent_methods(self) -> None:
        sleeps: list[float] = []
        busy = error_response(503, None, details={"retryAfterSeconds": 4})
        sender = FakeSender(error_response(503, None, {"retry-after": "1"}), OK_MACHINE, busy)
        client = Hadronbox("k", sender=sender, sleep=sleeps.append)
        client.sandboxes.get("s")
        with self.assertRaises(HadronboxApiError) as caught:
            client.sandboxes.pause("s")
        self.assertEqual(sleeps, [1.0])
        self.assertEqual(caught.exception.retry_after, 4.0)

    def test_network_errors_are_retried_only_for_idempotent_methods(self) -> None:
        sleeps: list[float] = []
        sender = FakeSender(ConnectionResetError("reset"), OK_MACHINE, TimeoutError("timed out"))
        client = Hadronbox("k", sender=sender, sleep=sleeps.append)
        client.sandboxes.get("s")
        with self.assertRaises(HadronboxConnectionError) as caught:
            client.sandboxes.stop("s")
        self.assertEqual(sleeps, [0.5])
        self.assertEqual(caught.exception.operation_id, "sandboxes.stop")

    def test_parse_retry_after(self) -> None:
        self.assertEqual(parse_retry_after("3"), 3.0)
        self.assertIsNone(parse_retry_after(None))
        self.assertIsNone(parse_retry_after("soon"))
        self.assertEqual(parse_retry_after(formatdate(1_000_010, usegmt=True), now=1_000_000), 10.0)
        self.assertEqual(parse_retry_after(formatdate(1_000_000, usegmt=True), now=1_000_100), 0.0)


class DeprecationTest(unittest.TestCase):
    def test_warns_once_per_operation(self) -> None:
        headers = {"deprecation": "@1767225600", "sunset": "Thu, 01 Jul 2027 00:00:00 GMT", "link": "<https://x>"}
        answer = RawResponse(200, headers, OK_MACHINE.body)
        client = Hadronbox("k", sender=FakeSender(answer, answer))
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            client.sandboxes.get("a")
            client.sandboxes.get("b")
        deprecations = [w for w in caught if issubclass(w.category, DeprecationWarning)]
        self.assertEqual(len(deprecations), 1)
        self.assertIn("sandboxes.get", str(deprecations[0].message))
        self.assertIn("sunset", str(deprecations[0].message))


class _Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802 - http.server API
        if self.path.startswith("/v1/redirect"):
            self.send_response(302)
            self.send_header("Location", "http://127.0.0.1:1/steal")
            self.end_headers()
            return
        status = 200 if self.path.startswith("/v1/sandboxes/") else 404
        payload = json.dumps({"data": {"sandboxId": "sbx_1", "auth": self.headers.get("Authorization")}}).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 - silence the test server
        return


class _SlowStreamHandler(http.server.BaseHTTPRequestHandler):
    """SSE answer sent slowly: ``/fast`` sends a chunk every 0.15 s for 0.75 s (longer than the client timeout); the
    first chunk waits for the client to confirm it received the headers. ``/stall`` sends one chunk, then nothing for
    2 s. ``/busy`` answers 429 the first time."""

    protocol_version = "HTTP/1.1"
    requests: list[str] = []
    headers_seen = threading.Event()
    busy_once = True

    def do_GET(self) -> None:  # noqa: N802 - http.server API
        type(self).requests.append(self.path)
        if self.path.startswith("/v1/busy") and type(self).busy_once:
            type(self).busy_once = False
            payload = json.dumps({"statusCode": 429, "error": "Too Many Requests", "code": "RATE_LIMITED", "message": "slow down"}).encode()
            self.send_response(429)
            self.send_header("Content-Type", "application/json")
            self.send_header("Retry-After", "0")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
            return
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        try:
            if self.path.startswith("/v1/fast") or self.path.startswith("/v1/busy"):
                for n in range(5):
                    if n == 1:
                        type(self).headers_seen.wait(5)
                    self._chunk(f"event: stdout\ndata: line {n}\n\n".encode())
                    time.sleep(0.15)
                self._chunk(b"event: exit\ndata: 0\n\n")
            else:
                self._chunk(b"event: stdout\ndata: first\n\n")
                time.sleep(2)
                self._chunk(b"event: exit\ndata: 0\n\n")
            self.wfile.write(b"0\r\n\r\n")
        except (BrokenPipeError, ConnectionResetError):
            return

    def _chunk(self, data: bytes) -> None:
        self.wfile.write(f"{len(data):x}\r\n".encode() + data + b"\r\n")
        self.wfile.flush()

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002 - silence the test server
        return


class StreamTest(unittest.TestCase):
    """The output stream is read incrementally, stays open longer than ``timeout``, has a
    per-chunk idle timeout and is never retried once the headers have arrived."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _SlowStreamHandler)
        cls.server.daemon_threads = True
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}/v1"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self) -> None:
        _SlowStreamHandler.requests.clear()
        _SlowStreamHandler.headers_seen.clear()

    def _client(self, **kwargs: Any) -> Hadronbox:
        # stream_output builds /sandboxes/{id}/executions/{executionId}/output under the base URL; the handler only
        # looks at the prefix, so the base URL selects the scenario.
        client = Hadronbox("hb_live_stream", sleep=lambda _s: None, **self.sender_options(), **kwargs)
        self.addCleanup(client.close)
        return client

    def sender_options(self) -> dict[str, Any]:
        return {}  # default: httpx

    def test_streams_incrementally_past_the_timeout(self) -> None:
        client = self._client(base_url=f"{self.base}/fast", timeout=0.4, stream_idle_timeout=2)
        started = time.monotonic()
        with client.sandboxes.stream_output("sbx_1", "exe_1") as stream:
            self.assertEqual(stream.status, 200)
            self.assertEqual(stream.headers["content-type"], "text/event-stream")
            lines = stream.iter_lines()
            first = next(lines)
            # The server holds chunk 2 until headers_seen is set (or 5 s pass): getting the first line quickly proves
            # the SDK did not wait for the end of the body.
            self.assertLess(time.monotonic() - started, 2.5)
            self.assertEqual(first, "event: stdout")
            _SlowStreamHandler.headers_seen.set()
            rest = list(lines)
        self.assertGreater(time.monotonic() - started, 0.4)  # open longer than `timeout`
        self.assertIn("data: line 4", rest)
        self.assertEqual(rest[-2:], ["data: 0", ""])
        self.assertTrue(stream.closed)
        self.assertEqual(len(_SlowStreamHandler.requests), 1)

    def test_idle_timeout_raises_connection_error_without_retry(self) -> None:
        client = self._client(base_url=f"{self.base}/stall", timeout=5, max_retries=2)
        stream = client.sandboxes.stream_output("sbx_1", "exe_1", idle_timeout=0.3)
        chunks = iter(stream)
        self.assertIn(b"data: first", next(chunks))
        started = time.monotonic()
        with self.assertRaises(HadronboxConnectionError) as caught:
            next(chunks)
        self.assertLess(time.monotonic() - started, 1.5)
        self.assertIn("idle timeout", str(caught.exception))
        self.assertEqual(caught.exception.operation_id, "sandboxes.streamOutput")
        self.assertTrue(stream.closed)
        self.assertEqual(len(_SlowStreamHandler.requests), 1)  # GET, but streaming had begun: no retry

    def test_429_before_the_stream_is_retried(self) -> None:
        _SlowStreamHandler.busy_once = True
        _SlowStreamHandler.headers_seen.set()
        client = self._client(base_url=f"{self.base}/busy")
        with client.sandboxes.stream_output("sbx_1", "exe_1") as stream:
            body = stream.read()
        self.assertIn(b"event: exit", body)
        self.assertEqual(len(_SlowStreamHandler.requests), 2)

    def test_stream_sender_returns_error_answers_and_connection_errors(self) -> None:
        _SlowStreamHandler.busy_once = True
        error = urllib_stream_sender("GET", f"{self.base}/busy/x", {}, None, 2, 2)
        self.assertEqual(error.status, 429)
        self.assertEqual(error.headers["retry-after"], "0")
        self.assertEqual(json.loads(error.read())["code"], "RATE_LIMITED")
        dead = self._client(base_url="http://127.0.0.1:1/v1", max_retries=0)
        with self.assertRaises(HadronboxConnectionError):
            dead.sandboxes.stream_output("sbx_1", "exe_1")

    def test_iter_lines_handles_split_utf8_and_crlf(self) -> None:
        text = "data: geliştirme\r\ndata: ortamı".encode()
        cut = text.index("ş".encode()) + 1  # split inside the two-byte "ş"
        stream = StreamResponse(200, {}, [text[:cut], text[cut:]])
        self.assertEqual(list(stream.iter_lines()), ["data: geliştirme", "data: ortamı"])

    def test_read_errors_are_wrapped(self) -> None:
        def chunks() -> Any:
            yield b"a"
            raise http.client.IncompleteRead(b"")

        closed: list[bool] = []
        stream = StreamResponse(200, {}, chunks(), lambda: closed.append(True), operation_id="op")
        with self.assertRaises(HadronboxConnectionError):
            stream.read()
        self.assertEqual(closed, [True])


class UrllibSenderTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()

    def test_success_error_and_no_redirect(self) -> None:
        ok = urllib_sender("GET", f"{self.base}/v1/sandboxes/x", {"Authorization": "Bearer k"}, None, 5)
        self.assertEqual(ok.status, 200)
        self.assertEqual(json.loads(ok.body)["data"]["auth"], "Bearer k")
        self.assertEqual(ok.headers["content-type"], "application/json")
        missing = urllib_sender("GET", f"{self.base}/v1/other", {}, None, 5)
        self.assertEqual(missing.status, 404)
        redirect = urllib_sender("GET", f"{self.base}/v1/redirect", {"Authorization": "Bearer k"}, None, 5)
        self.assertEqual(redirect.status, 302)

    def test_client_end_to_end_over_loopback_and_connection_error(self) -> None:
        for options in ({}, {"sender": urllib_sender}):
            with Hadronbox("hb_live_loop", base_url=f"{self.base}/v1", **options) as client:  # type: ignore[arg-type]
                self.assertEqual(client.sandboxes.get("x").data.sandbox_id, "sbx_1")
        dead = Hadronbox("k", base_url="http://127.0.0.1:1/v1", max_retries=0)
        self.addCleanup(dead.close)
        with self.assertRaises(HadronboxConnectionError):
            dead.sandboxes.get("x")


class UrllibStreamTest(StreamTest):
    """The same stream scenarios over the stdlib (urllib) senders."""

    def sender_options(self) -> dict[str, Any]:
        return {"sender": urllib_sender, "stream_sender": urllib_stream_sender}


@unittest.skipIf(SPEC is None, "openapi/public-v1.json is only available in the monorepo")
class SpecMockTest(unittest.TestCase):
    def test_core_operations_against_the_spec_mock(self) -> None:
        assert SPEC is not None
        spec_mock = SpecMock(SPEC)
        client = Hadronbox("hb_live_test", sender=spec_mock)
        listed = client.sandboxes.list(limit=5)
        created = client.sandboxes.create(CreateSandboxDto(name="web-1"))
        fetched = client.sandboxes.get(created.data.sandbox_id)
        started = client.sandboxes.exec(fetched.data.sandbox_id, {"command": "ls -la"})
        me = client.me.get()
        usage = client.usage.summary()
        self.assertEqual(listed.data[0].name, "web-1")
        self.assertEqual(started.data.execution_id, "exe_3f2a")
        self.assertIn(me.data.auth.type, ("session", "api_key"))
        self.assertIsInstance(usage.data.machine_hours, (int, float))
        self.assertEqual(
            [c["operation_id"] for c in spec_mock.calls],
            ["sandboxes.list", "sandboxes.create", "sandboxes.get", "sandboxes.exec", "me.get", "usage.summary"],
        )
        self.assertEqual(spec_mock.calls[3]["template"], "/v1/sandboxes/{id}/exec")

    def test_spec_mock_rejects_requests_outside_the_contract(self) -> None:
        assert SPEC is not None
        spec_mock = SpecMock(SPEC)
        with self.assertRaises(AssertionError):
            spec_mock("DELETE", "https://api.hadronbox.tr/v1/me", {}, None, 1)
        with self.assertRaises(AssertionError):
            spec_mock("GET", "https://api.hadronbox.tr/v1/sandboxes?bogus=1", {}, None, 1)


if __name__ == "__main__":
    unittest.main()

"""High-level helpers (Sandbox, files, ports, services, snapshots, exec streaming) against the fake API over httpx."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, List

import httpx
import pytest

from hadronbox import (
    CommandExitError,
    Hadronbox,
    HadronboxApiError,
    HadronboxConnectionError,
    HadronboxTimeoutError,
    Sandbox,
    SandboxStateError,
)

from .fake_api import FakeApi


@pytest.fixture()
def api() -> FakeApi:
    return FakeApi(polls_until_running=2)


@pytest.fixture()
def hb(api: FakeApi):  # type: ignore[no-untyped-def]
    sleeps: List[float] = []
    client = Hadronbox(
        "hb_live_fake",
        base_url="https://api.hadronbox.tr/v1",
        http_client=httpx.Client(transport=api.transport()),
        sleep=sleeps.append,
    )
    client.sleeps = sleeps  # type: ignore[attr-defined]
    yield client
    client.close()


def test_create_waits_until_running_and_sends_the_create_body(hb: Hadronbox, api: FakeApi) -> None:
    sbx = hb.create_sandbox(
        "web-1", size="medium", tools=["node", "claude-code"], env={"NODE_ENV": "test"}, idle_timeout_minutes=10
    )
    assert isinstance(sbx, Sandbox)
    assert sbx.status == "running"
    assert sbx.id == "sbx_1"
    create = api.requests[0]
    assert json.loads(create.content) == {
        "name": "web-1",
        "size": "medium",
        "idleTimeoutMinutes": 10,
        "tools": ["node", "claude-code"],
        "env": [{"key": "NODE_ENV", "value": "test"}],
    }
    assert api.paths() == ["POST /v1/sandboxes", "GET /v1/sandboxes/sbx_1", "GET /v1/sandboxes/sbx_1"]
    assert hb.sleeps == [2.0, 2.0]  # type: ignore[attr-defined]
    assert create.headers["user-agent"].startswith("hadronbox-sdk-py/")


def test_create_without_wait_returns_the_creating_machine(hb: Hadronbox, api: FakeApi) -> None:
    sbx = hb.create_sandbox("web-1", wait=False, snapshot_id="snp_1", sandbox_id="sbx_fixed")
    assert sbx.status == "creating"
    assert json.loads(api.requests[0].content) == {"name": "web-1", "snapshotId": "snp_1", "sandboxId": "sbx_fixed"}
    assert api.paths() == ["POST /v1/sandboxes"]


def test_wait_raises_state_error_and_timeout(hb: Hadronbox, api: FakeApi) -> None:
    api.final_status = "error"
    with pytest.raises(SandboxStateError) as caught:
        hb.create_sandbox("web-1")
    assert caught.value.status == "error"
    assert caught.value.reason == "boot failed"

    api.final_status = "running"
    api.polls_until_running = 10**6
    sbx = hb.create_sandbox("web-2", wait=False)
    with pytest.raises(HadronboxTimeoutError):
        sbx.wait_until_running(timeout=0, poll_interval=0.01)


def test_lifecycle_and_context_manager_destroys(hb: Hadronbox, api: FakeApi) -> None:
    with hb.create_sandbox("web-1") as sbx:
        assert sbx.pause().status == "paused"
        assert sbx.resume().status == "running"
    assert "POST /v1/sandboxes/sbx_1/destroy" in api.paths()
    sbx.destroy()  # already gone: 404 SANDBOX_NOT_FOUND is not an error


def test_connect_keeps_the_machine_and_unknown_id_raises(hb: Hadronbox, api: FakeApi) -> None:
    hb.create_sandbox("web-1")
    with hb.sandbox("sbx_1") as again:
        assert again.info.name == "web-1"
    assert "POST /v1/sandboxes/sbx_1/destroy" not in api.paths()
    with pytest.raises(HadronboxApiError) as caught:
        hb.sandbox("sbx_missing")
    assert caught.value.code == "SANDBOX_NOT_FOUND"
    assert caught.value.status == 404
    assert caught.value.request_id == "req_err"


def test_stop_cannot_be_resumed_doc_and_state(hb: Hadronbox) -> None:
    sbx = hb.create_sandbox("web-1")
    assert sbx.stop().status == "stopped"


def test_exec_streams_output_to_callbacks_in_order(hb: Hadronbox, api: FakeApi) -> None:
    api.commands["npm test"] = [
        ("stdout", "line 1\nline 2\n"),
        (":",),
        ("stderr", "warn: ç \\n literal\n"),
        ("stdout", "done\n"),
        ("exit", "3"),
    ]
    seen: List[tuple] = []
    sbx = hb.create_sandbox("web-1")
    result = sbx.exec(
        "npm test",
        on_stdout=lambda data: seen.append(("out", data)),
        on_stderr=lambda data: seen.append(("err", data)),
        timeout=120,
    )
    assert result.exit_code == 3
    assert not result.ok
    assert result.stdout == "line 1\nline 2\ndone\n"
    assert result.stderr == "warn: ç \\n literal\n"  # exact: the JSON data encoding keeps a literal backslash-n
    assert seen == [("out", "line 1\nline 2\n"), ("err", "warn: ç \\n literal\n"), ("out", "done\n")]
    assert result.execution_id == "exe_1"
    exec_request = next(r for r in api.requests if r.url.path.endswith("/exec"))
    assert json.loads(exec_request.content) == {"command": "npm test", "timeoutMs": 120000}
    output_request = next(r for r in api.requests if r.url.path.endswith("/output"))
    assert output_request.headers["x-sse-data-encoding"] == "json"
    assert output_request.headers["accept"] == "text/event-stream"


def test_exec_falls_back_to_the_escaped_encoding(hb: Hadronbox, api: FakeApi) -> None:
    api.json_encoding = False
    api.commands["echo"] = [("stdout", "a\nb\n"), ("exit", "0")]
    result = hb.create_sandbox("web-1").exec("echo")
    assert result.stdout == "a\nb\n"
    assert result.ok


def test_exec_check_raises_with_the_result(hb: Hadronbox, api: FakeApi) -> None:
    api.commands["false"] = [("stderr", "nope"), ("exit", "1")]
    with pytest.raises(CommandExitError) as caught:
        hb.create_sandbox("web-1").exec("false", check=True)
    assert caught.value.exit_code == 1
    assert caught.value.result.stderr == "nope"


def test_exec_stream_without_exit_or_with_error_event(hb: Hadronbox, api: FakeApi) -> None:
    sbx = hb.create_sandbox("web-1")
    api.commands["lost"] = [("stdout", "partial")]
    with pytest.raises(HadronboxConnectionError, match="without an exit status"):
        sbx.exec("lost")
    api.commands["broken"] = [("error", "stream error")]
    with pytest.raises(HadronboxConnectionError, match="reported an error"):
        sbx.exec("broken")


def test_exec_non_numeric_exit_code_is_none(hb: Hadronbox, api: FakeApi) -> None:
    api.commands["killed"] = [("exit", "")]
    assert hb.create_sandbox("web-1").exec("killed").exit_code is None


def test_exec_timeout_cancels_the_execution(hb: Hadronbox, api: FakeApi, monkeypatch: pytest.MonkeyPatch) -> None:
    api.commands["sleep 99"] = [("stdout", "tick\n"), (":",), (":",), ("exit", "0")]
    sbx = hb.create_sandbox("web-1")
    clock = iter([0.0, 0.0, 100.0, 100.0, 100.0, 100.0])
    monkeypatch.setattr(time, "monotonic", lambda: next(clock, 100.0))
    with pytest.raises(HadronboxTimeoutError, match="cancelled"):
        sbx.exec("sleep 99", timeout=5)
    assert api.cancelled == ["exe_1"]


def test_exec_rejects_out_of_range_timeouts(hb: Hadronbox) -> None:
    sbx = hb.create_sandbox("web-1")
    for bad in (0, -1, 3601, True):
        with pytest.raises(ValueError):
            sbx.exec("ls", timeout=bad)  # type: ignore[arg-type]


def test_files_round_trip(hb: Hadronbox, api: FakeApi, tmp_path: Path) -> None:
    sbx = hb.create_sandbox("web-1")
    assert sbx.files.write("notes/a.txt", "merhaba").bytes_written == 7
    assert sbx.files.read("notes/a.txt") == "merhaba"
    assert sbx.files.write("bin/blob", b"\x00\x01").bytes_written == 2
    big = "x" * (1024 * 1024 + 1)
    assert sbx.files.write("big.txt", big).bytes_written == len(big)  # over 1 MiB: raw upload
    local = tmp_path / "local.bin"
    local.write_bytes(b"\xff" * 10)
    assert sbx.files.upload("up.bin", local).bytes_written == 10
    with local.open("rb") as handle:
        assert sbx.files.upload("up2.bin", handle).bytes_written == 10
    target = tmp_path / "down.bin"
    assert sbx.files.download("bin/blob", target) == b"\x00\x01"
    assert target.read_bytes() == b"\x00\x01"
    raw_writes = [r for r in api.requests if r.url.path.endswith("/files/raw") and r.method == "PUT"]
    assert [r.url.params["path"] for r in raw_writes] == ["bin/blob", "big.txt", "up.bin", "up2.bin"]


def test_files_list_and_remove_run_commands(hb: Hadronbox, api: FakeApi) -> None:
    sbx = hb.create_sandbox("web-1")
    entries = sbx.files.list("my dir")
    assert [(e.name, e.type, e.size, e.path) for e in entries] == [
        ("a.txt", "file", 5, "my dir/a.txt"),
        ("link", "symlink", 7, "my dir/link"),
        ("src", "dir", 4096, "my dir/src"),
    ]
    sbx.files.remove("old dir", recursive=True)
    sbx.files.remove("-weird")
    commands = list(api.executions.values())
    assert commands[0] == "find 'my dir' -mindepth 1 -maxdepth 1 -printf '%y\\t%s\\t%f\\0'"
    assert commands[1] == "rm -rf -- 'old dir'"
    assert commands[2] == "rm -f -- -weird"
    assert [e.path for e in sbx.files.list(".")][:1] == ["a.txt"]


def test_ports_preview_url_reuses_an_exposed_port(hb: Hadronbox, api: FakeApi) -> None:
    sbx = hb.create_sandbox("web-1")
    url = sbx.preview_url(3000, label="vite")
    assert url == "https://3000-abc123.hbox.tr"
    assert sbx.preview_url(3000) == url
    assert [p.port for p in sbx.ports.list()] == [3000]
    assert len([r for r in api.requests if r.method == "POST" and r.url.path.endswith("/ports")]) == 1
    sbx.ports.remove("prt_3000")
    assert sbx.ports.list() == []


def test_services(hb: Hadronbox) -> None:
    sbx = hb.create_sandbox("web-1")
    created = sbx.services.create("opencode", "opencode serve --port 4096", restart="on-failure")
    assert created.name == "opencode"
    assert sbx.services.stop("opencode").enabled is False
    assert sbx.services.start("opencode").state == "running"
    assert sbx.services.restart("opencode").enabled is True
    assert "listening" in sbx.services.logs("opencode", tail=100).output
    assert [s.name for s in sbx.services.list()] == ["opencode"]
    sbx.services.delete("opencode")
    assert sbx.services.list() == []


def test_snapshot_waits_until_ready(hb: Hadronbox, api: FakeApi) -> None:
    sbx = hb.create_sandbox("web-1")
    snapshot = sbx.snapshot("golden", poll_interval=0.5)
    assert snapshot.status == "ready"
    assert json.loads(next(r for r in api.requests if r.url.path == "/v1/snapshots").content) == {
        "sandboxId": "sbx_1",
        "name": "golden",
    }
    assert sbx.snapshot("second", wait=False).status == "creating"


def test_rate_limit_is_retried_with_retry_after(api: FakeApi) -> None:
    calls: List[Any] = []

    def handler(request: httpx.Request) -> httpx.Response:
        calls.append(request)
        if len(calls) == 1:
            return httpx.Response(429, json={"code": "RATE_LIMITED", "message": "slow"}, headers={"retry-after": "1"})
        return api.handle(request)

    sleeps: List[float] = []
    with Hadronbox(
        "hb_live_fake", http_client=httpx.Client(transport=httpx.MockTransport(handler)), sleep=sleeps.append
    ) as client:
        sbx = client.create_sandbox("web-1", wait=False)
    assert sbx.id == "sbx_1"
    assert sleeps == [1.0]
    assert len(calls) == 2

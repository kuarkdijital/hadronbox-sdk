"""A small stateful fake of the public API for the high-level helpers, served through ``httpx.MockTransport``.

The SDK's real httpx senders run against it (no network). It answers only what the helpers use and records every
request, so tests can assert both behaviour and wire format.
"""

from __future__ import annotations

import json
import re
from typing import Any, Callable, Dict, List, Optional

import httpx

TS = "2026-12-06T12:00:00.000Z"


def machine(sandbox_id: str, name: str, status: str, **extra: Any) -> Dict[str, Any]:
    data = {
        "sandboxId": sandbox_id,
        "name": name,
        "status": status,
        "statusReason": None,
        "goldenImage": "hadronbox/terminal",
        "imageTag": None,
        "imageKind": "terminal",
        "displayGeometry": None,
        "vcpuCount": 2,
        "memoryMib": 2048,
        "lastActiveAt": None,
        "organizationId": "org_1",
        "ownerUserId": "usr_1",
        "createdAt": TS,
        "updatedAt": TS,
        "deletedAt": None,
        "size": "small",
        "diskMib": 10240,
        "autoPause": True,
        "idleTimeoutMinutes": 15,
        "templateCode": "standard",
        "sourceSnapshotId": None,
        "runningSince": None,
        "pausedReason": None,
        "source": {"type": "template", "ref": "t:standard", "label": "Standard"},
        "workspace": "persistent",
        "workspaceSizeMib": 20480,
        "workspaceRequestedSizeMib": None,
    }
    data.update(extra)
    return data


def sse(*events: tuple, encoding: str = "json") -> bytes:
    out = []
    for event in events:
        if event[0] == ":":
            out.append(": ping\n\n")
            continue
        kind, data = event
        value = json.dumps(data) if encoding == "json" else data.replace("\n", "\\n")
        out.append(f"event: {kind}\ndata: {value}\n\n")
    return "".join(out).encode()


class ChunkStream(httpx.SyncByteStream, httpx.AsyncByteStream):
    """Body in small chunks, readable by both httpx.Client and httpx.AsyncClient."""

    def __init__(self, chunks: List[bytes]) -> None:
        self.chunks = chunks

    def __iter__(self):  # type: ignore[no-untyped-def]
        yield from self.chunks

    async def __aiter__(self):  # type: ignore[no-untyped-def]
        for chunk in self.chunks:
            yield chunk


class FakeApi:
    """State: machines, executions, files, ports, snapshots, services. ``commands`` maps a command to SSE events."""

    def __init__(self, *, polls_until_running: int = 1) -> None:
        self.requests: List[httpx.Request] = []
        self.machines: Dict[str, Dict[str, Any]] = {}
        self.polls: Dict[str, int] = {}
        self.polls_until_running = polls_until_running
        self.final_status = "running"
        self.executions: Dict[str, str] = {}
        self.cancelled: List[str] = []
        self.desktop_actions: List[Dict[str, Any]] = []
        self.files: Dict[str, bytes] = {}
        self.ports: List[Dict[str, Any]] = []
        self.snapshots: List[Dict[str, Any]] = []
        self.snapshot_polls = 0
        self.services: Dict[str, Dict[str, Any]] = {}
        self.commands: Dict[str, List[tuple]] = {}
        self.json_encoding = True
        self.output_hook: Optional[Callable[[str], Any]] = None

    # -- helpers --------------------------------------------------------------------------------------------

    def transport(self) -> httpx.MockTransport:
        return httpx.MockTransport(self.handle)

    def paths(self) -> List[str]:
        return [f"{r.method} {r.url.path}" for r in self.requests]

    @staticmethod
    def ok(data: Any, status: int = 200) -> httpx.Response:
        return httpx.Response(status, json={"data": data, "meta": {"timestamp": TS}}, headers={"x-request-id": "req_1"})

    @staticmethod
    def error(status: int, code: str, message: str = "failed") -> httpx.Response:
        return httpx.Response(
            status,
            json={"statusCode": status, "error": "Err", "code": code, "message": message},
            headers={"x-request-id": "req_err"},
        )

    # -- routing --------------------------------------------------------------------------------------------

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        assert request.headers["authorization"] == "Bearer hb_live_fake"
        method, path = request.method, request.url.path
        body = json.loads(request.content) if request.headers.get("content-type") == "application/json" else None

        if method == "POST" and path == "/v1/sandboxes":
            sid = body.get("sandboxId") or f"sbx_{len(self.machines) + 1}"
            self.machines[sid] = machine(sid, body["name"], "creating", size=body.get("size", "small"))
            self.polls[sid] = 0
            return self.ok(self.machines[sid], 201)

        m = re.fullmatch(r"/v1/sandboxes/([^/]+)(/.*)?", path)
        if not m:
            m2 = re.fullmatch(r"/v1/snapshots", path)
            if m2 and method == "POST":
                snap = {
                    "snapshotId": f"snp_{len(self.snapshots) + 1}",
                    "name": body["name"],
                    "ref": f"s:{body['name']}",
                    "status": "creating",
                    "statusReason": None,
                    "sourceMachine": None,
                    "templateCode": "standard",
                    "imageKind": "terminal",
                    "sizeBytes": None,
                    "createdAt": TS,
                    "readyAt": None,
                }
                self.snapshots.append(snap)
                return self.ok(snap, 202)
            if m2 and method == "GET":
                self.snapshot_polls += 1
                if self.snapshot_polls >= 2:
                    for snap in self.snapshots:
                        snap["status"] = "ready"
                pagination = {"page": 1, "limit": 100, "total": len(self.snapshots), "totalPages": 1}
                return httpx.Response(200, json={"data": self.snapshots, "pagination": pagination, "meta": {"timestamp": TS}})
            return self.error(404, "NOT_FOUND")

        sid, rest = m.group(1), m.group(2) or ""
        if sid not in self.machines:
            return self.error(404, "SANDBOX_NOT_FOUND", "Sandbox not found")
        current = self.machines[sid]

        if method == "GET" and rest == "":
            self.polls[sid] += 1
            if current["status"] == "creating" and self.polls[sid] >= self.polls_until_running:
                current["status"] = self.final_status
                if self.final_status == "error":
                    current["statusReason"] = "boot failed"
            return self.ok({**current, "envKeys": []})
        if method == "POST" and rest in ("/pause", "/resume", "/stop", "/destroy"):
            current["status"] = {"/pause": "paused", "/resume": "running", "/stop": "stopped", "/destroy": "stopped"}[rest]
            result = dict(current)
            if rest == "/destroy":
                del self.machines[sid]
            return self.ok(result, 201)
        if rest == "/desktop/screenshot" and method == "GET":
            if current["imageKind"] != "desktop":
                return self.error(409, "DESKTOP_NOT_AVAILABLE", "not a desktop")
            png = b"\x89PNG\r\n\x1a\n" + bytes(8) + (1280).to_bytes(4, "big") + (800).to_bytes(4, "big") + bytes(16)
            return httpx.Response(200, content=png, headers={"content-type": "image/png"})
        if rest == "/desktop/actions" and method == "POST":
            if current["imageKind"] != "desktop":
                return self.error(409, "DESKTOP_NOT_AVAILABLE", "not a desktop")
            self.desktop_actions.append(body)
            if body["action"] == "cursor_position":
                return self.ok({"action": "cursor_position", "cursor": {"x": 11, "y": 22}})
            return self.ok({"action": body["action"]})
        if method == "POST" and rest == "/exec":
            eid = f"exe_{len(self.executions) + 1}"
            self.executions[eid] = body["command"]
            return self.ok({"executionId": eid, "pid": 42}, 201)
        m3 = re.fullmatch(r"/executions/([^/]+)/(output|cancel)", rest)
        if m3:
            eid, what = m3.groups()
            if what == "cancel":
                self.cancelled.append(eid)
                return self.ok({"executionId": eid, "cancelled": True}, 201)
            command = self.executions[eid]
            if self.output_hook is not None:
                self.output_hook(command)
            events = self.commands.get(command)
            if events is None:
                events = self._builtin(sid, command)
            json_mode = self.json_encoding and request.headers.get("x-sse-data-encoding") == "json"
            headers = {"content-type": "text/event-stream"}
            if json_mode:
                headers["x-sse-data-encoding"] = "json"
            payload = sse(*events, encoding="json" if json_mode else "escaped")
            # Split the body into small chunks so line and event boundaries fall inside reads.
            chunks = [payload[i : i + 7] for i in range(0, len(payload), 7)]
            return httpx.Response(200, headers=headers, stream=ChunkStream(chunks))
        if rest == "/files":
            path_q = request.url.params["path"]
            if method == "GET":
                if path_q not in self.files:
                    return self.error(404, "NOT_FOUND", "no such file")
                return self.ok({"path": path_q, "content": self.files[path_q].decode()})
            self.files[path_q] = body["content"].encode()
            return self.ok({"path": path_q, "bytesWritten": len(self.files[path_q])})
        if rest == "/files/raw":
            path_q = request.url.params["path"]
            if method == "GET":
                return httpx.Response(200, content=self.files[path_q], headers={"content-type": "application/octet-stream"})
            assert request.headers["content-type"] == "application/octet-stream"
            self.files[path_q] = request.content
            return self.ok({"path": path_q, "bytesWritten": len(request.content)})
        if rest == "/ports" and method == "GET":
            return self.ok(self.ports)
        if rest == "/ports" and method == "POST":
            port = {
                "id": f"prt_{body['port']}",
                "sandboxId": sid,
                "port": body["port"],
                "url": f"https://{body['port']}-abc123.hbox.tr",
                "access": "private",
                "autoWake": body.get("autoWake", True),
                "label": body.get("label"),
                "blocked": False,
                "createdAt": TS,
            }
            self.ports.append(port)
            return self.ok(port, 201)
        m4 = re.fullmatch(r"/ports/([^/]+)", rest)
        if m4 and method == "DELETE":
            self.ports = [p for p in self.ports if p["id"] != m4.group(1)]
            return httpx.Response(204)
        if rest == "/services" and method == "POST":
            svc = self._service(body["name"], body["command"], body.get("enabled", True))
            self.services[body["name"]] = svc
            return self.ok(svc, 201)
        if rest == "/services" and method == "GET":
            return self.ok(list(self.services.values()))
        m5 = re.fullmatch(r"/services/([^/]+)(/start|/stop|/restart|/logs)?", rest)
        if m5:
            name, action = m5.groups()
            svc = self.services[name]
            if method == "DELETE":
                del self.services[name]
                return httpx.Response(204)
            if action == "/logs":
                return self.ok({"name": name, "output": "listening on 4096\n", "truncated": False, "bytes": 18})
            svc["enabled"] = action != "/stop"
            svc["state"] = "running" if svc["enabled"] else "stopped"
            return self.ok(svc, 201)
        return self.error(404, "NOT_FOUND", f"{method} {path}")

    def _service(self, name: str, command: str, enabled: bool) -> Dict[str, Any]:
        return {
            "name": name,
            "command": command,
            "cwd": "/workspace",
            "enabled": enabled,
            "restart": "always",
            "state": "pending",
            "pid": None,
            "restarts": 0,
            "lastExitCode": None,
            "lastExitSignal": None,
            "lastError": None,
            "stateSince": None,
            "observedAt": None,
            "createdAt": TS,
            "updatedAt": TS,
        }

    def _builtin(self, sid: str, command: str) -> List[tuple]:
        if command.startswith("find "):
            listing = "f\t5\ta.txt\0d\t4096\tsrc\0l\t7\tlink\0"
            return [("stdout", listing), ("exit", "0")]
        if command.startswith("rm "):
            return [("exit", "0")]
        return [("stdout", f"ran: {command}\n"), ("exit", "0")]

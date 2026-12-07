"""Mock API derived from openapi/public-v1.json (SDK tests run against the schema, never
against the real API). No network: the SDK's ``sender`` hook is replaced by :class:`SpecMock`."""

from __future__ import annotations

import json
import re
import urllib.parse
from pathlib import Path
from typing import Any, Callable, Mapping, Optional

from hadronbox import RawResponse

SPEC_RELATIVE = Path("openapi") / "public-v1.json"


def find_spec() -> Optional[Path]:
    """openapi/public-v1.json of the monorepo, or None when the package is used outside it."""
    for parent in Path(__file__).resolve().parents:
        candidate = parent / SPEC_RELATIVE
        if candidate.is_file():
            return candidate
    return None


def load_spec() -> dict[str, Any]:
    path = find_spec()
    if path is None:
        raise FileNotFoundError(str(SPEC_RELATIVE))
    return json.loads(path.read_text(encoding="utf-8"))


def resolve(spec: Mapping[str, Any], schema: Mapping[str, Any]) -> Mapping[str, Any]:
    while "$ref" in schema:
        name = schema["$ref"].rsplit("/", 1)[-1]
        schema = spec["components"]["schemas"][name]
    return schema


def sample(spec: Mapping[str, Any], schema: Mapping[str, Any], depth: int = 0) -> Any:
    """A value that satisfies ``schema`` (examples first), used as the mock answer body."""
    schema = resolve(spec, schema)
    if "allOf" in schema:
        merged: dict[str, Any] = {}
        for part in schema["allOf"]:
            value = sample(spec, part, depth + 1)
            if isinstance(value, dict):
                merged.update(value)
        return merged
    if "example" in schema:
        return schema["example"]
    if "enum" in schema:
        return schema["enum"][0]
    kind = schema.get("type")
    if kind == "string":
        return "2026-11-25T12:00:00.000Z" if schema.get("format") == "date-time" else "text"
    if kind in ("number", "integer"):
        return schema.get("minimum", 1)
    if kind == "boolean":
        return True
    if kind == "array":
        return [sample(spec, schema["items"], depth + 1)] if depth < 8 else []
    if kind == "object" or "properties" in schema:
        return {key: sample(spec, child, depth + 1) for key, child in schema.get("properties", {}).items()}
    return None


class SpecMock:
    """Sender that answers every request with the 2xx answer the spec documents, after checking that the request
    matches a documented operation (method, path, declared query parameters, JSON body with required keys)."""

    def __init__(self, spec: Mapping[str, Any], base_url: str = "https://api.hadronbox.tr/v1") -> None:
        self.spec = spec
        self.base_url = base_url
        self.calls: list[dict[str, Any]] = []
        self.override: Optional[Callable[[dict[str, Any]], Optional[RawResponse]]] = None
        origin = urllib.parse.urlsplit(base_url)
        self._prefix = origin.path.rstrip("/")
        self._routes = []
        for path, item in spec["paths"].items():
            pattern = re.compile("^" + re.sub(r"\\\{[^}]+\\\}", "[^/]+", re.escape(path)) + "$")
            self._routes.append((pattern, path, item))

    def __call__(self, method: str, url: str, headers: Mapping[str, str], body: Optional[bytes], timeout: float) -> RawResponse:
        parts = urllib.parse.urlsplit(url)
        if not url.startswith(self.base_url):
            raise AssertionError(f"request outside the base URL: {url}")
        spec_path = parts.path
        matches = [(path, item) for pattern, path, item in self._routes if pattern.match(spec_path)]
        # Literal segments win over templates (/sandboxes/bulk/pause vs /sandboxes/{id}/pause).
        matches.sort(key=lambda m: m[0].count("{"))
        operation = None
        spec_template = None
        for path, item in matches:
            if method.lower() in item:
                operation, spec_template = item[method.lower()], path
                break
        if operation is None:
            raise AssertionError(f"{method} {spec_path} is not in openapi/public-v1.json")
        query = dict(urllib.parse.parse_qsl(parts.query))
        declared = {p["name"]: p for p in operation.get("parameters", []) if p["in"] == "query"}
        for name in query:
            if name not in declared:
                raise AssertionError(f"undeclared query parameter {name} for {operation['operationId']}")
        for name, param in declared.items():
            if param.get("required") and name not in query:
                raise AssertionError(f"missing required query parameter {name} for {operation['operationId']}")
        request_body = operation.get("requestBody")
        if request_body and "application/octet-stream" in request_body["content"]:
            if headers.get("Content-Type") != "application/octet-stream" or not isinstance(body, bytes):
                raise AssertionError(f"{operation['operationId']} takes an application/octet-stream body")
            parsed_body = None
        else:
            parsed_body = json.loads(body) if body else None
        if request_body and "application/octet-stream" not in request_body["content"]:
            schema = resolve(self.spec, request_body["content"]["application/json"]["schema"])
            if request_body.get("required") and parsed_body is None:
                raise AssertionError(f"missing body for {operation['operationId']}")
            for key in schema.get("required", []):
                if key not in (parsed_body or {}):
                    raise AssertionError(f"body of {operation['operationId']} lacks required {key}")
        elif body and not request_body:
            raise AssertionError(f"{operation['operationId']} takes no body")
        call = {
            "operation_id": operation["operationId"],
            "method": method,
            "url": url,
            "path": spec_path,
            "template": spec_template,
            "query": query,
            "headers": dict(headers),
            "body": parsed_body,
            "timeout": timeout,
        }
        self.calls.append(call)
        if self.override is not None:
            answer = self.override(call)
            if answer is not None:
                return answer
        status = sorted(code for code in operation["responses"] if code.startswith("2"))[0]
        content = operation["responses"][status].get("content", {})
        if "application/json" in content:
            payload = sample(self.spec, content["application/json"]["schema"])
            return RawResponse(int(status), {"content-type": "application/json"}, json.dumps(payload).encode())
        if "text/event-stream" in content:
            return RawResponse(int(status), {"content-type": "text/event-stream"}, b"event: exit\ndata: 0\n\n")
        for binary in ("application/octet-stream", "image/png"):
            if binary in content:
                return RawResponse(int(status), {"content-type": binary}, b"\x00\x01\xff")
        return RawResponse(int(status), {}, b"")

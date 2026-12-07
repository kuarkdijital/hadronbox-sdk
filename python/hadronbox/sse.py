"""Server-Sent Events parsing for the command output stream (``event:`` + ``data:`` lines; ``:`` comments ignored)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import AsyncIterable, AsyncIterator, Iterable, Iterator, List, Mapping, Optional

#: Request header that asks the API for exact output: every ``data`` line is a JSON string. The answer confirms it
#: with the same header; without the confirmation the older ``escaped`` form is in use.
SSE_DATA_ENCODING_HEADER = "X-Sse-Data-Encoding"


@dataclass(frozen=True)
class ServerSentEvent:
    """One event: ``event`` is ``stdout``, ``stderr``, ``exit`` or ``error`` for command output."""

    event: str
    data: str


def stream_encoding(headers: Mapping[str, str]) -> str:
    """``json`` when the answer confirmed the exact encoding, else ``escaped`` (header names lower-cased)."""
    value = headers.get("x-sse-data-encoding")
    return "json" if isinstance(value, str) and value.strip().lower() == "json" else "escaped"


def decode_data(raw: str, encoding: str) -> str:
    """Decode one ``data`` value: ``json`` = a JSON string (exact); ``escaped`` = line breaks written as ``\\n``."""
    if encoding == "escaped":
        return raw.replace("\\n", "\n")
    try:
        value = json.loads(raw)
    except ValueError:
        return raw
    return value if isinstance(value, str) else raw


class SseParser:
    """Incremental parser: feed it lines (without line breaks); it returns an event when a blank line ends one."""

    def __init__(self, encoding: str = "json") -> None:
        self.encoding = encoding
        self._event = "message"
        self._data: List[str] = []

    def feed(self, line: str) -> Optional[ServerSentEvent]:
        if line == "":
            event: Optional[ServerSentEvent] = None
            if self._data:
                event = ServerSentEvent(self._event, decode_data("\n".join(self._data), self.encoding))
            self._event = "message"
            self._data = []
            return event
        if line.startswith(":"):
            return None  # comment, e.g. the ": ping" heartbeat
        field, _, value = line.partition(":")
        if value.startswith(" "):
            value = value[1:]
        if field == "event":
            self._event = value.strip()
        elif field == "data":
            self._data.append(value)
        return None

    def flush(self) -> Optional[ServerSentEvent]:
        """End of stream: an event that was not closed by a blank line."""
        return self.feed("")


def iter_events(lines: Iterable[str], encoding: str = "json") -> Iterator[ServerSentEvent]:
    """Events of a line iterator (e.g. ``StreamResponse.iter_lines()``)."""
    parser = SseParser(encoding)
    for line in lines:
        event = parser.feed(line)
        if event is not None:
            yield event
    last = parser.flush()
    if last is not None:
        yield last


async def aiter_events(lines: AsyncIterable[str], encoding: str = "json") -> AsyncIterator[ServerSentEvent]:
    """Events of an async line iterator (e.g. ``AsyncStreamResponse.aiter_lines()``)."""
    parser = SseParser(encoding)
    async for line in lines:
        event = parser.feed(line)
        if event is not None:
            yield event
    last = parser.flush()
    if last is not None:
        yield last

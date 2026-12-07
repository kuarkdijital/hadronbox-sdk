"""Server-Sent Events parser used by exec."""

from __future__ import annotations

import asyncio
from typing import AsyncIterator, List

from hadronbox import ServerSentEvent, aiter_events, iter_events
from hadronbox.sse import SseParser, decode_data, stream_encoding


def test_events_comments_and_multiline_data() -> None:
    lines = [": ping", "event: stdout", 'data: "a\\nb"', "", "event:stderr", "data:x", "data: y", "", "data: tail"]
    assert list(iter_events(lines)) == [
        ServerSentEvent("stdout", "a\nb"),
        ServerSentEvent("stderr", "x\ny"),
        ServerSentEvent("message", "tail"),  # not closed by a blank line: flushed at the end
    ]


def test_escaped_encoding_and_invalid_json() -> None:
    assert decode_data("a\\nb", "escaped") == "a\nb"
    assert decode_data("not json", "json") == "not json"
    assert decode_data("42", "json") == "42"  # a JSON value that is not a string stays raw
    assert stream_encoding({"x-sse-data-encoding": " JSON "}) == "json"
    assert stream_encoding({}) == "escaped"


def test_blank_lines_without_data_produce_nothing() -> None:
    parser = SseParser()
    assert parser.feed("") is None
    assert parser.feed("event: exit") is None
    assert parser.feed("") is None  # an event without data is dropped
    assert parser.flush() is None


def test_async_events() -> None:
    async def lines() -> AsyncIterator[str]:
        for line in ["event: exit", 'data: "0"', ""]:
            yield line

    async def collect() -> List[ServerSentEvent]:
        return [event async for event in aiter_events(lines())]

    assert asyncio.run(collect()) == [ServerSentEvent("exit", "0")]

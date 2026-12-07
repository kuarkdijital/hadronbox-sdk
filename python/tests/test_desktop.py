"""Desktop automation helpers (kurul Ö8): sandbox.desktop.screenshot() / .action() and the shortcuts, sync and async."""

from __future__ import annotations

import asyncio
import base64
from typing import List

import httpx
import pytest

from hadronbox import AsyncHadronbox, DesktopScreenshot, Hadronbox, HadronboxApiError
from hadronbox.sandbox import png_size

from .fake_api import FakeApi


def sync_client(api: FakeApi) -> Hadronbox:
    sleeps: List[float] = []
    return Hadronbox(
        "hb_live_fake",
        base_url="https://api.hadronbox.tr/v1",
        http_client=httpx.Client(transport=api.transport()),
        sleep=sleeps.append,
    )


def desktop_machine(api: FakeApi, hb: Hadronbox):  # type: ignore[no-untyped-def]
    sbx = hb.create_sandbox("desk-1")
    api.machines[sbx.id]["imageKind"] = "desktop"
    return sbx


def test_screenshot_returns_png_size_and_base64() -> None:
    api = FakeApi()
    with sync_client(api) as hb:
        sbx = desktop_machine(api, hb)
        shot = sbx.desktop.screenshot()
        assert isinstance(shot, DesktopScreenshot)
        assert (shot.width, shot.height) == (1280, 800)
        assert base64.b64decode(shot.base64()) == shot.data
        assert api.requests[-1].url.path == "/v1/sandboxes/sbx_1/desktop/screenshot"
        assert "scale" not in api.requests[-1].url.params
        sbx.desktop.screenshot(scale=50)
        assert api.requests[-1].url.params["scale"] == "50"


def test_actions_send_the_documented_bodies() -> None:
    api = FakeApi()
    with sync_client(api) as hb:
        sbx = desktop_machine(api, hb)
        assert sbx.desktop.click(10, 20).action == "click"
        sbx.desktop.click(button="right")
        sbx.desktop.double_click(1, 2)
        sbx.desktop.click(3, 4, clicks=3)
        sbx.desktop.move(5, 6)
        sbx.desktop.drag((1, 2), (3, 4))
        sbx.desktop.type("merhaba")
        sbx.desktop.key("ctrl+l")
        sbx.desktop.scroll("down", amount=5, x=7, y=8)
        sbx.desktop.wait(500)
        assert sbx.desktop.cursor_position() == (11, 22)
        sbx.desktop.action("middle_click")
        assert api.desktop_actions == [
            {"action": "click", "x": 10, "y": 20},
            {"action": "right_click"},
            {"action": "double_click", "x": 1, "y": 2},
            {"action": "triple_click", "x": 3, "y": 4},
            {"action": "move", "x": 5, "y": 6},
            {"action": "drag", "startX": 1, "startY": 2, "x": 3, "y": 4},
            {"action": "type", "text": "merhaba"},
            {"action": "key", "keys": "ctrl+l"},
            {"action": "scroll", "direction": "down", "x": 7, "y": 8, "amount": 5},
            {"action": "wait", "durationMs": 500},
            {"action": "cursor_position"},
            {"action": "middle_click"},
        ]
        with pytest.raises(ValueError):
            sbx.desktop.click(1)


def test_terminal_machine_answers_desktop_not_available() -> None:
    api = FakeApi()
    with sync_client(api) as hb:
        sbx = hb.create_sandbox("term-1")
        with pytest.raises(HadronboxApiError) as caught:
            sbx.desktop.screenshot()
        assert (caught.value.status, caught.value.code) == (409, "DESKTOP_NOT_AVAILABLE")


def test_png_size_refuses_other_bytes() -> None:
    with pytest.raises(ValueError):
        png_size(b"not a png at all, sorry!!")


def test_async_desktop() -> None:
    api = FakeApi()

    async def scenario() -> None:
        async with AsyncHadronbox(
            "hb_live_fake",
            base_url="https://api.hadronbox.tr/v1",
            http_client=httpx.AsyncClient(transport=api.transport()),
        ) as hb:
            sbx = await hb.create_sandbox("desk-1")
            api.machines[sbx.id]["imageKind"] = "desktop"
            shot = await sbx.desktop.screenshot(scale=25)
            assert (shot.width, shot.height) == (1280, 800)
            await sbx.desktop.click(1, 2)
            await sbx.desktop.type("a")
            await sbx.desktop.key("Return")
            await sbx.desktop.scroll("up")
            assert await sbx.desktop.cursor_position() == (11, 22)

    asyncio.run(scenario())
    assert api.desktop_actions == [
        {"action": "click", "x": 1, "y": 2},
        {"action": "type", "text": "a"},
        {"action": "key", "keys": "Return"},
        {"action": "scroll", "direction": "up"},
        {"action": "cursor_position"},
    ]

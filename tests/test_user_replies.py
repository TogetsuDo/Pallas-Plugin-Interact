from __future__ import annotations

import importlib
import sys
import types
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

pkg = types.ModuleType("interact")
pkg.__path__ = [str(Path(__file__).resolve().parents[1])]
sys.modules.setdefault("interact", pkg)
handlers = importlib.import_module("interact.handlers")


class Finished(Exception):
    pass


class FakeGroupMessageEvent(SimpleNamespace):
    pass


def _title_event(text: str) -> FakeGroupMessageEvent:
    return FakeGroupMessageEvent(
        group_id=100,
        user_id=42,
        message=[SimpleNamespace(type="text", data={"text": text})],
    )


def _title_ctx(bot) -> SimpleNamespace:
    sent: list[object] = []

    async def finish(message=None, **_kwargs):
        sent.append(message)
        raise Finished

    return SimpleNamespace(
        bot=bot, event=_title_event("/群头衔"), finish=finish, sent=sent
    )


@pytest.mark.asyncio
async def test_poke_without_images_stays_silent(monkeypatch) -> None:
    config = SimpleNamespace(enable_poke_reply=True, poke_group_ids=[100])
    monkeypatch.setattr(handlers, "get_config", lambda: config)
    monkeypatch.setattr(handlers, "poke_image_candidates", list)
    bot = SimpleNamespace(self_id="1", send=AsyncMock())
    event = SimpleNamespace(target_id="1", self_id="1", group_id=100)

    await handlers.handle_poke_reply(bot, event)

    bot.send.assert_not_awaited()


@pytest.mark.asyncio
async def test_poke_send_failure_uses_short_reply(monkeypatch, tmp_path) -> None:
    image = tmp_path / "poke.png"
    image.write_bytes(b"fake-image")
    config = SimpleNamespace(enable_poke_reply=True, poke_group_ids=[100])
    monkeypatch.setattr(handlers, "get_config", lambda: config)
    monkeypatch.setattr(handlers, "poke_image_candidates", lambda: [image])
    calls: list[object] = []

    async def send(_event, message):
        calls.append(message)
        if len(calls) <= 2:
            raise RuntimeError("send failed")

    bot = SimpleNamespace(self_id="1", send=send)
    event = SimpleNamespace(target_id="1", self_id="1", group_id=100)

    await handlers.handle_poke_reply(bot, event)

    assert calls[-1] == "图没发出去，稍后再戳试试。"


@pytest.mark.asyncio
async def test_title_requires_content_and_group_owner_bot(monkeypatch) -> None:
    monkeypatch.setattr(
        handlers, "get_config", lambda: SimpleNamespace(enable_special_title=True)
    )
    monkeypatch.setattr(handlers, "GroupMessageEvent", FakeGroupMessageEvent)
    bot = SimpleNamespace(
        self_id="1", call_api=AsyncMock(return_value={"role": "member"})
    )

    empty = _title_ctx(bot)
    with pytest.raises(Finished):
        await handlers.handle_set_special_title(empty)
    assert empty.sent == ["请写上头衔，例如：/群头衔 冲锋队长；设置他人时请 @对方。"]

    event = _title_event("/群头衔 冲锋队长")
    sent: list[object] = []

    async def finish(message=None, **_kwargs):
        sent.append(message)
        raise Finished

    ctx = SimpleNamespace(bot=bot, event=event, finish=finish)
    with pytest.raises(Finished):
        await handlers.handle_set_special_title(ctx)
    assert sent == ["这个群的牛牛不是群主，设置不了头衔。"]
    bot.call_api.assert_awaited_once_with(
        "get_group_member_info",
        group_id=100,
        user_id=1,
        no_cache=True,
    )

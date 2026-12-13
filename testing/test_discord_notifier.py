import pytest

from src import discord_notifier


class FakeResponse:
    def raise_for_status(self):
        pass


def test_send_discord_message(monkeypatch):
    calls = {}

    def fake_post(url, json, timeout):
        calls.update(url=url, json=json, timeout=timeout)
        return FakeResponse()

    monkeypatch.setattr(discord_notifier.requests, "post", fake_post)
    discord_notifier.send_discord_message("hello", webhook_url="https://example.test/hook")
    assert calls == {"url": "https://example.test/hook", "json": {"content": "hello"}, "timeout": 10}


def test_send_discord_message_missing_url(monkeypatch):
    monkeypatch.delenv("DISCORD_WEBHOOK_URL", raising=False)
    with pytest.raises(ValueError):
        discord_notifier.send_discord_message("hello")

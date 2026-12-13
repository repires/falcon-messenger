"""Tests for URL normalization in config (trailing-newline regression)."""

import pytest

from falcon_messenger.config import (
    DiscordConfig,
    FalconEndpointConfig,
    Settings,
    normalize_url,
)

WEBHOOK = "https://discord.com/api/webhooks/123/abc"


def test_discord_webhook_trailing_newline_stripped():
    cfg = DiscordConfig(webhook_url=WEBHOOK + "\n")
    assert cfg.webhook_url == WEBHOOK
    assert cfg.is_configured


def test_discord_webhook_surrounding_whitespace_stripped():
    cfg = DiscordConfig(webhook_url=f"  {WEBHOOK}  \r\n")
    assert cfg.webhook_url == WEBHOOK


def test_endpoint_url_newline_stripped():
    cfg = FalconEndpointConfig(endpoint_url="https://example.com/feed\n")
    assert cfg.endpoint_url == "https://example.com/feed"


def test_settings_from_env_strips_newline(monkeypatch):
    monkeypatch.setenv("FALCON_DISCORD_WEBHOOK_URL", WEBHOOK + "\n")
    monkeypatch.setenv("FALCON_ENDPOINT_URL", "https://example.com/feed\n")
    settings = Settings.from_env()
    assert settings.discord.webhook_url == WEBHOOK
    assert settings.falcon_endpoint.endpoint_url == "https://example.com/feed"


def test_blank_url_becomes_none():
    assert DiscordConfig(webhook_url=" \n ").webhook_url is None
    assert normalize_url(None, "X") is None
    assert normalize_url("", "X") is None


@pytest.mark.parametrize(
    "bad",
    [
        "https://discord.com/api/webhooks/1/a b",  # embedded space
        "https://discord.com/api/webhooks/1/a\tb",  # embedded tab
        "ftp://example.com/x",  # non-http scheme
        "https:///path-only",  # missing host
        "not-a-url",
    ],
)
def test_invalid_urls_raise(bad):
    with pytest.raises(ValueError):
        normalize_url(bad, "FALCON_DISCORD_WEBHOOK_URL")


def test_legacy_super_signal_source_still_formats():
    from falcon_messenger.formatters.super_signal import SuperSignalFormatter

    fmt = SuperSignalFormatter()
    assert fmt.can_handle({"source": "sangre-signal"})
    assert fmt.can_handle({"source": "super-signal"})
    assert not fmt.can_handle({"source": "other"})

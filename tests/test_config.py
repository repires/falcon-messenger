"""Tests for config URL/credential normalization (issue #1)."""

import pytest

from falcon_messenger.config import (
    BlueskyConfig,
    DiscordConfig,
    FalconEndpointConfig,
    Settings,
    normalize_url,
)
from falcon_messenger.formatters import SuperSignalFormatter
from falcon_messenger.recommendations import RecommendationsScheduler

WEBHOOK = "https://discord.com/api/webhooks/123456/test-token"


def test_webhook_trailing_newline_stripped_from_env(tmp_path, monkeypatch):
    monkeypatch.setenv("FALCON_DISCORD_WEBHOOK_URL", WEBHOOK + "\n")
    settings = Settings.from_env(env_file=tmp_path / "missing.env")
    assert settings.discord.webhook_url == WEBHOOK
    assert settings.discord.is_configured


@pytest.mark.parametrize("suffix", ["\r\n", "  ", " \n", "\t\n"])
def test_webhook_surrounding_whitespace_stripped(suffix):
    assert DiscordConfig(webhook_url=WEBHOOK + suffix).webhook_url == WEBHOOK


def test_blank_webhook_counts_as_unset():
    config = DiscordConfig(webhook_url="  \n")
    assert config.webhook_url is None
    assert not config.is_configured


def test_embedded_newline_rejected():
    bad = WEBHOOK[:30] + "\n" + WEBHOOK[30:]
    with pytest.raises(ValueError, match="FALCON_DISCORD_WEBHOOK_URL"):
        DiscordConfig(webhook_url=bad)


@pytest.mark.parametrize(
    "url", ["ftp://example.com/hook", "not-a-url", "discord.com/api/webhooks/x"]
)
def test_non_http_url_rejected(url):
    with pytest.raises(ValueError):
        normalize_url(url, "FALCON_DISCORD_WEBHOOK_URL")


def test_normalize_url_none_and_empty():
    assert normalize_url(None, "X") is None
    assert normalize_url("", "X") is None
    assert normalize_url("  \n", "X") is None


def test_endpoint_url_stripped():
    config = FalconEndpointConfig(endpoint_url="https://falcon.example.com/api\n")
    assert config.endpoint_url == "https://falcon.example.com/api"
    assert config.is_configured


def test_bluesky_credentials_stripped():
    config = BlueskyConfig(handle="user.bsky.social\n", app_password="secret \n")
    assert config.handle == "user.bsky.social"
    assert config.app_password == "secret"
    assert config.is_configured


def test_bluesky_blank_credentials_unset():
    config = BlueskyConfig(handle="\n", app_password="  ")
    assert config.handle is None
    assert config.app_password is None
    assert not config.is_configured


def test_formatter_accepts_sangre_and_legacy_super_signal():
    formatter = SuperSignalFormatter()
    assert formatter.can_handle({"source": "sangre-signal"})
    assert formatter.can_handle({"source": "super-signal"})
    assert not formatter.can_handle({"source": "other-app"})
    assert not formatter.can_handle(None)
    assert not formatter.can_handle({})


def test_scheduler_normalizes_webhook_url():
    scheduler = RecommendationsScheduler(
        None, WEBHOOK + "\n", check_finviz=False, track_posted=False
    )
    assert scheduler.discord_webhook_url == WEBHOOK
    scheduler_none = RecommendationsScheduler(
        None, None, check_finviz=False, track_posted=False
    )
    assert scheduler_none.discord_webhook_url is None

"""Tests for whitespace-tolerant config loading and target URL validation."""

import logging

from falcon_messenger.config import DiscordConfig, FalconEndpointConfig, Settings

WEBHOOK = "https://discord.com/api/webhooks/123456/test-token"
ENDPOINT = "https://falcon.example.com/api/recommendations"


def test_webhook_url_newline_is_stripped():
    """A secret written with echo carries a trailing newline; it must not reach httpx."""
    assert DiscordConfig(webhook_url=WEBHOOK + "\n").webhook_url == WEBHOOK


def test_blank_webhook_url_counts_as_unset():
    config = DiscordConfig(webhook_url="  \n")
    assert config.webhook_url is None
    assert not config.is_configured


def test_endpoint_url_is_stripped():
    config = FalconEndpointConfig(endpoint_url=" " + ENDPOINT + "\r\n")
    assert config.endpoint_url == ENDPOINT


def test_env_webhook_url_newline_is_stripped(monkeypatch, tmp_path):
    monkeypatch.setenv("FALCON_DISCORD_WEBHOOK_URL", WEBHOOK + "\n")
    settings = Settings.from_env(env_file=str(tmp_path / "missing.env"))
    assert settings.discord.webhook_url == WEBHOOK
    assert settings.validate_targets() == []


def test_validate_targets_accepts_usable_urls():
    settings = Settings(
        discord=DiscordConfig(webhook_url=WEBHOOK),
        falcon_endpoint=FalconEndpointConfig(endpoint_url=ENDPOINT),
    )
    assert settings.validate_targets() == []


def test_validate_targets_reports_malformed_urls(caplog):
    settings = Settings(
        discord=DiscordConfig(webhook_url="discord webhook"),
        falcon_endpoint=FalconEndpointConfig(endpoint_url="ftp://host/list"),
    )
    with caplog.at_level(logging.ERROR, logger="falcon_messenger.config"):
        problems = settings.validate_targets()

    assert problems == [
        "discord URL is not usable: 'discord webhook'",
        "falcon_endpoint URL is not usable: 'ftp://host/list'",
    ]
    assert "discord URL is not usable" in caplog.text


def test_unconfigured_targets_report_no_problem():
    assert Settings().validate_targets() == []

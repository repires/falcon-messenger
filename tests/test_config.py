"""Tests for configuration whitespace stripping."""

import pytest

from falcon_messenger.config import BlueskyConfig, DiscordConfig, FalconEndpointConfig, Settings


class TestConfigWhitespaceStripping:
    """Tests that config values strip whitespace on initialization."""

    def test_discord_config_strips_webhook_url(self):
        """DiscordConfig should strip whitespace from webhook_url."""
        config = DiscordConfig(webhook_url="  https://discord.com/api/webhooks/123/token  ")
        assert config.webhook_url == "https://discord.com/api/webhooks/123/token"

    def test_discord_config_strips_newline_from_webhook_url(self):
        """DiscordConfig should strip trailing newline from webhook_url (issue #1)."""
        config = DiscordConfig(webhook_url="https://discord.com/api/webhooks/123/token\n")
        assert config.webhook_url == "https://discord.com/api/webhooks/123/token"

    def test_discord_config_strips_crlf_from_webhook_url(self):
        """DiscordConfig should strip CRLF from webhook_url."""
        config = DiscordConfig(webhook_url="https://discord.com/api/webhooks/123/token\r\n")
        assert config.webhook_url == "https://discord.com/api/webhooks/123/token"

    def test_discord_config_none_unchanged(self):
        """DiscordConfig with None webhook_url should remain None."""
        config = DiscordConfig(webhook_url=None)
        assert config.webhook_url is None

    def test_discord_config_empty_string_unchanged(self):
        """DiscordConfig with empty string webhook_url should remain empty."""
        config = DiscordConfig(webhook_url="")
        assert config.webhook_url == ""

    def test_bluesky_config_strips_handle(self):
        """BlueskyConfig should strip whitespace from handle."""
        config = BlueskyConfig(handle="  test.bsky.social  ", app_password="password")
        assert config.handle == "test.bsky.social"

    def test_bluesky_config_strips_app_password(self):
        """BlueskyConfig should strip whitespace from app_password."""
        config = BlueskyConfig(handle="test.bsky.social", app_password="  password  ")
        assert config.app_password == "password"

    def test_falcon_endpoint_config_strips_endpoint_url(self):
        """FalconEndpointConfig should strip whitespace from endpoint_url."""
        config = FalconEndpointConfig(endpoint_url="  https://api.example.com/endpoint  ")
        assert config.endpoint_url == "https://api.example.com/endpoint"

    def test_falcon_endpoint_config_strips_newline_from_endpoint_url(self):
        """FalconEndpointConfig should strip trailing newline from endpoint_url."""
        config = FalconEndpointConfig(endpoint_url="https://api.example.com/endpoint\n")
        assert config.endpoint_url == "https://api.example.com/endpoint"


class TestSettingsFromEnv:
    """Tests for Settings.from_env() with whitespace handling."""

    @pytest.mark.asyncio
    async def test_settings_from_env_strips_discord_webhook(self, monkeypatch, tmp_path):
        """Settings.from_env should strip whitespace from Discord webhook URL."""
        env_file = tmp_path / ".env"
        env_file.write_text(
            "FALCON_DISCORD_WEBHOOK_URL=https://discord.com/api/webhooks/123/token\n\n"
        )
        settings = Settings.from_env(env_file)
        assert settings.discord.webhook_url == "https://discord.com/api/webhooks/123/token"

    @pytest.mark.asyncio
    async def test_settings_from_env_strips_bluesky_handle(self, monkeypatch, tmp_path):
        """Settings.from_env should strip whitespace from Bluesky handle."""
        env_file = tmp_path / ".env"
        env_file.write_text(
            "FALCON_BLUESKY_HANDLE=  test.bsky.social  \n"
            "FALCON_BLUESKY_APP_PASSWORD=password\n"
        )
        settings = Settings.from_env(env_file)
        assert settings.bluesky.handle == "test.bsky.social"

    @pytest.mark.asyncio
    async def test_settings_from_env_strips_falcon_endpoint(self, monkeypatch, tmp_path):
        """Settings.from_env should strip whitespace from Falcon endpoint URL."""
        env_file = tmp_path / ".env"
        env_file.write_text(
            "FALCON_ENDPOINT_URL=https://api.example.com/endpoint\n\n"
        )
        settings = Settings.from_env(env_file)
        assert settings.falcon_endpoint.endpoint_url == "https://api.example.com/endpoint"

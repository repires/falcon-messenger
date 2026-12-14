"""Tests for configuration parsing and validation."""

from pathlib import Path

from falcon_messenger.config import DiscordConfig, Settings


class TestDiscordConfig:
    """Tests for DiscordConfig whitespace handling."""

    def test_validate_url_clean(self):
        """A clean URL validates."""
        config = DiscordConfig(webhook_url="https://discord.com/api/webhooks/123/abc")
        assert config.validate_url() is True

    def test_validate_url_none(self):
        """An unset webhook URL validates."""
        assert DiscordConfig().validate_url() is True

    def test_validate_url_rejects_whitespace(self):
        """Any whitespace inside the URL is invalid."""
        url_with_newline = "https://discord.com/api/webhooks/1\n"
        url_with_space = " https://discord.com "
        assert DiscordConfig(webhook_url=url_with_newline).validate_url() is False
        assert DiscordConfig(webhook_url=url_with_space).validate_url() is False

    def test_is_configured_false_for_whitespace_only(self):
        """A URL that is only whitespace is not configured."""
        assert DiscordConfig(webhook_url="\n").is_configured is False

    def test_is_configured_true_for_real_url(self):
        """A real URL is configured."""
        config = DiscordConfig(webhook_url="https://discord.com/api/webhooks/1/abc")
        assert config.is_configured is True


class TestSettingsFromEnv:
    """Tests for Settings.from_env stripping whitespace from the webhook URL."""

    def test_from_env_strips_trailing_newline(self, tmp_path: Path, monkeypatch):
        """A webhook URL with a trailing newline is stripped on load."""
        monkeypatch.setenv(
            "FALCON_DISCORD_WEBHOOK_URL", "https://discord.com/api/webhooks/1/abc\n"
        )
        settings = Settings.from_env(env_file=tmp_path / "nonexistent.env")
        assert settings.discord.webhook_url == "https://discord.com/api/webhooks/1/abc"

    def test_from_env_strips_leading_and_trailing_whitespace(self, tmp_path: Path, monkeypatch):
        """Leading and trailing whitespace is stripped on load."""
        monkeypatch.setenv(
            "FALCON_DISCORD_WEBHOOK_URL",
            "\n  https://discord.com/api/webhooks/1/abc  \n",
        )
        settings = Settings.from_env(env_file=tmp_path / "nonexistent.env")
        assert settings.discord.webhook_url == "https://discord.com/api/webhooks/1/abc"

    def test_from_env_unset_webhook_is_unconfigured(self, tmp_path: Path, monkeypatch):
        """An unset webhook env var leaves Discord unconfigured."""
        monkeypatch.delenv("FALCON_DISCORD_WEBHOOK_URL", raising=False)
        settings = Settings.from_env(env_file=tmp_path / "nonexistent.env")
        assert settings.discord.webhook_url == ""
        assert settings.discord.is_configured is False

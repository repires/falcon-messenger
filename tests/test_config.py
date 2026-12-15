"""Tests for configuration helpers: env stripping and URL validation."""

import os
from unittest.mock import patch

import pytest

from falcon_messenger.config import Settings, _env, _is_valid_url


class TestEnv:
    def test_strips_trailing_newline(self):
        with patch.dict(os.environ, {"FALCON_DISCORD_WEBHOOK_URL": "https://discord.com/hooks/abc\n"}):
            assert _env("FALCON_DISCORD_WEBHOOK_URL") == "https://discord.com/hooks/abc"

    def test_strips_surrounding_whitespace(self):
        with patch.dict(os.environ, {"FOO": "  bar  "}):
            assert _env("FOO") == "bar"

    def test_blank_treated_as_unset(self):
        with patch.dict(os.environ, {"FOO": "   \n\t "}, clear=True):
            assert _env("FOO") is None

    def test_unset_returns_default(self):
        with patch.dict(os.environ, clear=True):
            assert _env("MISSING_KEY", "default") == "default"


class TestValidUrl:
    def test_http_valid(self):
        assert _is_valid_url("http://example.com") is True

    def test_https_valid(self):
        assert _is_valid_url("https://discord.com/api/webhooks/123/abc") is True

    def test_missing_scheme_invalid(self):
        assert _is_valid_url("discord.com/hooks/abc") is False

    def test_ftp_invalid(self):
        assert _is_valid_url("ftp://example.com") is False

    def test_empty_invalid(self):
        assert _is_valid_url("") is False


def test_from_env_raises_on_invalid_webhook():
    with patch.dict(os.environ, {"FALCON_DISCORD_WEBHOOK_URL": "not a url\n"}, clear=True):
        with pytest.raises(ValueError, match="Invalid FALCON_DISCORD_WEBHOOK_URL"):
            Settings.from_env()

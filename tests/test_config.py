import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from falcon_messenger.config import _env


def test_env_strips_whitespace(monkeypatch):
    monkeypatch.setenv("FALCON_TEST_URL", "  https://example.com/webhook  ")
    assert _env("FALCON_TEST_URL") == "https://example.com/webhook"


def test_env_strips_newline(monkeypatch):
    monkeypatch.setenv("FALCON_TEST_URL", "https://example.com/webhook\n")
    assert _env("FALCON_TEST_URL") == "https://example.com/webhook"


def test_env_strips_carriage_return(monkeypatch):
    monkeypatch.setenv("FALCON_TEST_URL", "https://example.com/webhook\r")
    assert _env("FALCON_TEST_URL") == "https://example.com/webhook"


def test_env_strips_crlf(monkeypatch):
    monkeypatch.setenv("FALCON_TEST_URL", "https://example.com/webhook\r\n")
    assert _env("FALCON_TEST_URL") == "https://example.com/webhook"


def test_env_returns_none_for_unset(monkeypatch):
    monkeypatch.delenv("FALCON_TEST_UNSET", raising=False)
    assert _env("FALCON_TEST_UNSET") is None


def test_env_returns_none_for_blank(monkeypatch):
    monkeypatch.setenv("FALCON_TEST_BLANK", "   ")
    assert _env("FALCON_TEST_BLANK") is None


def test_env_returns_none_for_just_newline(monkeypatch):
    monkeypatch.setenv("FALCON_TEST_NL", "\n")
    assert _env("FALCON_TEST_NL") is None

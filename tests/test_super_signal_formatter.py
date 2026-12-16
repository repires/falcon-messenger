"""Tests for the sangre-signal formatter's source detection."""

from falcon_messenger.formatters import SuperSignalFormatter

META = {"source": "sangre-signal", "ticker": "AAPL"}
LEGACY_META = {"source": "super-signal", "ticker": "AAPL"}


def test_handles_sangre_signal_alerts():
    """sangre-signal is the current name of the alert tool."""
    assert SuperSignalFormatter().can_handle(META)


def test_handles_legacy_super_signal_alerts():
    """Clients still sending the old source keep their formatting."""
    assert SuperSignalFormatter().can_handle(LEGACY_META)


def test_sangre_signal_alert_is_formatted():
    """A sangre-signal alert gets the structured layout documented in the README."""
    formatted = SuperSignalFormatter().format("Stock alert", META)
    assert "AAPL" in formatted

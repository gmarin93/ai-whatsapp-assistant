
import pytest

from app.services.n8n_message_scope import resolve_n8n_message_id


def test_legacy_mode_preserves_original_message_id():
    """Preserve existing Redis keys when scoping is disabled."""
    result = resolve_n8n_message_id(
        "wamid.001",
        "111111111",
        scoped_enabled=False,
    )

    assert result == "wamid.001"


def test_scoped_mode_includes_channel():
    """Use channel-specific identifiers when scoping is enabled."""
    result = resolve_n8n_message_id(
        "wamid.001",
        "111111111",
        scoped_enabled=True,
    )

    assert result == "111111111:wamid.001"


def test_different_channels_are_isolated():
    """Prevent channels from sharing deduplication identifiers."""
    first = resolve_n8n_message_id(
        "wamid.001", "111111111", True
    )
    second = resolve_n8n_message_id(
        "wamid.001", "222222222", True
    )

    assert first != second


def test_missing_message_id_is_rejected():
    """Reject messages without an identifier."""
    with pytest.raises(ValueError):
        resolve_n8n_message_id("", "111111111", True)


def test_legacy_mode_supports_missing_channel():
    """Maintain compatibility with old message jobs."""
    result = resolve_n8n_message_id(
        "wamid.001",
        None,
        scoped_enabled=False,
    )

    assert result == "wamid.001"

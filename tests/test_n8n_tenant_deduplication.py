
import pytest

from app.services.n8n_deduplication import get_scoped_message_id


def test_different_channels_have_different_message_ids():
    """Keep the same Meta message ID isolated across channels."""
    first = get_scoped_message_id(
        "wamid.001",
        "111111111",
    )
    second = get_scoped_message_id(
        "wamid.001",
        "222222222",
    )

    assert first != second


def test_same_channel_produces_same_message_id():
    """Use a stable identifier for repeated messages."""
    first = get_scoped_message_id("wamid.001", "111111111")
    second = get_scoped_message_id("wamid.001", "111111111")

    assert first == second


def test_legacy_message_id_is_preserved():
    """Maintain compatibility with legacy identifiers."""
    assert get_scoped_message_id("wamid.001") == "wamid.001"


def test_missing_channel_value_is_rejected():
    """Reject an empty channel identifier."""
    with pytest.raises(ValueError):
        get_scoped_message_id("wamid.001", "  ")


from app.services.n8n_deduplication import get_scoped_message_id


def resolve_n8n_message_id(
    message_id: str,
    phone_number_id: str | None,
    scoped_enabled: bool = False,
) -> str:
    """Select the n8n deduplication key using the configured mode."""
    if not message_id or not message_id.strip():
        raise ValueError("Message ID is required")

    normalized_message_id = message_id.strip()

    if not scoped_enabled:
        return normalized_message_id

    return get_scoped_message_id(
        normalized_message_id,
        phone_number_id,
    )

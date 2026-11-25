
from dataclasses import dataclass
from collections.abc import Callable, Awaitable


@dataclass(frozen=True)
class MetaCredentials:
    phone_number_id: str
    access_token: str


class MetaCredentialResolver:
    """Resolve Meta credentials using an authorized channel reference."""

    def __init__(
        self,
        secret_provider: Callable[[str], Awaitable[str]],
    ) -> None:
        self.secret_provider = secret_provider

    async def resolve(
        self,
        phone_number_id: str,
        credential_reference: str,
    ) -> MetaCredentials:
        """Retrieve credentials for a specific WhatsApp channel."""
        if not phone_number_id or not phone_number_id.strip():
            raise ValueError("WhatsApp phone number ID is required")

        if not credential_reference or not credential_reference.strip():
            raise ValueError("Credential reference is required")

        access_token = await self.secret_provider(
            credential_reference.strip()
        )

        if not access_token or not access_token.strip():
            raise ValueError("Meta access token is unavailable")

        return MetaCredentials(
            phone_number_id=phone_number_id.strip(),
            access_token=access_token,
        )


from app.services.meta_credential_resolver import (
    MetaCredentialResolver,
    MetaCredentials,
)
from app.services.tenant_registry import TenantRegistry


class TenantMetaCredentials:
    """Resolve Meta credentials for registered WhatsApp channels."""

    def __init__(
        self,
        tenant_registry: TenantRegistry,
        credential_resolver: MetaCredentialResolver,
    ) -> None:
        self.tenant_registry = tenant_registry
        self.credential_resolver = credential_resolver

    async def resolve(
        self,
        phone_number_id: str | None,
    ) -> MetaCredentials | None:
        """Resolve credentials only for active registered channels."""
        if not phone_number_id or not phone_number_id.strip():
            return None

        normalized_phone_id = phone_number_id.strip()

        credential_reference = (
            await self.tenant_registry.get_credential_reference(
                normalized_phone_id
            )
        )

        if credential_reference is None:
            return None

        return await self.credential_resolver.resolve(
            phone_number_id=normalized_phone_id,
            credential_reference=credential_reference,
        )

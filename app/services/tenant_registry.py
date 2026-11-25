
import asyncpg

from app.services.tenant_resolver import Tenant


class TenantRegistry:
    """Retrieve registered WhatsApp tenants from PostgreSQL."""

    def __init__(self, pool: asyncpg.Pool) -> None:
        self.pool = pool

    async def get_by_phone_number_id(
        self,
        phone_number_id: str | None,
    ) -> Tenant | None:
        """Find an active tenant associated with an active WhatsApp channel."""
        if not phone_number_id or not phone_number_id.strip():
            return None

        query = """
            SELECT
                t.id AS tenant_id,
                c.phone_number_id
            FROM whatsapp_channels AS c
            JOIN tenants AS t ON t.id = c.tenant_id
            WHERE c.phone_number_id = $1
              AND c.status = 'active'
              AND t.status = 'active'
        """

        row = await self.pool.fetchrow(
            query,
            phone_number_id.strip(),
        )

        if row is None:
            return None

        return Tenant(
            tenant_id=str(row["tenant_id"]),
            phone_number_id=row["phone_number_id"],
        )

    async def get_credential_reference(
        self,
        phone_number_id: str | None,
    ) -> str | None:
        """Retrieve the secret reference for an active WhatsApp channel."""
        if not phone_number_id or not phone_number_id.strip():
            return None

        query = """
            SELECT c.credential_reference
            FROM whatsapp_channels AS c
            JOIN tenants AS t ON t.id = c.tenant_id
            WHERE c.phone_number_id = $1
              AND c.status = 'active'
              AND t.status = 'active'
        """

        row = await self.pool.fetchrow(
            query,
            phone_number_id.strip(),
        )

        if row is None:
            return None

        reference = row["credential_reference"]

        if not reference or not reference.strip():
            return None

        return reference.strip()

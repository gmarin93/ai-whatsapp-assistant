
from dataclasses import dataclass

from app.config import Settings


@dataclass(frozen=True)
class Tenant:
    """Represent a business associated with a WhatsApp channel."""
    tenant_id: str
    phone_number_id: str


class TenantResolver:
    """Resolve businesses from registered WhatsApp channels."""

    def __init__(
        self,
        settings: Settings,
        tenants: list[Tenant] | None = None,
    ) -> None:
        self.settings = settings
        self.tenants: dict[str, Tenant] = {}

        if tenants is not None:
            for tenant in tenants:
                phone_number_id = tenant.phone_number_id.strip()

                if not phone_number_id:
                    raise ValueError(
                        "WhatsApp phone number ID is required"
                    )

                if phone_number_id in self.tenants:
                    raise ValueError(
                        f"Duplicate WhatsApp phone number ID: {phone_number_id}"
                    )

                self.tenants[phone_number_id] = tenant

        else:
            configured_id = settings.whatsapp_phone_number_id.strip()

            if configured_id:
                self.tenants[configured_id] = Tenant(
                    tenant_id="default",
                    phone_number_id=configured_id,
                )

    def resolve(
        self,
        phone_number_id: str | None,
    ) -> Tenant | None:
        """Return the tenant registered for a WhatsApp channel."""
        if not phone_number_id:
            return None

        return self.tenants.get(phone_number_id.strip())

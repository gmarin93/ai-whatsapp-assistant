
from unittest.mock import AsyncMock, MagicMock, patch

import pytest
from fastapi import HTTPException

from app.services.tenant_registry import TenantRegistry
from app.services.tenant_resolver import Tenant


@pytest.mark.asyncio
async def test_postgres_registry_accepts_registered_channel():
    """Resolve a registered WhatsApp channel from PostgreSQL."""
    pool = AsyncMock()
    registry = TenantRegistry(pool)

    pool.fetchrow.return_value = {
        "tenant_id": "company-a-uuid",
        "phone_number_id": "111111111",
    }

    tenant = await registry.get_by_phone_number_id("111111111")

    assert tenant is not None
    assert tenant.tenant_id == "company-a-uuid"
    assert tenant.phone_number_id == "111111111"


@pytest.mark.asyncio
async def test_postgres_registry_rejects_unknown_channel():
    """Reject WhatsApp channels absent from PostgreSQL."""
    pool = AsyncMock()
    pool.fetchrow.return_value = None

    registry = TenantRegistry(pool)

    tenant = await registry.get_by_phone_number_id("999999999")

    assert tenant is None

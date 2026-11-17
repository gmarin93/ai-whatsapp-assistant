
from unittest.mock import AsyncMock

import pytest

from app.services.tenant_registry import TenantRegistry


@pytest.mark.asyncio
async def test_get_active_tenant_by_phone_number_id():
    """Return the tenant associated with an active channel."""
    pool = AsyncMock()
    pool.fetchrow.return_value = {
        "tenant_id": "company-a-uuid",
        "phone_number_id": "111111111",
    }

    registry = TenantRegistry(pool)

    tenant = await registry.get_by_phone_number_id("111111111")

    assert tenant is not None
    assert tenant.tenant_id == "company-a-uuid"
    assert tenant.phone_number_id == "111111111"

    pool.fetchrow.assert_awaited_once()

    query, phone_number_id = pool.fetchrow.await_args.args

    assert "t.status = 'active'" in query
    assert "c.status = 'active'" in query
    assert phone_number_id == "111111111"


@pytest.mark.asyncio
async def test_get_unknown_tenant():
    """Return None when the WhatsApp channel is not registered."""
    pool = AsyncMock()
    pool.fetchrow.return_value = None

    registry = TenantRegistry(pool)

    tenant = await registry.get_by_phone_number_id("999999999")

    assert tenant is None
    pool.fetchrow.assert_awaited_once()


@pytest.mark.asyncio
async def test_reject_missing_phone_number_id():
    """Avoid database queries for missing channel identifiers."""
    pool = AsyncMock()
    registry = TenantRegistry(pool)

    assert await registry.get_by_phone_number_id(None) is None
    assert await registry.get_by_phone_number_id("") is None
    assert await registry.get_by_phone_number_id("   ") is None

    pool.fetchrow.assert_not_awaited()


@pytest.mark.asyncio
async def test_normalize_phone_number_id():
    """Remove surrounding whitespace before querying PostgreSQL."""
    pool = AsyncMock()
    pool.fetchrow.return_value = {
        "tenant_id": "company-b-uuid",
        "phone_number_id": "222222222",
    }

    registry = TenantRegistry(pool)

    tenant = await registry.get_by_phone_number_id("  222222222  ")

    assert tenant is not None
    assert tenant.tenant_id == "company-b-uuid"

    query, phone_number_id = pool.fetchrow.await_args.args

    assert phone_number_id == "222222222"

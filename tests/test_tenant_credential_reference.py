
from unittest.mock import AsyncMock

import pytest

from app.services.tenant_registry import TenantRegistry


@pytest.mark.asyncio
async def test_get_credential_reference_for_active_channel():
    """Return the secret reference for an active channel."""
    pool = AsyncMock()
    pool.fetchrow.return_value = {
        "credential_reference": "meta-company-a-token"
    }

    registry = TenantRegistry(pool)

    reference = await registry.get_credential_reference(
        "111111111"
    )

    assert reference == "meta-company-a-token"
    pool.fetchrow.assert_awaited_once()
    assert pool.fetchrow.await_args.args[1] == "111111111"


@pytest.mark.asyncio
async def test_unknown_channel_has_no_credential_reference():
    """Return None when the channel is not authorized."""
    pool = AsyncMock()
    pool.fetchrow.return_value = None

    registry = TenantRegistry(pool)

    reference = await registry.get_credential_reference(
        "999999999"
    )

    assert reference is None


@pytest.mark.asyncio
async def test_channel_without_secret_reference_is_rejected():
    """Reject a channel without a configured secret reference."""
    pool = AsyncMock()
    pool.fetchrow.return_value = {
        "credential_reference": None
    }

    registry = TenantRegistry(pool)

    reference = await registry.get_credential_reference(
        "111111111"
    )

    assert reference is None


@pytest.mark.asyncio
async def test_missing_channel_does_not_query_database():
    """Avoid database queries for missing channel identifiers."""
    pool = AsyncMock()
    registry = TenantRegistry(pool)

    reference = await registry.get_credential_reference(None)

    assert reference is None
    pool.fetchrow.assert_not_awaited()

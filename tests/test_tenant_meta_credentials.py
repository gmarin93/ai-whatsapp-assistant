
from unittest.mock import AsyncMock

import pytest

from app.services.meta_credential_resolver import (
    MetaCredentials,
)
from app.services.tenant_meta_credentials import (
    TenantMetaCredentials,
)


@pytest.mark.asyncio
async def test_resolves_authorized_channel_credentials():
    """Resolve credentials for a registered channel."""
    registry = AsyncMock()
    registry.get_credential_reference.return_value = (
        "meta-company-a-token"
    )

    resolver = AsyncMock()
    resolver.resolve.return_value = MetaCredentials(
        phone_number_id="111111111",
        access_token="test-meta-token",
    )

    service = TenantMetaCredentials(registry, resolver)

    result = await service.resolve("111111111")

    assert result is not None
    assert result.phone_number_id == "111111111"
    assert result.access_token == "test-meta-token"

    registry.get_credential_reference.assert_awaited_once_with(
        "111111111"
    )

    resolver.resolve.assert_awaited_once_with(
        phone_number_id="111111111",
        credential_reference="meta-company-a-token",
    )


@pytest.mark.asyncio
async def test_rejects_unknown_channel():
    """Do not resolve secrets for unregistered channels."""
    registry = AsyncMock()
    registry.get_credential_reference.return_value = None

    resolver = AsyncMock()

    service = TenantMetaCredentials(registry, resolver)

    result = await service.resolve("999999999")

    assert result is None
    resolver.resolve.assert_not_awaited()


@pytest.mark.asyncio
async def test_rejects_missing_phone_number_id():
    """Reject missing channel identifiers."""
    registry = AsyncMock()
    resolver = AsyncMock()

    service = TenantMetaCredentials(registry, resolver)

    result = await service.resolve(None)

    assert result is None

    registry.get_credential_reference.assert_not_awaited()
    resolver.resolve.assert_not_awaited()


@pytest.mark.asyncio
async def test_normalizes_phone_number_id():
    """Normalize channel identifiers before resolution."""
    registry = AsyncMock()
    registry.get_credential_reference.return_value = (
        "meta-company-a-token"
    )

    resolver = AsyncMock()
    resolver.resolve.return_value = MetaCredentials(
        phone_number_id="111111111",
        access_token="test-meta-token",
    )

    service = TenantMetaCredentials(registry, resolver)

    await service.resolve(" 111111111 ")

    registry.get_credential_reference.assert_awaited_once_with(
        "111111111"
    )

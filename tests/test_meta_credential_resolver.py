
from unittest.mock import AsyncMock

import pytest

from app.services.meta_credential_resolver import MetaCredentialResolver


@pytest.mark.asyncio
async def test_resolves_credentials_for_channel():
    """Retrieve credentials using the channel's secret reference."""
    provider = AsyncMock(return_value="test-access-token")
    resolver = MetaCredentialResolver(provider)

    credentials = await resolver.resolve(
        phone_number_id="111111111",
        credential_reference="meta-company-a-token",
    )

    assert credentials.phone_number_id == "111111111"
    assert credentials.access_token == "test-access-token"
    provider.assert_awaited_once_with("meta-company-a-token")


@pytest.mark.asyncio
async def test_rejects_missing_credential_reference():
    """Reject channels without a credential reference."""
    provider = AsyncMock()
    resolver = MetaCredentialResolver(provider)

    with pytest.raises(ValueError, match="Credential reference is required"):
        await resolver.resolve(
            phone_number_id="111111111",
            credential_reference="",
        )

    provider.assert_not_awaited()


@pytest.mark.asyncio
async def test_rejects_missing_access_token():
    """Reject empty secrets returned by the provider."""
    provider = AsyncMock(return_value="")
    resolver = MetaCredentialResolver(provider)

    with pytest.raises(ValueError, match="Meta access token is unavailable"):
        await resolver.resolve(
            phone_number_id="111111111",
            credential_reference="meta-company-a-token",
        )


@pytest.mark.asyncio
async def test_rejects_missing_phone_number_id():
    """Reject requests without a WhatsApp channel."""
    provider = AsyncMock()
    resolver = MetaCredentialResolver(provider)

    with pytest.raises(ValueError, match="WhatsApp phone number ID is required"):
        await resolver.resolve(
            phone_number_id="",
            credential_reference="meta-company-a-token",
        )

    provider.assert_not_awaited()

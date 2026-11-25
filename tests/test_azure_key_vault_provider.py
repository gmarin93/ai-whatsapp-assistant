
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.services.azure_key_vault_provider import AzureKeyVaultProvider


@pytest.mark.asyncio
async def test_retrieves_secret():
    """Retrieve a Meta token from a mocked Azure Key Vault."""
    with (
        patch(
            "app.services.azure_key_vault_provider.DefaultAzureCredential"
        ) as credential_class,
        patch(
            "app.services.azure_key_vault_provider.SecretClient"
        ) as client_class,
    ):
        client = client_class.return_value
        client.get_secret = AsyncMock(
            return_value=MagicMock(value="test-meta-token")
        )
        client.close = AsyncMock()
        credential_class.return_value.close = AsyncMock()

        provider = AzureKeyVaultProvider(
            "https://example-vault.vault.azure.net/"
        )

        result = await provider.get_secret("meta-company-a-token")

        assert result == "test-meta-token"
        client.get_secret.assert_awaited_once_with(
            "meta-company-a-token"
        )

        await provider.close()


@pytest.mark.asyncio
async def test_rejects_empty_secret_name():
    """Reject invalid secret names before contacting Azure."""
    with (
        patch(
            "app.services.azure_key_vault_provider.DefaultAzureCredential"
        ),
        patch(
            "app.services.azure_key_vault_provider.SecretClient"
        ) as client_class,
    ):
        provider = AzureKeyVaultProvider(
            "https://example-vault.vault.azure.net/"
        )

        with pytest.raises(ValueError, match="Secret name is required"):
            await provider.get_secret("")

        client_class.return_value.get_secret.assert_not_called()


def test_rejects_empty_vault_url():
    """Reject a missing Key Vault URL."""
    with pytest.raises(ValueError, match="Azure Key Vault URL is required"):
        AzureKeyVaultProvider("")

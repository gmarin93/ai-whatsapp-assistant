
from azure.identity.aio import DefaultAzureCredential
from azure.keyvault.secrets.aio import SecretClient


class AzureKeyVaultProvider:
    """Retrieve secrets securely from Azure Key Vault."""

    def __init__(self, vault_url: str) -> None:
        if not vault_url or not vault_url.strip():
            raise ValueError("Azure Key Vault URL is required")

        self.credential = DefaultAzureCredential()

        self.client = SecretClient(
            vault_url=vault_url.strip(),
            credential=self.credential,
        )

    async def get_secret(self, secret_name: str) -> str:
        """Retrieve a secret by its configured name."""
        if not secret_name or not secret_name.strip():
            raise ValueError("Secret name is required")

        secret = await self.client.get_secret(secret_name.strip())

        if not secret.value:
            raise ValueError("Secret value is unavailable")

        return secret.value

    async def close(self) -> None:
        """Close Azure SDK clients and credential resources."""
        try:
            await self.client.close()
        finally:
            await self.credential.close()

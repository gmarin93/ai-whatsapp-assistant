
from unittest.mock import AsyncMock, patch

import pytest
from arq import Retry

from app.config import get_settings
from app.services.tenant_resolver import Tenant
from app.worker import process_message


@pytest.fixture
def tenant_settings():
    """Enable PostgreSQL tenant validation for worker tests."""
    return get_settings().model_copy(
        update={
            "whatsapp_tenant_enforcement_enabled": True,
            "whatsapp_tenant_source": "postgres",
            "whatsapp_phone_number_id": "123456789",
        }
    )


@pytest.fixture
def worker_context():
    """Create an isolated worker context without external services."""
    redis = AsyncMock()
    redis.set.return_value = True
    redis.eval.return_value = 1

    registry = AsyncMock()
    handler = AsyncMock()
    dispatcher = AsyncMock()
    dispatcher.dispatch.return_value = True

    return {
        "redis": redis,
        "handler": handler,
        "n8n_dispatcher": dispatcher,
        "tenant_registry": registry,
    }


@pytest.mark.asyncio
async def test_authorized_channel_is_processed(
    tenant_settings, worker_context
):
    """Allow a registered channel to reach the dispatcher."""
    registry = worker_context["tenant_registry"]
    registry.get_by_phone_number_id.return_value = Tenant(
        tenant_id="company-a",
        phone_number_id="123456789",
    )

    with patch("app.worker.get_settings", return_value=tenant_settings):
        await process_message(
            worker_context,
            "50688888888",
            "Hello",
            "wamid.authorized-001",
            "123456789",
        )

    registry.get_by_phone_number_id.assert_awaited_once_with(
        "123456789"
    )
    worker_context["n8n_dispatcher"].dispatch.assert_awaited_once()
    worker_context["handler"].process.assert_not_awaited()


@pytest.mark.asyncio
async def test_unknown_channel_is_blocked(
    tenant_settings, worker_context
):
    """Block a channel not registered in PostgreSQL."""
    registry = worker_context["tenant_registry"]
    registry.get_by_phone_number_id.return_value = None

    with patch("app.worker.get_settings", return_value=tenant_settings):
        await process_message(
            worker_context,
            "50688888888",
            "Hello",
            "wamid.unknown-001",
            "999999999",
        )

    worker_context["n8n_dispatcher"].dispatch.assert_not_awaited()
    worker_context["handler"].process.assert_not_awaited()
    worker_context["redis"].set.assert_not_awaited()


@pytest.mark.asyncio
async def test_missing_registry_retries(
    tenant_settings, worker_context
):
    """Retry when the PostgreSQL registry is unavailable."""
    worker_context.pop("tenant_registry")

    with patch("app.worker.get_settings", return_value=tenant_settings):
        with pytest.raises(Retry) as exc_info:
            await process_message(
                worker_context,
                "50688888888",
                "Hello",
                "wamid.missing-registry-001",
                "123456789",
            )

    assert exc_info.value.defer_score == 5000
    worker_context["n8n_dispatcher"].dispatch.assert_not_awaited()
    worker_context["redis"].set.assert_not_awaited()


@pytest.mark.asyncio
async def test_database_error_retries(
    tenant_settings, worker_context
):
    """Retry safely when the PostgreSQL query fails."""
    registry = worker_context["tenant_registry"]
    registry.get_by_phone_number_id.side_effect = ConnectionError(
        "PostgreSQL unavailable"
    )

    with patch("app.worker.get_settings", return_value=tenant_settings):
        with pytest.raises(Retry) as exc_info:
            await process_message(
                worker_context,
                "50688888888",
                "Hello",
                "wamid.database-error-001",
                "123456789",
            )

    assert exc_info.value.defer_score == 5000
    worker_context["n8n_dispatcher"].dispatch.assert_not_awaited()
    worker_context["redis"].set.assert_not_awaited()

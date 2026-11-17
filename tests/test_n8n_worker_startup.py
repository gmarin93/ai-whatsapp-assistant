
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.worker import startup


@pytest.mark.asyncio
async def test_startup_with_n8n_disabled():
    """Keep the original agent when n8n is disabled."""
    ctx = {"redis": AsyncMock()}

    settings = MagicMock()
    settings.n8n_enabled = False

    with (
        patch("app.worker.get_settings", return_value=settings),
        patch(
            "app.mcp.loader.init_mcp_pool",
            new_callable=AsyncMock,
            return_value=[],
        ),
        patch(
            "app.agent.tools.get_supplemental_tools",
            return_value=[],
        ),
        patch("app.services.handler.MessageHandler") as handler_class,
    ):
        await startup(ctx)

    assert ctx["handler"] is handler_class.return_value
    assert ctx["n8n_dispatcher"] is None


@pytest.mark.asyncio
async def test_startup_with_n8n_enabled():
    """Initialize n8n using the existing Redis and Meta clients."""
    redis = AsyncMock()
    ctx = {"redis": redis}

    settings = MagicMock()
    settings.n8n_enabled = True
    settings.n8n_webhook_url = "http://localhost:5678/webhook/test"
    settings.n8n_api_key = "test-secret"
    settings.n8n_timeout_seconds = 30
    settings.n8n_allowed_wa_ids = "50688888888"

    with (
        patch("app.worker.get_settings", return_value=settings),
        patch(
            "app.mcp.loader.init_mcp_pool",
            new_callable=AsyncMock,
            return_value=[],
        ),
        patch(
            "app.agent.tools.get_supplemental_tools",
            return_value=[],
        ),
        patch("app.services.handler.MessageHandler"),
        patch("app.services.n8n_client.N8NClient") as n8n_client_class,
        patch(
            "app.services.n8n_deduplication.N8NDeduplication"
        ) as deduplication_class,
        patch(
            "app.services.n8n_dispatcher.N8NDispatcher"
        ) as dispatcher_class,
        patch("app.meta.client.WhatsAppClient") as whatsapp_client_class,
    ):
        await startup(ctx)

        n8n_client_class.assert_called_once_with(
            webhook_url=settings.n8n_webhook_url,
            api_key=settings.n8n_api_key,
            timeout=settings.n8n_timeout_seconds,
        )

        deduplication_class.assert_called_once_with(
            redis=redis,
            ttl_seconds=300,
        )

        dispatcher_class.assert_called_once()

        call_kwargs = dispatcher_class.call_args.kwargs

        assert call_kwargs["settings"] is settings
        assert call_kwargs["n8n_client"] is n8n_client_class.return_value
        assert call_kwargs["deduplication"] is deduplication_class.return_value

        send_reply = call_kwargs["send_reply"]
        assert callable(send_reply)

        assert ctx["n8n_dispatcher"] is dispatcher_class.return_value

    
@pytest.mark.asyncio
async def test_n8n_reply_uses_only_authorized_channel():
    """Allow replies only through the configured WhatsApp channel."""
    redis = AsyncMock()
    ctx = {"redis": redis}

    settings = MagicMock()
    settings.n8n_enabled = True
    settings.n8n_webhook_url = "http://localhost:5678/webhook/test"
    settings.n8n_api_key = "test-secret"
    settings.n8n_timeout_seconds = 30
    settings.whatsapp_phone_number_id = "111111111"

    with (
        patch("app.worker.get_settings", return_value=settings),
        patch(
            "app.mcp.loader.init_mcp_pool",
            new_callable=AsyncMock,
            return_value=[],
        ),
        patch("app.agent.tools.get_supplemental_tools", return_value=[]),
        patch("app.services.handler.MessageHandler"),
        patch("app.services.n8n_client.N8NClient"),
        patch("app.services.n8n_deduplication.N8NDeduplication"),
        patch("app.services.n8n_dispatcher.N8NDispatcher") as dispatcher_class,
        patch("app.meta.client.WhatsAppClient") as whatsapp_client_class,
    ):
        await startup(ctx)

        send_reply = dispatcher_class.call_args.kwargs["send_reply"]
        whatsapp_client = whatsapp_client_class.return_value

        whatsapp_client.send_text = AsyncMock(
            return_value={
                "messaging_product": "whatsapp",
                "messages": [{"id": "wamid.test-001"}],
            }
        )

        # Authorized channel must use the configured client.
        await send_reply("50688888888", "Hello", "111111111")

        whatsapp_client.send_text.assert_awaited_once_with(
            "50688888888",
            "Hello",
        )

        # Unknown channels must never send a WhatsApp message.
        with pytest.raises(ValueError, match="Unknown WhatsApp phone number ID"):
            await send_reply("50688888888", "Hello", "222222222")

        # Missing channel identifiers must also be rejected.
        with pytest.raises(ValueError, match="WhatsApp phone number ID is required"):
            await send_reply("50688888888", "Hello", None)

        assert whatsapp_client.send_text.await_count == 1


import logging
import os
from contextlib import asynccontextmanager

from app.bootstrap import load_environment

load_environment()

from fastapi import FastAPI

from app.webhooks.whatsapp import router as whatsapp_router

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize PostgreSQL, Redis, and the fallback message handler."""
    from app.config import get_settings
    from app.services.database import (
        create_database_pool,
        close_database_pool,
    )
    from app.webhooks.whatsapp import (
        set_arq_pool,
        set_fallback_handler,
    )

    settings = get_settings()

    database_pool = None
    redis_pool = None
    fallback_enabled = False

    try:
        # Initialize the shared PostgreSQL connection pool.
        database_url = os.getenv("DATABASE_URL", "").strip()

        if database_url:
            database_pool = await create_database_pool(database_url)
            app.state.database_pool = database_pool

            logger.info("[startup] PostgreSQL connected")
        else:
            app.state.database_pool = None
            logger.warning("[startup] DATABASE_URL is not configured")

        # Initialize Redis for background message processing.
        if settings.redis_url:
            try:
                from arq.connections import create_pool, RedisSettings

                redis_pool = await create_pool(
                    RedisSettings.from_dsn(settings.redis_url)
                )

                set_arq_pool(redis_pool)

                logger.info(
                    "[startup] Redis connected - messages will be queued"
                )

            except Exception as exc:
                logger.warning(
                    "[startup] Redis unavailable (%s); using fallback",
                    exc,
                )

        # Preserve the original in-process handler when Redis is unavailable.
        if redis_pool is None:
            logger.warning(
                "[startup] Running in development fallback mode"
            )

            from app.mcp.loader import init_mcp_pool, close_mcp_pool
            from app.agent.tools import get_supplemental_tools
            from app.services.handler import MessageHandler

            mcp_tools = await init_mcp_pool()
            supplemental = get_supplemental_tools()

            handler = MessageHandler(
                tools=mcp_tools + supplemental
            )

            set_fallback_handler(handler)
            fallback_enabled = True

        logger.info("[startup] Application initialized")

        yield

    finally:
        # Close fallback resources if they were initialized.
        if fallback_enabled:
            from app.mcp.loader import close_mcp_pool

            await close_mcp_pool()

        # Close Redis connections.
        if redis_pool is not None:
            await redis_pool.close()
            logger.info("[shutdown] Redis disconnected")

        # Close PostgreSQL connections.
        if database_pool is not None:
            await close_database_pool(database_pool)
            logger.info("[shutdown] PostgreSQL disconnected")
            app.state.database_pool = None

        logger.info("[shutdown] Application stopped")


app = FastAPI(
    title="WhatsApp Cloud Assistant",
    description="Meta webhooks + LangGraph + MCP tools",
    lifespan=lifespan,
)

app.include_router(whatsapp_router)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}

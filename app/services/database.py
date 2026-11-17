
import logging

import asyncpg

logger = logging.getLogger(__name__)


async def create_database_pool(
    database_url: str,
) -> asyncpg.Pool:
    """Create a shared PostgreSQL connection pool."""
    if not database_url or not database_url.strip():
        raise ValueError("DATABASE_URL is required")

    pool = await asyncpg.create_pool(
        dsn=database_url,
        min_size=1,
        max_size=5,
        command_timeout=30,
    )

    logger.info("PostgreSQL connection pool initialized")

    return pool


async def close_database_pool(
    pool: asyncpg.Pool,
) -> None:
    """Close all PostgreSQL connections gracefully."""
    await pool.close()

    logger.info("PostgreSQL connection pool closed")

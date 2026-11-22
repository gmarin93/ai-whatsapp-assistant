
from unittest.mock import AsyncMock

import pytest

from app.services.redis_user_lock import RedisUserLock


def test_different_companies_have_different_lock_keys():
    """Different WhatsApp channels must not share a customer lock."""
    redis = AsyncMock()

    company_a = RedisUserLock(
        redis=redis,
        wa_id="50688888888",
        phone_number_id="111111111",
    )

    company_b = RedisUserLock(
        redis=redis,
        wa_id="50688888888",
        phone_number_id="222222222",
    )

    assert company_a.key != company_b.key


def test_same_company_and_customer_share_lock_key():
    """The same channel and customer must use the same lock key."""
    redis = AsyncMock()

    first = RedisUserLock(
        redis=redis,
        wa_id="50688888888",
        phone_number_id="111111111",
    )

    second = RedisUserLock(
        redis=redis,
        wa_id="50688888888",
        phone_number_id="111111111",
    )

    assert first.key == second.key


def test_legacy_lock_key_is_preserved():
    """Legacy jobs must retain the original Redis lock format."""
    redis = AsyncMock()

    lock = RedisUserLock(
        redis=redis,
        wa_id="50688888888",
    )

    assert lock.key == "whatsapp:lock:50688888888"


@pytest.mark.asyncio
async def test_lock_acquisition_uses_tenant_scoped_key():
    """Acquire the lock using the channel-specific Redis key."""
    redis = AsyncMock()
    redis.set.return_value = True

    lock = RedisUserLock(
        redis=redis,
        wa_id="50688888888",
        phone_number_id="111111111",
    )

    acquired = await lock.acquire()

    assert acquired is True

    redis.set.assert_awaited_once_with(
        "whatsapp:lock:111111111:50688888888",
        lock.token,
        px=120000,
        nx=True,
    )

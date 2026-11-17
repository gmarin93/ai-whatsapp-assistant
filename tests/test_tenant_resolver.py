
import pytest

from app.config import Settings
from app.services.tenant_resolver import Tenant, TenantResolver


def test_resolve_known_tenant():
    settings = Settings(
        whatsapp_phone_number_id="123456789",
    )
    resolver = TenantResolver(settings)

    tenant = resolver.resolve("123456789")

    assert tenant is not None
    assert tenant.tenant_id == "default"
    assert tenant.phone_number_id == "123456789"


def test_reject_unknown_tenant():
    settings = Settings(
        whatsapp_phone_number_id="123456789",
    )
    resolver = TenantResolver(settings)

    tenant = resolver.resolve("999999999")

    assert tenant is None


def test_reject_missing_phone_number_id():
    settings = Settings(
        whatsapp_phone_number_id="123456789",
    )
    resolver = TenantResolver(settings)

    assert resolver.resolve(None) is None
    assert resolver.resolve("") is None


def test_reject_unconfigured_channel():
    settings = Settings(
        whatsapp_phone_number_id="",
    )
    resolver = TenantResolver(settings)

    assert resolver.resolve("123456789") is None


def test_resolve_multiple_tenants():
    """Resolve different businesses using their WhatsApp channels."""
    settings = Settings(_env_file=None)

    resolver = TenantResolver(
        settings,
        tenants=[
            Tenant(
                tenant_id="company_a",
                phone_number_id="111111111",
            ),
            Tenant(
                tenant_id="company_b",
                phone_number_id="222222222",
            ),
        ],
    )

    tenant_a = resolver.resolve("111111111")
    tenant_b = resolver.resolve("222222222")

    assert tenant_a is not None
    assert tenant_a.tenant_id == "company_a"
    assert tenant_a.phone_number_id == "111111111"

    assert tenant_b is not None
    assert tenant_b.tenant_id == "company_b"
    assert tenant_b.phone_number_id == "222222222"

    assert resolver.resolve("333333333") is None


def test_resolve_missing_channel():
    """Reject requests without a registered WhatsApp channel."""
    settings = Settings(_env_file=None)

    resolver = TenantResolver(
        settings,
        tenants=[
            Tenant(
                tenant_id="company_a",
                phone_number_id="111111111",
            ),
        ],
    )

    assert resolver.resolve(None) is None
    assert resolver.resolve("") is None
    assert resolver.resolve("   ") is None


def test_empty_tenant_registry_does_not_use_default_channel():
    """Do not use environment credentials for an empty tenant registry."""
    settings = Settings(
        _env_file=None,
        whatsapp_phone_number_id="999999999",
    )

    resolver = TenantResolver(
        settings,
        tenants=[],
    )

    assert resolver.resolve("999999999") is None


def test_reject_duplicate_phone_number_id():
    """Reject different businesses using the same WhatsApp channel."""
    settings = Settings(_env_file=None)

    with pytest.raises(
        ValueError,
        match="Duplicate WhatsApp phone number ID",
    ):
        TenantResolver(
            settings,
            tenants=[
                Tenant(
                    tenant_id="company_a",
                    phone_number_id="111111111",
                ),
                Tenant(
                    tenant_id="company_b",
                    phone_number_id="111111111",
                ),
            ],
        )


def test_reject_empty_registered_phone_number_id():
    """Reject registered WhatsApp channels with empty identifiers."""
    settings = Settings(_env_file=None)

    with pytest.raises(
        ValueError,
        match="WhatsApp phone number ID is required",
    ):
        TenantResolver(
            settings,
            tenants=[
                Tenant(
                    tenant_id="company_a",
                    phone_number_id="   ",
                ),
            ],
        )

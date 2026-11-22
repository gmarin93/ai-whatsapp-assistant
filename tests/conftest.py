
import pytest
from unittest.mock import patch

from app.config import get_settings


@pytest.fixture(autouse=True)
def isolate_legacy_worker_tenant_settings(request):
    """Keep legacy worker tests independent from local tenant enforcement."""
    legacy_test_files = {
        "test_n8n_worker_compatibility.py",
        "test_n8n_end_to_end.py",
    }

    if request.node.path.name not in legacy_test_files:
        yield
        return

    from app import worker

    original_settings = get_settings()

    test_settings = original_settings.model_copy(
        update={
            "whatsapp_tenant_enforcement_enabled": False,
            "whatsapp_tenant_source": "env",
        }
    )

    with patch.object(
        worker,
        "get_settings",
        return_value=test_settings,
    ):
        yield

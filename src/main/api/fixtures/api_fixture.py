import pytest
from src.main.api.api_manager import ApiManager


@pytest.fixture
def api_manager() -> ApiManager:
    return ApiManager()
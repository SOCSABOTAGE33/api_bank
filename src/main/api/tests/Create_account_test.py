import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest

@pytest.mark.api
@allure.feature("Accounts")
class TestCreateAccount:
    def test_create_account(self, api_manager: ApiManager, create_user_request: CreateUserRequest):
        response = api_manager.user_steps.create_account(create_user_request)

        assert response.balance == 0, "Баланс нового счёта должен быть равен 0"
import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.configs.config import Config

@pytest.mark.api
@allure.feature("Authentication")
class TestUserLogin:
    def test_login_admin(self, api_manager: ApiManager):
        login_user_request = LoginUserRequest(username=Config.fetch("AdminUsername"), password=Config.fetch("AdminPassword"))
        response = api_manager.admin_steps.login_user(login_user_request)

        assert login_user_request.username == response.user.username, "В ответе должен вернуться логин admin"
        assert response.user.role == "ROLE_ADMIN", "Роль admin должна быть ROLE_ADMIN"

    def test_login_user(self, api_manager: ApiManager, create_user_request: CreateUserRequest):
        response = api_manager.admin_steps.login_user(create_user_request)

        assert create_user_request.username == response.user.username, "В ответе должен вернуться логин созданного пользователя"
        assert response.user.role == "ROLE_USER", "Роль созданного пользователя должна быть ROLE_USER"
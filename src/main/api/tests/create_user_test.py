from http import HTTPStatus

import allure
import pytest

from src.main.api.api_manager import ApiManager
from sqlalchemy.orm import Session
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.db.crud.user_crud import UserCrudDb


@pytest.mark.api
@allure.feature("Admin")
class TestCreateUser:

    @pytest.mark.parametrize(
        "create_user_request",
        [RandomModelGenerator.generate(CreateUserRequest)],
    )
    def test_create_user_valid(self, api_manager: ApiManager, create_user_request: CreateUserRequest, db_session: Session):
        response = api_manager.admin_steps.create_user(create_user_request)

        assert create_user_request.username == response.username, "Username в ответе должен совпадать с запросом"
        assert create_user_request.role == response.role, "Роль в ответе должна совпадать с запросом"

        user_from_db = UserCrudDb.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None, "Созданный пользователь должен быть в БД"
        assert user_from_db.username == create_user_request.username, "Username в БД должен совпадать с запросом"

    @pytest.mark.parametrize("role", ["ROLE_USER", "ROLE_CREDIT_SECRET"])
    def test_create_user_with_each_role(self, api_manager: ApiManager, role: str):
        create_user_request = CreateUserRequest(
            username=RandomModelGenerator.unique_username("Role"),
            password=RandomModelGenerator.random_password(),
            role=role,
        )
        response = api_manager.admin_steps.create_user(create_user_request)

        assert response.role == role, f"Пользователь должен быть создан с ролью {role}"

    @pytest.mark.parametrize(
        "username, password",
        [
            ("a", "Pas!sw0rd"),
            ("ab", "Pas!sw0rd"),
            ("a!bv", "Pas!sw0rd"),
            ("Max3", "Pas!sw8"),
            ("Max5", "PAS!SW0RD"),
            ("Max6", "Pas!sword"),
            ("Max7", "Passssw0rd"),
            ("Max8LoginTooLong", "Pas!sw0rd"),
            ("Max9", "pas!sw0rd"),
            ("Максим", "Pas!sw0rd"),
        ],
    )
    def test_create_user_invalid(self, username: str, password: str, api_manager: ApiManager):
        create_user_request = CreateUserRequest(
            username=username, password=password, role="ROLE_USER"
        )
        response = api_manager.admin_steps.create_invalid_user(create_user_request)

        assert response.status_code == HTTPStatus.BAD_REQUEST, f"Создание пользователя с username={username!r}, password={password!r} должно быть отклонено"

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

        assert create_user_request.username == response.username
        assert create_user_request.role == response.role

        user_from_db = UserCrudDb.get_user_by_username(db_session, create_user_request.username)
        assert user_from_db is not None, "Созданный пользователь должен быть в БД"
        assert user_from_db.username == create_user_request.username

    @pytest.mark.parametrize("role", ["ROLE_USER", "ROLE_CREDIT_SECRET"])
    def test_create_user_with_each_role(self, api_manager, role):
        create_user_request = CreateUserRequest(
            username=RandomModelGenerator.unique_username("Role"), password="Pas!sw0rd", role=role
        )
        response = api_manager.admin_steps.create_user(create_user_request)

        assert response.role == role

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
    def test_create_user_invalid(self, username, password, api_manager):
        create_user_request = CreateUserRequest(
            username=username, password=password, role="ROLE_USER"
        )
        api_manager.admin_steps.create_invalid_user(create_user_request)

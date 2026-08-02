import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.mark.api
class TestCreateUser:
    @pytest.mark.parametrize(
        "create_user_request",
        [RandomModelGenerator.generate(CreateUserRequest)],
    )
    def test_create_user_valid(self, api_manager, create_user_request):
        response = api_manager.admin_steps.create_user(create_user_request)

        assert create_user_request.username == response.username
        assert create_user_request.role == response.role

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
        ],
    )
    def test_create_user_invalid(self, username, password, api_manager):
        create_user_request = CreateUserRequest(
            username=username, password=password, role="ROLE_USER"
        )
        api_manager.admin_steps.create_invalid_user(create_user_request)
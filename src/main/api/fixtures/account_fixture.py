import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest


@pytest.fixture
def user_account(api_manager: ApiManager, create_user_request: CreateUserRequest) -> CreateAccountResponse:
    return api_manager.user_steps.create_account(create_user_request)


@pytest.fixture
def credit_user_request(api_manager: ApiManager) -> CreateUserRequest:
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_CREDIT_SECRET"
    api_manager.admin_steps.create_user(user_request)
    return user_request


@pytest.fixture
def credit_user_account(api_manager: ApiManager, credit_user_request: CreateUserRequest) -> CreateAccountResponse:
    return api_manager.user_steps.create_account(credit_user_request)

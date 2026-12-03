import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.credit_request import CreditRequest

@pytest.fixture
def create_user_request(api_manager: ApiManager) -> CreateUserRequest:
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_USER"
    api_manager.admin_steps.create_user(user_request)
    return user_request

@pytest.fixture
def created_user(api_manager: ApiManager) -> CreateUserResponse:
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_USER"
    return api_manager.admin_steps.create_user(user_request)

@pytest.fixture
def credit_user_with_deposit_and_credit(api_manager: ApiManager):
    user_request = RandomModelGenerator.generate(CreateUserRequest)
    user_request.role = "ROLE_CREDIT_SECRET"
    create_response = api_manager.admin_steps.create_user(user_request)

    account = api_manager.user_steps.create_account(user_request)

    deposit_amount = RandomModelGenerator.random_deposit_amount()
    api_manager.user_steps.deposit(
        username=user_request.username,
        password=user_request.password,
        deposit_request=DepositRequest(account_id=account.id, amount=deposit_amount),
    )

    credit_amount = RandomModelGenerator.random_credit_amount()
    api_manager.user_steps.request_credit(
        username=user_request.username,
        password=user_request.password,
        credit_request=CreditRequest(account_id=account.id, amount=credit_amount),
    )

    return create_response.id, account, deposit_amount, credit_amount
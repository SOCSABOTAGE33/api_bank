import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.credit_response import CreditResponse
from src.main.api.models.repay_credit_request import RepayCreditRequest


@pytest.fixture
def active_credit_factory(
    api_manager: ApiManager,
    credit_user_request: CreateUserRequest,
    credit_user_account: CreateAccountResponse,
):
    def _create(amount: int = None) -> CreditResponse:
        amount = amount or RandomModelGenerator.random_credit_amount()
        return api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=amount),
        )
    return _create


@pytest.fixture
def repaid_credit(
    api_manager: ApiManager,
    credit_user_request: CreateUserRequest,
    credit_user_account: CreateAccountResponse,
    active_credit_factory,
) -> CreditResponse:
    credit = active_credit_factory()

    api_manager.user_steps.repay_credit(
        username=credit_user_request.username,
        password=credit_user_request.password,
        repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=credit_user_account.id, amount=credit.amount),
    )
    return credit

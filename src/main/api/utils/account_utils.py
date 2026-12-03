from typing import Tuple

from src.main.api.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.specs.response_specs import ResponseSpecs

MAX_DEPOSIT_AMOUNT = 9000
MIN_DEPOSIT_AMOUNT = 1000


def fund_account(api_manager: ApiManager, user_request: CreateUserRequest, account_id: int, total_amount: int) -> None:
    remaining = total_amount
    while remaining > 0:
        chunk = min(remaining, MAX_DEPOSIT_AMOUNT)
        if 0 < remaining - chunk < MIN_DEPOSIT_AMOUNT:
            chunk = remaining - MIN_DEPOSIT_AMOUNT
        api_manager.user_steps.deposit(
            username=user_request.username,
            password=user_request.password,
            deposit_request=DepositRequest(account_id=account_id, amount=chunk),
            expected_status=ResponseSpecs.request_ok()
        )
        remaining -= chunk


def create_user_with_account(api_manager: ApiManager, prefix: str) -> Tuple[CreateUserRequest, CreateAccountResponse]:
    user_request = CreateUserRequest(
        username=RandomModelGenerator.unique_username(prefix),
        password=RandomModelGenerator.random_password(),
        role="ROLE_USER",
    )
    api_manager.admin_steps.create_user(user_request)
    account = api_manager.user_steps.create_account(user_request)
    return user_request, account


def create_funded_user_with_account(api_manager: ApiManager, prefix: str, balance: int) -> Tuple[CreateUserRequest, CreateAccountResponse]:
    user_request, account = create_user_with_account(api_manager, prefix)
    fund_account(api_manager, user_request, account.id, balance)
    return user_request, account

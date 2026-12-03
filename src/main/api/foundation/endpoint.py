from dataclasses import dataclass
from enum import Enum
from typing import Optional, Type

from src.main.api.models.base_model import BaseModel
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.create_user_response import CreateUserResponse
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.models.login_user_response import LoginUserResponse
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.credit_response import CreditResponse
from src.main.api.models.repay_credit_request import RepayCreditRequest

@dataclass
class EndpointConfiguration:
    url: str
    request_model: Optional[Type[BaseModel]]
    response_model: Optional[Type[BaseModel]]


class Endpoint(Enum):
    ADMIN_CREATE_USER = EndpointConfiguration(
        request_model=CreateUserRequest,
        url="/admin/create",
        response_model=CreateUserResponse,
    )

    ADMIN_DELETE_USER = EndpointConfiguration(
        request_model=None, url="/admin/users", response_model=None
    )

    LOGIN_USER = EndpointConfiguration(
        request_model=LoginUserRequest,
        url="/auth/token/login",
        response_model=LoginUserResponse,
    )

    CREATE_ACCOUNT = EndpointConfiguration(
        request_model=None,
        url="/account/create",
        response_model=CreateAccountResponse,
    )

    ADMIN_GET_USERS = EndpointConfiguration(
        request_model=None,
        url="/admin/users",
        response_model=None
    )

    USER_DEPOSIT = EndpointConfiguration(
        request_model=DepositRequest, url="/account/deposit", response_model=None
    )

    USER_TRANSFER = EndpointConfiguration(
        request_model=TransferRequest, url="/account/transfer", response_model=None
    )

    USER_CREDIT = EndpointConfiguration(
        request_model=CreditRequest, url="/credit/request", response_model=CreditResponse
    )

    USER_TRANSACTIONS = EndpointConfiguration(
        request_model=None, url="/account/transactions", response_model=None
    )

    USER_CREDIT_REPAY = EndpointConfiguration(
        request_model=RepayCreditRequest, url="/credit/repay", response_model=None
    )
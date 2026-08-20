from typing import Callable, Optional
import allure

from src.main.api.foundation.endpoint import Endpoint
from src.main.api.foundation.requesters.crud_requester import CrudRequester
from src.main.api.foundation.requesters.validate_crud_requester import ValidateCrudRequester
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.repay_credit_request import RepayCreditRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.request_specs import RequestSpecs
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.steps.base_steps import BaseSteps


class UserSteps(BaseSteps):
    @allure.step("Пользователь создаёт банковский счёт")
    def create_account(self, create_user_request: CreateUserRequest, expected_status: Optional[Callable] = None):
        headers = RequestSpecs.auth_headers(username=create_user_request.username, password=create_user_request.password)

        if expected_status is None:
            return ValidateCrudRequester(
                headers, Endpoint.CREATE_ACCOUNT, ResponseSpecs.request_created()
            ).post()

        return CrudRequester(headers, Endpoint.CREATE_ACCOUNT, expected_status).post()

    @allure.step("Пользователь {username} пополняет счёт")
    def deposit(self, username: str, password: str, deposit_request: DepositRequest, expected_status: Callable = ResponseSpecs.request_ok()):
        response = ValidateCrudRequester(
            request_spec=RequestSpecs.auth_headers(username=username, password=password),
            endpoint=Endpoint.USER_DEPOSIT,
            response_spec=expected_status
        ).post(deposit_request)
        return response

    @allure.step("Пользователь {username} переводит деньги")
    def transfer(self, username: str, password: str, transfer_request: TransferRequest, expected_status: Callable = ResponseSpecs.request_ok()):
        response = ValidateCrudRequester(
            request_spec=RequestSpecs.auth_headers(username=username, password=password),
            endpoint=Endpoint.USER_TRANSFER,
            response_spec=expected_status
        ).post(transfer_request)
        return response

    @allure.step("Пользователь {username} запрашивает кредит")
    def request_credit(self, username: str, password: str, credit_request: CreditRequest, expected_status: Optional[Callable] = None):
        headers = RequestSpecs.auth_headers(username=username, password=password)

        if expected_status is None:
            return ValidateCrudRequester(
                headers, Endpoint.USER_CREDIT, ResponseSpecs.request_created()
            ).post(credit_request)

        return CrudRequester(headers, Endpoint.USER_CREDIT, expected_status).post(credit_request)

    @allure.step("Пользователь {username} гасит кредит")
    def repay_credit(self, username: str, password: str, repay_request: RepayCreditRequest, expected_status: Callable = ResponseSpecs.request_ok()):
        response = ValidateCrudRequester(
            request_spec=RequestSpecs.auth_headers(username=username, password=password),
            endpoint=Endpoint.USER_CREDIT_REPAY,
            response_spec=expected_status
        ).post(repay_request)
        return response

    @allure.step("Пользователь {username} получает историю транзакций счёта {account_id}")
    def get_transactions(self, username: str, password: str, account_id: int):
        response = ValidateCrudRequester(
            request_spec=RequestSpecs.auth_headers(username=username, password=password),
            endpoint=Endpoint.USER_TRANSACTIONS,
            response_spec=ResponseSpecs.request_ok()
        ).get(account_id)
        return response

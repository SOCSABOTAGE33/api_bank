import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.foundation.db_client import DbClient
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.repay_credit_request import RepayCreditRequest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.crud.credit_crud import CreditCrudDb

@pytest.mark.api
@allure.feature("Credits")
class TestCredits:

    def test_regular_user_cannot_take_credit(
        self, api_manager: ApiManager, create_user_request: CreateUserRequest, user_account: CreateAccountResponse
    ):
        credit_req = CreditRequest(account_id=user_account.id, amount=10000)
        response = api_manager.user_steps.request_credit(
            username=create_user_request.username,
            password=create_user_request.password,
            credit_request=credit_req,
            expected_status=ResponseSpecs.request_forbidden()
        )

        assert response.status_code == 403, "Пользователь с ролью ROLE_USER не должен иметь права брать кредит"

    def test_credit_secret_can_take_credit(
        self, api_manager: ApiManager, credit_user_request: CreateUserRequest, credit_user_account: CreateAccountResponse
    ):
        credit_req = CreditRequest(account_id=credit_user_account.id, amount=15000)
        response = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=credit_req,
        )

        assert response.amount == 15000, "Сумма выданного кредита должна совпадать с запрошенной"

    def test_credit_allowed_only_on_one_account(
            self,
            api_manager: ApiManager,
            credit_user_request: CreateUserRequest,
            credit_user_account: CreateAccountResponse,
            credit_user_second_account: CreateAccountResponse,
    ):
        api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id,
                                         amount=RandomModelGenerator.random_credit_amount()),
        )
        response = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_second_account.id,
                                         amount=RandomModelGenerator.random_credit_amount()),
            expected_status=ResponseSpecs.request_not_found()
        )

        assert response.status_code == 404, "Пока первый кредит не погашен, кредит на другом счёте брать нельзя"

    def test_credit_min_amount_allowed(
        self, api_manager: ApiManager, credit_user_request: CreateUserRequest, credit_user_account: CreateAccountResponse
    ):
        response = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=5000),
        )

        assert response.amount == 5000, "Кредит на минимальную разрешённую сумму 5000 должен быть одобрен"

    def test_credit_below_min_amount_rejected(
        self, api_manager: ApiManager, credit_user_request: CreateUserRequest, credit_user_account: CreateAccountResponse
    ):
        response = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=4999),
            expected_status=ResponseSpecs.request_bad()
        )

        assert response.status_code == 400, "Кредит меньше минимальной суммы 5000 должен быть отклонён"

    def test_credit_above_max_amount_rejected(
        self, api_manager: ApiManager, credit_user_request: CreateUserRequest, credit_user_account: CreateAccountResponse
    ):
        response = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=15001),
            expected_status=ResponseSpecs.request_bad()
        )

        assert response.status_code == 400, "Кредит больше максимальной суммы 15000 должен быть отклонён"

    def test_repaid_credit_allows_new_credit_on_other_account(
        self,
        api_manager: ApiManager,
        credit_user_request: CreateUserRequest,
        credit_user_account: CreateAccountResponse,
        credit_user_second_account: CreateAccountResponse,
    ):

        credit = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=5000),
        )

        api_manager.user_steps.repay_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=credit_user_account.id, amount=5000),
        )

        response = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_second_account.id, amount=5000),
        )

        assert response.amount == 5000, "После полного погашения первого кредита новый кредит на другом счёте должен быть одобрен"

    def test_credit_partial_repayment_rejected(
        self, api_manager: ApiManager, credit_user_request: CreateUserRequest, credit_user_account: CreateAccountResponse
    ):
        credit = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=5000),
        )

        response = api_manager.user_steps.repay_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=credit_user_account.id, amount=1000),
            expected_status=ResponseSpecs.request_unprocessable()
        )

        assert "error" in response, "Частичное погашение кредита должно быть отклонено"

    def test_credit_repeated_repayment_rejected(
        self, api_manager: ApiManager, credit_user_request: CreateUserRequest, credit_user_account: CreateAccountResponse
    ):
        credit = api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=5000),
        )

        api_manager.user_steps.repay_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=credit_user_account.id, amount=5000),
        )

        response = api_manager.user_steps.repay_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=credit_user_account.id, amount=5000),
            expected_status=ResponseSpecs.request_unprocessable()
        )

        assert "error" in response, "Повторное погашение уже закрытого кредита должно быть отклонено"

    def test_credit_reflected_in_db(
        self,
        api_manager: ApiManager,
        credit_user_request: CreateUserRequest,
        credit_user_account: CreateAccountResponse,
        db_client: DbClient,
    ):
        api_manager.user_steps.request_credit(
            username=credit_user_request.username,
            password=credit_user_request.password,
            credit_request=CreditRequest(account_id=credit_user_account.id, amount=7000),
        )

        credit_record = CreditCrudDb.get_credits_by_account(db_client, credit_user_account.id)

        assert len(credit_record) == 1, "Кредит должен быть записан в БД"
        assert credit_record[0]["amount"] == 7000, "Сумма кредита в БД должна совпадать с запрошенной"

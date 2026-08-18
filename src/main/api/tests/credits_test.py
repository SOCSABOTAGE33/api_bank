import allure
import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.repay_credit_request import RepayCreditRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
@allure.feature("Credits")
class TestCredits:

    def test_regular_user_cannot_take_credit(self, api_manager):
        user_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("UsrOrd"), password="Password1!", role="ROLE_USER"
        )
        api_manager.admin_steps.create_user(user_req)
        acc = api_manager.user_steps.create_account(user_req)

        credit_req = CreditRequest(account_id=acc.id, amount=10000)
        api_manager.user_steps.request_credit(
            username=user_req.username,
            password=user_req.password,
            credit_request=credit_req,
            expected_status=ResponseSpecs.request_forbidden()
        )

    def test_credit_secret_can_take_credit(self, api_manager):
        cred_user_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("UsrCred"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_user_req)
        acc = api_manager.user_steps.create_account(cred_user_req)

        credit_req = CreditRequest(account_id=acc.id, amount=15000)  # максимальный лимит
        api_manager.user_steps.request_credit(
            username=cred_user_req.username,
            password=cred_user_req.password,
            credit_request=credit_req,
        )

    def test_credit_allowed_only_on_one_account(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredHndl"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc_1 = api_manager.user_steps.create_account(cred_req)
        acc_2 = api_manager.user_steps.create_account(cred_req)

        api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc_1.id, amount=10000),
        )
        api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc_2.id, amount=5000),
            expected_status=ResponseSpecs.request_not_found()
        )

    def test_credit_min_amount_allowed(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredMin1"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc = api_manager.user_steps.create_account(cred_req)

        api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc.id, amount=5000),
        )

    def test_credit_below_min_amount_rejected(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredMin2"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc = api_manager.user_steps.create_account(cred_req)

        api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc.id, amount=4999),
            expected_status=ResponseSpecs.request_bad()
        )

    def test_credit_above_max_amount_rejected(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredMax1"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc = api_manager.user_steps.create_account(cred_req)

        api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc.id, amount=15001),
            expected_status=ResponseSpecs.request_bad()
        )

    def test_repaid_credit_allows_new_credit_on_other_account(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredRepay"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc_1 = api_manager.user_steps.create_account(cred_req)
        acc_2 = api_manager.user_steps.create_account(cred_req)

        credit = api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc_1.id, amount=5000),
        )

        api_manager.user_steps.repay_credit(
            username=cred_req.username,
            password=cred_req.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=acc_1.id, amount=5000),
        )

        api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc_2.id, amount=5000),
        )

    def test_credit_partial_repayment_rejected(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredPart"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc = api_manager.user_steps.create_account(cred_req)

        credit = api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc.id, amount=5000),
        )

        api_manager.user_steps.repay_credit(
            username=cred_req.username,
            password=cred_req.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=acc.id, amount=1000),
            expected_status=ResponseSpecs.request_unprocessable()
        )

    def test_credit_repeated_repayment_rejected(self, api_manager):
        cred_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("CredTwice"), password="Password1!", role="ROLE_CREDIT_SECRET"
        )
        api_manager.admin_steps.create_user(cred_req)
        acc = api_manager.user_steps.create_account(cred_req)

        credit = api_manager.user_steps.request_credit(
            username=cred_req.username,
            password=cred_req.password,
            credit_request=CreditRequest(account_id=acc.id, amount=5000),
        )

        api_manager.user_steps.repay_credit(
            username=cred_req.username,
            password=cred_req.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=acc.id, amount=5000),
        )

        api_manager.user_steps.repay_credit(
            username=cred_req.username,
            password=cred_req.password,
            repay_request=RepayCreditRequest(credit_id=credit.credit_id, account_id=acc.id, amount=5000),
            expected_status=ResponseSpecs.request_unprocessable()
        )

import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
@allure.feature("Accounts")
class TestTransfers:

    def test_transfer_to_other_user(self, api_manager: ApiManager, user_with_account_factory):
        funding_amount = RandomModelGenerator.random_deposit_amount()
        transfer_amount = min(RandomModelGenerator.random_transfer_amount(), funding_amount)

        sender_req, sender_acc = user_with_account_factory("Sender", funding_amount)
        receiver_req, receiver_acc = user_with_account_factory("Recv")

        transfer_req = TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=transfer_amount)

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=transfer_req,
            expected_status=ResponseSpecs.request_ok()
        )

        receiver_balance = api_manager.user_steps.get_transactions(
            username=receiver_req.username, password=receiver_req.password, account_id=receiver_acc.id
        )

        assert receiver_balance["balance"] == transfer_amount, "После перевода баланс получателя должен увеличиться на сумму перевода"

    def test_transfer_to_other_user_insufficient_balance_rejected(self, api_manager: ApiManager, user_with_account_factory):
        sender_req, sender_acc = user_with_account_factory("Sender", 1000)
        receiver_req, receiver_acc = user_with_account_factory("Recv")

        transfer_req = TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=5000)

        response = api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=transfer_req,
            expected_status=ResponseSpecs.request_unprocessable()
        )

        assert "error" in response, "Перевод другому пользователю при недостаточном балансе должен быть отклонён"
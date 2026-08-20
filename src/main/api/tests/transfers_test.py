import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.utils.account_utils import create_funded_user_with_account, create_user_with_account
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs



@pytest.mark.api
@allure.feature("Accounts")
class TestTransfers:

    def test_transfer_to_other_user(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "Sender", 5000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "Recv")

        transfer_req = TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=1500)

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=transfer_req,
            expected_status=ResponseSpecs.request_ok()
        )

        receiver_balance = api_manager.user_steps.get_transactions(
            username=receiver_req.username, password=receiver_req.password, account_id=receiver_acc.id
        )

        assert receiver_balance["balance"] == 1500, "После перевода баланс получателя должен увеличиться на сумму перевода"

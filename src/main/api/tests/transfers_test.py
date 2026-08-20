import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
@allure.feature("Accounts")
class TestTransfers:

    def test_transfer_to_other_user(self, api_manager: ApiManager):
        sender_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("Sender"),
            password=RandomModelGenerator.random_password(),
            role="ROLE_USER",
        )
        api_manager.admin_steps.create_user(sender_req)
        sender_acc = api_manager.user_steps.create_account(sender_req)

        receiver_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("Recv"),
            password=RandomModelGenerator.random_password(),
            role="ROLE_USER",
        )
        api_manager.admin_steps.create_user(receiver_req)
        receiver_acc = api_manager.user_steps.create_account(receiver_req)

        api_manager.user_steps.deposit(
            username=sender_req.username,
            password=sender_req.password,
            deposit_request=DepositRequest(account_id=sender_acc.id, amount=5000),
            expected_status=ResponseSpecs.request_ok()
        )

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

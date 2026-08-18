import allure
import pytest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs


@pytest.mark.api
@allure.feature("Accounts")
class TestAccounts:

    def test_user_can_create_two_accounts(self, api_manager, create_user_request):
        acc_1 = api_manager.user_steps.create_account(create_user_request)
        acc_2 = api_manager.user_steps.create_account(create_user_request)

        assert acc_1.id != acc_2.id

    def test_third_account_creation_rejected(self, api_manager, create_user_request):
        api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.create_account(create_user_request)

        api_manager.user_steps.create_account(
            create_user_request,
            expected_status=ResponseSpecs.request_conflict()
        )


@pytest.mark.api
@allure.feature("Accounts")
class TestDeposit:

    def test_deposit_min_amount_allowed(self, api_manager, create_user_request):
        acc = api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=acc.id, amount=1000),
            expected_status=ResponseSpecs.request_ok()
        )

    def test_deposit_max_amount_allowed(self, api_manager, create_user_request):
        acc = api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=acc.id, amount=9000),
            expected_status=ResponseSpecs.request_ok()
        )

    def test_deposit_below_min_amount_rejected(self, api_manager, create_user_request):
        acc = api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=acc.id, amount=999),
            expected_status=ResponseSpecs.request_bad()
        )

    def test_deposit_above_max_amount_rejected(self, api_manager, create_user_request):
        acc = api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=acc.id, amount=9001),
            expected_status=ResponseSpecs.request_bad()
        )


@pytest.mark.api
@allure.feature("Accounts")
class TestTransferLimits:

    def _sender_with_balance(self, api_manager, balance: int, prefix: str):
        sender_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username(prefix), password="Password1!", role="ROLE_USER"
        )
        api_manager.admin_steps.create_user(sender_req)
        acc = api_manager.user_steps.create_account(sender_req)

        remaining = balance
        while remaining > 0:
            chunk = min(remaining, 9000)
            api_manager.user_steps.deposit(
                username=sender_req.username,
                password=sender_req.password,
                deposit_request=DepositRequest(account_id=acc.id, amount=chunk),
                expected_status=ResponseSpecs.request_ok()
            )
            remaining -= chunk

        return sender_req, acc

    def _receiver(self, api_manager, prefix: str):
        receiver_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username(prefix), password="Password1!", role="ROLE_USER"
        )
        api_manager.admin_steps.create_user(receiver_req)
        receiver_acc = api_manager.user_steps.create_account(receiver_req)
        return receiver_req, receiver_acc

    def test_transfer_min_amount_allowed(self, api_manager):
        sender_req, sender_acc = self._sender_with_balance(api_manager, 1000, "TrMinSnd")
        receiver_req, receiver_acc = self._receiver(api_manager, "TrMinRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=500),
            expected_status=ResponseSpecs.request_ok()
        )

    def test_transfer_max_amount_allowed(self, api_manager):
        sender_req, sender_acc = self._sender_with_balance(api_manager, 18000, "TrMaxSnd")
        receiver_req, receiver_acc = self._receiver(api_manager, "TrMaxRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=10000),
            expected_status=ResponseSpecs.request_ok()
        )

    def test_transfer_below_min_amount_rejected(self, api_manager):
        sender_req, sender_acc = self._sender_with_balance(api_manager, 1000, "TrBlwSnd")
        receiver_req, receiver_acc = self._receiver(api_manager, "TrBlwRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=499),
            expected_status=ResponseSpecs.request_bad()
        )

    def test_transfer_above_max_amount_rejected(self, api_manager):
        sender_req, sender_acc = self._sender_with_balance(api_manager, 18000, "TrAbvSnd")
        receiver_req, receiver_acc = self._receiver(api_manager, "TrAbvRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=10001),
            expected_status=ResponseSpecs.request_bad()
        )

    def test_transfer_insufficient_balance_rejected(self, api_manager):
        sender_req, sender_acc = self._sender_with_balance(api_manager, 1000, "TrPoorSnd")
        receiver_req, receiver_acc = self._receiver(api_manager, "TrPoorRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=5000),
            expected_status=ResponseSpecs.request_unprocessable()
        )

    def test_transfer_between_own_accounts(self, api_manager):
        user_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("TrSelf"), password="Password1!", role="ROLE_USER"
        )
        api_manager.admin_steps.create_user(user_req)
        acc_1 = api_manager.user_steps.create_account(user_req)
        acc_2 = api_manager.user_steps.create_account(user_req)

        api_manager.user_steps.deposit(
            username=user_req.username,
            password=user_req.password,
            deposit_request=DepositRequest(account_id=acc_1.id, amount=5000),
            expected_status=ResponseSpecs.request_ok()
        )

        api_manager.user_steps.transfer(
            username=user_req.username,
            password=user_req.password,
            transfer_request=TransferRequest(from_account_id=acc_1.id, to_account_id=acc_2.id, amount=2000),
            expected_status=ResponseSpecs.request_ok()
        )


@pytest.mark.api
@allure.feature("Accounts")
class TestTransactionHistory:

    def test_user_can_get_transaction_history(self, api_manager, create_user_request):
        acc = api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=acc.id, amount=2000),
            expected_status=ResponseSpecs.request_ok()
        )

        history = api_manager.user_steps.get_transactions(
            username=create_user_request.username,
            password=create_user_request.password,
            account_id=acc.id,
        )

        transactions = history["transactions"]
        assert transactions, "После депозита история транзакций не должна быть пустой"
        assert any(t["type"] == "deposit" for t in transactions)

    def test_transfer_creates_transfer_in_and_transfer_out_records(self, api_manager):
        sender_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("HistSnd"), password="Password1!", role="ROLE_USER"
        )
        receiver_req = CreateUserRequest(
            username=RandomModelGenerator.unique_username("HistRcv"), password="Password1!", role="ROLE_USER"
        )
        api_manager.admin_steps.create_user(sender_req)
        api_manager.admin_steps.create_user(receiver_req)
        sender_acc = api_manager.user_steps.create_account(sender_req)
        receiver_acc = api_manager.user_steps.create_account(receiver_req)

        api_manager.user_steps.deposit(
            username=sender_req.username,
            password=sender_req.password,
            deposit_request=DepositRequest(account_id=sender_acc.id, amount=2000),
            expected_status=ResponseSpecs.request_ok()
        )

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=1000),
            expected_status=ResponseSpecs.request_ok()
        )

        sender_history = api_manager.user_steps.get_transactions(
            username=sender_req.username, password=sender_req.password, account_id=sender_acc.id
        )
        receiver_history = api_manager.user_steps.get_transactions(
            username=receiver_req.username, password=receiver_req.password, account_id=receiver_acc.id
        )

        assert any(t["type"] == "transfer_out" for t in sender_history["transactions"])
        assert any(t["type"] == "transfer_in" for t in receiver_history["transactions"])

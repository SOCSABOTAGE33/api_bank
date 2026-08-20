import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.foundation.db_client import DbClient
from src.main.api.models.create_account_response import CreateAccountResponse
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.transfer_request import TransferRequest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.utils.account_utils import create_funded_user_with_account, create_user_with_account


@pytest.mark.api
@allure.feature("Accounts")
class TestAccounts:

    def test_user_can_create_two_accounts(self, api_manager: ApiManager, create_user_request: CreateUserRequest):
        acc_1 = api_manager.user_steps.create_account(create_user_request)
        acc_2 = api_manager.user_steps.create_account(create_user_request)

        assert acc_1.id != acc_2.id, "У пользователя должно быть два разных счёта"

    def test_third_account_creation_rejected(self, api_manager: ApiManager, create_user_request: CreateUserRequest):
        api_manager.user_steps.create_account(create_user_request)
        api_manager.user_steps.create_account(create_user_request)

        response = api_manager.user_steps.create_account(
            create_user_request,
            expected_status=ResponseSpecs.request_conflict()
        )

        assert response.status_code == 409, "Третий счёт не должен создаваться — ограничение в 2 счёта на пользователя"


@pytest.mark.api
@allure.feature("Accounts")
class TestDeposit:

    def test_deposit_min_amount_allowed(
        self, api_manager: ApiManager, create_user_request: CreateUserRequest, user_account: CreateAccountResponse
    ):
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=user_account.id, amount=1000),
            expected_status=ResponseSpecs.request_ok()
        )

        history = api_manager.user_steps.get_transactions(
            username=create_user_request.username, password=create_user_request.password, account_id=user_account.id
        )
        assert history["balance"] == 1000, "После депозита минимальной суммы баланс должен увеличиться на 1000"

    def test_deposit_max_amount_allowed(
        self, api_manager: ApiManager, create_user_request: CreateUserRequest, user_account: CreateAccountResponse
    ):
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=user_account.id, amount=9000),
            expected_status=ResponseSpecs.request_ok()
        )

        history = api_manager.user_steps.get_transactions(
            username=create_user_request.username, password=create_user_request.password, account_id=user_account.id
        )
        assert history["balance"] == 9000, "После депозита максимальной суммы баланс должен увеличиться на 9000"

    def test_deposit_below_min_amount_rejected(
        self, api_manager: ApiManager, create_user_request: CreateUserRequest, user_account: CreateAccountResponse
    ):
        response = api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=user_account.id, amount=999),
            expected_status=ResponseSpecs.request_bad()
        )

        assert "error" in response, "Депозит меньше минимальной суммы 1000 должен быть отклонён"

    def test_deposit_above_max_amount_rejected(
        self, api_manager: ApiManager, create_user_request: CreateUserRequest, user_account: CreateAccountResponse
    ):
        response = api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=user_account.id, amount=9001),
            expected_status=ResponseSpecs.request_bad()
        )

        assert "error" in response, "Депозит больше максимальной суммы 9000 должен быть отклонён"

    def test_deposit_reflected_in_db(
        self,
        api_manager: ApiManager,
        create_user_request: CreateUserRequest,
        user_account: CreateAccountResponse,
        db_client: DbClient,
    ):
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=user_account.id, amount=3000),
            expected_status=ResponseSpecs.request_ok()
        )

        account_query = "SELECT * FROM account WHERE id = %s;"
        account_record = db_client.execute_query(account_query, (user_account.id,))

        assert len(account_record) == 1, "Счёт должен существовать в БД"
        assert account_record[0]["balance"] == 3000, "Баланс в БД должен совпадать с суммой депозита"


@pytest.mark.api
@allure.feature("Accounts")
class TestTransferLimits:

    def test_transfer_min_amount_allowed(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "TrMinSnd", 1000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "TrMinRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=500),
            expected_status=ResponseSpecs.request_ok()
        )

        receiver_history = api_manager.user_steps.get_transactions(
            username=receiver_req.username, password=receiver_req.password, account_id=receiver_acc.id
        )
        assert receiver_history["balance"] == 500, "Баланс получателя должен увеличиться на сумму перевода"

    def test_transfer_max_amount_allowed(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "TrMaxSnd", 18000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "TrMaxRcv")

        api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=10000),
            expected_status=ResponseSpecs.request_ok()
        )

        receiver_history = api_manager.user_steps.get_transactions(
            username=receiver_req.username, password=receiver_req.password, account_id=receiver_acc.id
        )
        assert receiver_history["balance"] == 10000, "Баланс получателя должен увеличиться на сумму перевода"

    def test_transfer_below_min_amount_rejected(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "TrBlwSnd", 1000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "TrBlwRcv")

        response = api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=499),
            expected_status=ResponseSpecs.request_bad()
        )

        assert "error" in response, "Перевод меньше минимальной суммы 500 должен быть отклонён"

    def test_transfer_above_max_amount_rejected(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "TrAbvSnd", 18000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "TrAbvRcv")

        response = api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=10001),
            expected_status=ResponseSpecs.request_bad()
        )

        assert "error" in response, "Перевод больше максимальной суммы 10000 должен быть отклонён"

    def test_transfer_insufficient_balance_rejected(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "TrPoorSnd", 1000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "TrPoorRcv")

        response = api_manager.user_steps.transfer(
            username=sender_req.username,
            password=sender_req.password,
            transfer_request=TransferRequest(from_account_id=sender_acc.id, to_account_id=receiver_acc.id, amount=5000),
            expected_status=ResponseSpecs.request_unprocessable()
        )

        assert "error" in response, "Перевод при недостаточном балансе должен быть отклонён"

    def test_transfer_between_own_accounts(self, api_manager: ApiManager):
        user_req, acc_1 = create_funded_user_with_account(api_manager, "TrSelf", 5000)
        acc_2 = api_manager.user_steps.create_account(user_req)

        api_manager.user_steps.transfer(
            username=user_req.username,
            password=user_req.password,
            transfer_request=TransferRequest(from_account_id=acc_1.id, to_account_id=acc_2.id, amount=2000),
            expected_status=ResponseSpecs.request_ok()
        )

        acc_2_history = api_manager.user_steps.get_transactions(
            username=user_req.username, password=user_req.password, account_id=acc_2.id
        )
        assert acc_2_history["balance"] == 2000, "После перевода между своими счетами баланс второго счёта должен увеличиться"


@pytest.mark.api
@allure.feature("Accounts")
class TestTransactionHistory:

    def test_user_can_get_transaction_history(
        self, api_manager: ApiManager, create_user_request: CreateUserRequest, user_account: CreateAccountResponse
    ):
        api_manager.user_steps.deposit(
            username=create_user_request.username,
            password=create_user_request.password,
            deposit_request=DepositRequest(account_id=user_account.id, amount=2000),
            expected_status=ResponseSpecs.request_ok()
        )

        history = api_manager.user_steps.get_transactions(
            username=create_user_request.username,
            password=create_user_request.password,
            account_id=user_account.id,
        )

        transactions = history["transactions"]
        assert transactions, "После депозита история транзакций не должна быть пустой"
        assert any(t["type"] == "deposit" for t in transactions), "В истории должна быть запись с типом deposit"

    def test_transfer_creates_transfer_in_and_transfer_out_records(self, api_manager: ApiManager):
        sender_req, sender_acc = create_funded_user_with_account(api_manager, "HistSnd", 2000)
        receiver_req, receiver_acc = create_user_with_account(api_manager, "HistRcv")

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

        assert any(t["type"] == "transfer_out" for t in sender_history["transactions"]), "У отправителя должна быть запись transfer_out"
        assert any(t["type"] == "transfer_in" for t in receiver_history["transactions"]), "У получателя должна быть запись transfer_in"

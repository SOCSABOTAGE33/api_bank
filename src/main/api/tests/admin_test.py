import allure
import pytest
from src.main.api.api_manager import ApiManager
from src.main.api.foundation.db_client import DbClient
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator
from src.main.api.db.crud.account_crud import AccountCrudDb
from src.main.api.db.crud.transaction_crud import TransactionCrudDb
from src.main.api.db.crud.credit_crud import CreditCrudDb

@pytest.mark.api
@allure.feature("Admin")
class TestAdmin:

    def test_user_data_persists_after_deletion(self, api_manager: ApiManager, db_client: DbClient):
        user_req = RandomModelGenerator.generate(CreateUserRequest)
        user_req.role = "ROLE_CREDIT_SECRET"
        create_response = api_manager.admin_steps.create_user(user_req)
        user_id = create_response.id

        acc = api_manager.user_steps.create_account(user_req)

        deposit_amount = 2000
        api_manager.user_steps.deposit(
            username=user_req.username,
            password=user_req.password,
            deposit_request=DepositRequest(account_id=acc.id, amount=deposit_amount)
        )

        credit_amount = 5000
        api_manager.user_steps.request_credit(
            username=user_req.username,
            password=user_req.password,
            credit_request=CreditRequest(account_id=acc.id, amount=credit_amount),
        )

        api_manager.admin_steps.delete_user(user_id)

        account_record = AccountCrudDb.get_account_by_id(db_client, acc.id)

        assert account_record is not None, "Счет должен остаться в БД после удаления юзера"
        assert account_record['balance'] == deposit_amount + credit_amount, "Баланс должен сохраниться"

        transaction_records = TransactionCrudDb.get_transactions_by_account(db_client, (acc.id,))

        assert len(transaction_records) > 0, "История транзакций должна сохраниться в БД"
        deposit_found = any(
            tx['transaction_type'] == 'deposit' and tx['amount'] == deposit_amount for tx in transaction_records
        )
        assert deposit_found is True, "Транзакция депозита должна присутствовать в истории"

        credit_records = CreditCrudDb.get_credits_by_account(db_client, (acc.id,))

        assert len(credit_records) > 0, "Кредит должен сохраниться в БД после удаления юзера"
        assert credit_records[0]['amount'] == credit_amount, "Сумма кредита должна сохраниться"

    def test_admin_can_get_all_users(self, api_manager: ApiManager):
        user_req = RandomModelGenerator.generate(CreateUserRequest)
        api_manager.admin_steps.create_user(user_req)

        all_users = api_manager.admin_steps.get_all_users()

        usernames = [u.get('username') if isinstance(u, dict) else u for u in all_users]
        assert user_req.username in usernames, "Созданный пользователь должен быть в списке /admin/users"

    def test_deleted_user_cannot_login(self, api_manager: ApiManager):
        user_req = RandomModelGenerator.generate(CreateUserRequest)
        create_response = api_manager.admin_steps.create_user(user_req)

        api_manager.admin_steps.delete_user(create_response.id)

        api_manager.admin_steps.login_user(
            LoginUserRequest(username=user_req.username, password=user_req.password),
            expected_status=ResponseSpecs.request_unauthorized()
        )

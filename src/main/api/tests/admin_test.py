import allure
import pytest
from src.main.api.specs.response_specs import ResponseSpecs
from src.main.api.models.deposit_request import DepositRequest
from src.main.api.models.credit_request import CreditRequest
from src.main.api.models.create_user_request import CreateUserRequest
from src.main.api.models.login_user_request import LoginUserRequest
from src.main.api.generators.model_generator import RandomModelGenerator


@pytest.mark.api
@allure.feature("Admin")
class TestAdmin:

    def test_user_data_persists_after_deletion(self, api_manager, db_client):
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

        account_query = "SELECT * FROM account WHERE id = %s;"
        account_db_record = db_client.execute_query(account_query, (acc.id,))

        assert len(account_db_record) == 1, "Счет должен остаться в БД после удаления юзера"
        assert account_db_record[0]['balance'] == deposit_amount + credit_amount, "Баланс должен сохраниться"

        transaction_query = "SELECT * FROM transaction WHERE to_account_id = %s;"
        transaction_records = db_client.execute_query(transaction_query, (acc.id,))

        assert len(transaction_records) > 0, "История транзакций должна сохраниться в БД"
        deposit_found = any(
            tx['transaction_type'] == 'deposit' and tx['amount'] == deposit_amount for tx in transaction_records
        )
        assert deposit_found is True, "Транзакция депозита должна присутствовать в истории"

        credit_query = "SELECT * FROM credit WHERE account_id = %s;"
        credit_records = db_client.execute_query(credit_query, (acc.id,))

        assert len(credit_records) > 0, "Кредит должен сохраниться в БД после удаления юзера"
        assert credit_records[0]['amount'] == credit_amount, "Сумма кредита должна сохраниться"

    def test_admin_can_get_all_users(self, api_manager):
        user_req = RandomModelGenerator.generate(CreateUserRequest)
        api_manager.admin_steps.create_user(user_req)

        all_users = api_manager.admin_steps.get_all_users()

        usernames = [u.get('username') if isinstance(u, dict) else u for u in all_users]
        assert user_req.username in usernames, "Созданный пользователь должен быть в списке /admin/users"

    def test_deleted_user_cannot_login(self, api_manager):
        user_req = RandomModelGenerator.generate(CreateUserRequest)
        create_response = api_manager.admin_steps.create_user(user_req)

        api_manager.admin_steps.delete_user(create_response.id)

        api_manager.admin_steps.login_user(
            LoginUserRequest(username=user_req.username, password=user_req.password),
            expected_status=ResponseSpecs.request_unauthorized()
        )

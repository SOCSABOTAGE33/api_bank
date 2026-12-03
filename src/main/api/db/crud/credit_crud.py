from src.main.api.foundation.db_client import DbClient


class CreditCrudDb:
    @staticmethod
    def get_credits_by_account(db_client: DbClient, account_id: int):
        query = "SELECT * FROM credit WHERE account_id = %s;"
        return db_client.execute_query(query, (account_id,))
from src.main.api.foundation.db_client import DbClient


class TransactionCrudDb:
    @staticmethod
    def get_transactions_by_account(db_client: DbClient, account_id: int):
        query = "SELECT * FROM transaction WHERE to_account_id = %s;"
        return db_client.execute_query(query, (account_id,))
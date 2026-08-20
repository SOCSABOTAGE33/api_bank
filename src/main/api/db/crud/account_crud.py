from src.main.api.foundation.db_client import DbClient

class AccountCrudDb:
    @staticmethod
    def get_account_by_id(db_client: DbClient, account_id: int):
        query = "SELECT * FROM account WHERE id = %s;"
        records = db_client.execute_query(query, (account_id,))
        return records[0] if records else None
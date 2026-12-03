import psycopg2
from psycopg2.extras import RealDictCursor
from src.main.api.configs.config import Config

class DbClient:
    def __init__(self):
        self.dsn = Config.fetch("dataBaseUrl").replace("postgresql+psycopg2://", "postgresql://")
        self.connection = None

    def connect(self):
        if self.connection is None:
            self.connection = psycopg2.connect(self.dsn, options="-c client_encoding=UTF8")
        return self.connection

    def close(self):
        if self.connection is not None:
            self.connection.close()
            self.connection = None

    def execute_query(self, query: str, params: tuple = None):
        conn = self.connect()
        with conn.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params)
            if query.strip().upper().startswith("SELECT"):
                return cursor.fetchall()
            else:
                conn.commit()
                return None

from typing import Generator
import pytest
from sqlalchemy.orm import Session
from src.main.api.db.engine import SessionLocal, engine
from src.main.api.foundation.db_client import DbClient

@pytest.fixture(scope='function')
def db_session() -> Generator[Session, None, None]:
    connection = engine.connect()
    transaction = connection.begin()
    session = SessionLocal(bind=connection)
    try:
        yield session
    finally:
        transaction.rollback()
        connection.close()


@pytest.fixture(scope='function')
def db_client() -> Generator[DbClient, None, None]:
    client = DbClient()
    yield client
    client.close()



import os
from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.db.base import Base


@pytest.fixture
def session() -> Iterator[Session]:
    """A real Postgres with pgvector. Everything is rolled back afterwards."""
    url = os.getenv("TEST_DATABASE_URL")
    if not url:
        pytest.skip("TEST_DATABASE_URL not set")
    engine = create_engine(url)
    with engine.connect() as connection:
        transaction = connection.begin()
        # A temporary schema keeps the tests away from real data.
        connection.exec_driver_sql("CREATE EXTENSION IF NOT EXISTS vector")
        connection.exec_driver_sql("CREATE SCHEMA pytest_tmp")
        connection.exec_driver_sql("SET LOCAL search_path TO pytest_tmp, public")
        Base.metadata.create_all(connection, checkfirst=False)
        with Session(bind=connection) as db:
            yield db
        transaction.rollback()
    engine.dispose()

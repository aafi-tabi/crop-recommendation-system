import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parents[1]))

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from db.models import Base


@pytest.fixture
def db():
    # A temporary database in memory. Your SQL Server is never touched.
    engine = create_engine("sqlite://")
    for table in Base.metadata.tables.values():
        for column in table.columns:
            column.server_default = None  # these defaults are SQL Server only
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        yield session

import pytest
from fastapi.testclient import TestClient

from app.database import reset_db
from app.main import app


@pytest.fixture
def client():
    reset_db()
    return TestClient(app)

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.storage import Store, get_store


@pytest.fixture
def store():
    return Store()  # sin fichero: cada test empieza vacío y no toca data.json


@pytest.fixture
def client(store):
    app.dependency_overrides[get_store] = lambda: store
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()  # la app es global: se deja como estaba
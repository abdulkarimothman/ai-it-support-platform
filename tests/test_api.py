import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from it_support.api import app, get_session
from it_support.db import make_engine
from it_support.seed import seed


@pytest.fixture
def client(tmp_path):
    engine = make_engine(f"sqlite:///{tmp_path / 'test.db'}")
    seed(engine)

    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_list_and_get(client):
    assert len(client.get("/tickets").json()) == 20
    assert client.get("/tickets/1").json()["requester_id"] == 10
    assert client.get("/tickets/999").status_code == 404


def test_create_ticket(client):
    data = {"requester_id": 10, "title": "Screen", "description": "My screen is black."}
    response = client.post("/tickets", json=data)
    assert response.status_code == 201
    assert response.json()["status"] == "new"


def test_create_for_unknown_user(client):
    data = {"requester_id": 999, "title": "Screen", "description": "My screen is black."}
    assert client.post("/tickets", json=data).status_code == 404


def test_status_transitions(client):
    assert client.patch("/tickets/1", json={"status": "resolved"}).status_code == 409
    assert client.patch("/tickets/1", json={"status": "triaged"}).status_code == 200
    assert client.get("/tickets/1").json()["status"] == "triaged"

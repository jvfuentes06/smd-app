import pytest
from fastapi.testclient import TestClient

from ledger import api, settings, storage
from tests.test_storage import import_sample


@pytest.fixture
def client(session, tmp_path):
    import_sample(session, tmp_path)
    api.app.dependency_overrides[api.get_session] = lambda: session
    with TestClient(api.app) as client:
        yield client
    api.app.dependency_overrides.clear()


NEW = {
    "date": "2026-02-01",
    "account": "checking",
    "description": "Coffee",
    "category": "restaurants",
    "amount": "-3.20",
}


def test_list_accounts(client):
    response = client.get("/api/accounts")
    assert response.status_code == 200
    assert response.json() == [
        {"name": "checking", "balance": "1954.80"},
        {"name": "savings", "balance": "300.00"},
    ]


def test_list_transactions(client):
    assert len(client.get("/api/transactions").json()) == 3


def test_filter_transactions(client):
    response = client.get("/api/transactions", params={"account": "savings"})
    assert [t["category"] for t in response.json()] == ["transfer"]


def test_get_one_transaction(client):
    first = client.get("/api/transactions").json()[0]
    response = client.get(f"/api/transactions/{first['id']}")
    assert response.status_code == 200
    assert response.json() == first


def test_get_missing_transaction(client):
    assert client.get("/api/transactions/9999").status_code == 404


def test_create_transaction(client):
    response = client.post("/api/transactions", json=NEW)
    assert response.status_code == 201
    assert response.json()["id"] is not None
    assert len(client.get("/api/transactions").json()) == 4


def test_create_in_unknown_account(client):
    response = client.post("/api/transactions", json={**NEW, "account": "nope"})
    assert response.status_code == 400


def test_create_with_too_many_decimals(client):
    response = client.post("/api/transactions", json={**NEW, "amount": "-3.205"})
    assert response.status_code == 400


def test_create_with_missing_field(client):
    bad = {k: v for k, v in NEW.items() if k != "amount"}
    assert client.post("/api/transactions", json=bad).status_code == 422


def test_delete_transaction(client, session):
    first = client.get("/api/transactions").json()[0]
    assert client.delete(f"/api/transactions/{first['id']}").status_code == 204
    assert client.get(f"/api/transactions/{first['id']}").status_code == 404
    assert storage.get_transaction(session, first["id"]) is None


def test_delete_missing_transaction(client):
    assert client.delete("/api/transactions/9999").status_code == 404


def test_spending_report(client):
    assert client.get("/api/reports/spending").json() == {"groceries": "45.20"}


def test_months_report(client):
    assert client.get("/api/reports/months").json() == {"2026-01": "2254.80"}


ORIGIN = settings.CORS_ORIGINS[0]


def test_cors_allows_a_listed_origin(client):
    response = client.get("/api/accounts", headers={"Origin": ORIGIN})
    assert response.headers["access-control-allow-origin"] == ORIGIN


def test_cors_ignores_an_unlisted_origin(client):
    response = client.get("/api/accounts", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in response.headers


def test_cors_preflight(client):
    response = client.options(
        "/api/transactions",
        headers={
            "Origin": ORIGIN,
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == ORIGIN
    assert "POST" in response.headers["access-control-allow-methods"]

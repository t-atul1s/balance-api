import pytest
from fastapi.testclient import TestClient

from main import app, reset_state

client = TestClient(app)


@pytest.fixture(autouse=True)
def clean_state():
    reset_state()
    yield
    reset_state()


def test_credit_increases_balance():
    response = client.post(
        "/transactions",
        json={"type": "credit", "amount": 100, "description": "deposit"},
    )
    assert response.status_code == 201
    assert response.json()["type"] == "credit"
    assert response.json()["amount"] == 100

    balance = client.get("/balance").json()
    assert balance["balance"] == 100


def test_debit_decreases_balance():
    client.post("/transactions", json={"type": "credit", "amount": 100})
    response = client.post(
        "/transactions",
        json={"type": "debit", "amount": 40, "description": "withdrawal"},
    )
    assert response.status_code == 201
    assert client.get("/balance").json()["balance"] == 60


def test_insufficient_funds_rejected():
    client.post("/transactions", json={"type": "credit", "amount": 50})
    response = client.post("/transactions", json={"type": "debit", "amount": 100})
    assert response.status_code == 400
    assert "Insufficient balance" in response.json()["detail"]
    assert client.get("/balance").json()["balance"] == 50


def test_validation_rejects_invalid_amount():
    response = client.post("/transactions", json={"type": "credit", "amount": 0})
    assert response.status_code == 422

    response = client.post("/transactions", json={"type": "credit", "amount": -10})
    assert response.status_code == 422


def test_transactions_newest_first():
    client.post("/transactions", json={"type": "credit", "amount": 10})
    client.post("/transactions", json={"type": "credit", "amount": 20})
    txs = client.get("/transactions").json()
    assert len(txs) == 2
    assert txs[0]["amount"] == 20
    assert txs[1]["amount"] == 10


def test_stats_empty_account():
    response = client.get("/stats")
    assert response.status_code == 200
    assert response.json() == {
        "balance": 0.0,
        "transaction_count": 0,
        "total_credits": 0.0,
        "total_debits": 0.0,
    }


def test_stats_after_transactions():
    client.post("/transactions", json={"type": "credit", "amount": 100})
    client.post("/transactions", json={"type": "debit", "amount": 40})

    response = client.get("/stats")
    assert response.status_code == 200
    assert response.json() == {
        "balance": 60.0,
        "transaction_count": 2,
        "total_credits": 100.0,
        "total_debits": 40.0,
    }


def test_get_transaction_by_id():
    create = client.post(
        "/transactions",
        json={"type": "credit", "amount": 75, "description": "deposit"},
    )
    tx_id = create.json()["id"]

    response = client.get(f"/transactions/{tx_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == tx_id
    assert data["amount"] == 75
    assert data["type"] == "credit"


def test_get_transaction_not_found():
    response = client.get("/transactions/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Transaction 999 not found"

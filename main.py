from datetime import datetime, timezone
from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

app = FastAPI()

_transactions: list[dict] = []
_balance: float = 0.0
_next_id: int = 1


class TransactionCreate(BaseModel):
    type: Literal["credit", "debit"]
    amount: float = Field(gt=0)
    description: str | None = None


class Transaction(TransactionCreate):
    id: int
    created_at: datetime


@app.post("/transactions", response_model=Transaction, status_code=201)
def create_transaction(body: TransactionCreate) -> Transaction:
    global _balance, _next_id

    if body.type == "debit" and body.amount > _balance:
        raise HTTPException(status_code=400, detail="Insufficient balance")

    tx = Transaction(
        id=_next_id,
        type=body.type,
        amount=body.amount,
        description=body.description,
        created_at=datetime.now(timezone.utc),
    )
    _next_id += 1
    _transactions.append(tx.model_dump())

    if body.type == "credit":
        _balance += body.amount
    else:
        _balance -= body.amount

    return tx


@app.get("/transactions", response_model=list[Transaction])
def list_transactions() -> list[Transaction]:
    return [Transaction(**tx) for tx in reversed(_transactions)]


@app.get("/transactions/{tx_id}", response_model=Transaction)
def get_transaction(tx_id: int) -> Transaction:
    for tx in _transactions:
        if tx["id"] == tx_id:
            return Transaction(**tx)
    raise HTTPException(status_code=404, detail=f"Transaction {tx_id} not found")


@app.get("/balance")
def get_balance() -> dict[str, float]:
    return {"balance": _balance}


@app.get("/stats")
def get_stats() -> dict[str, float | int]:
    total_credits = sum(
        tx["amount"] for tx in _transactions if tx["type"] == "credit"
    )
    total_debits = sum(
        tx["amount"] for tx in _transactions if tx["type"] == "debit"
    )
    return {
        "balance": _balance,
        "transaction_count": len(_transactions),
        "total_credits": total_credits,
        "total_debits": total_debits,
    }


def reset_state() -> None:
    """Reset in-memory state (for tests)."""
    global _transactions, _balance, _next_id
    _transactions = []
    _balance = 0.0
    _next_id = 1

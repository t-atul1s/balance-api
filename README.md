# Balance API

A minimal FastAPI service for recording credits/debits and querying balance.

## Branches (assessment exercises)

| Branch | Purpose |
|--------|---------|
| `main` | **B4 baseline** — original balance API (frozen; do not merge A2 here) |
| `feature/get-transaction-by-id` | A2 Lane A — parallel worktree |
| `feature/account-stats` | A2 Lane B — parallel worktree |
| `exercise/a2-worktrees` | A2 integration — merged parallel features (final A2 output) |

See [docs/a1-parallel-plan.md](./docs/a1-parallel-plan.md) for the parallel work plan.  
See [docs/a2-worktrees.md](./docs/a2-worktrees.md) for A2 execution (worktrees + merge).

> **Note:** On branch `exercise/a2-worktrees` only — `main` remains B4-only.

## Install dependencies

```bash
cd balance-api
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Run the server

```bash
uvicorn main:app --reload
```

Server runs at http://127.0.0.1:8000. Interactive docs: http://127.0.0.1:8000/docs

## Run tests

```bash
pytest tests/ -v
```

## Example requests

Credit (add funds):

```bash
curl -X POST http://127.0.0.1:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{"type": "credit", "amount": 100, "description": "paycheck"}'
```

Debit (withdraw):

```bash
curl -X POST http://127.0.0.1:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{"type": "debit", "amount": 25, "description": "groceries"}'
```

Get balance:

```bash
curl http://127.0.0.1:8000/balance
```

List transactions (newest first):

```bash
curl http://127.0.0.1:8000/transactions
```

## API

| Method | Path | Description |
|--------|------|-------------|
| POST | `/transactions` | Create a credit or debit |
| GET | `/transactions` | List all transactions (newest first) |
| GET | `/transactions/{id}` | Get one transaction by id *(A2 Lane A)* |
| GET | `/balance` | Current balance |
| GET | `/stats` | Account stats: balance, counts, credit/debit totals *(A2 Lane B)* |

**POST body:** `{ "type": "credit" \| "debit", "amount": <positive number>, "description": "<optional>" }`

Validation: amount must be positive; debits fail with 400 if balance is insufficient.

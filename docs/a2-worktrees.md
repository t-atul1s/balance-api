# Exercise A2 — Execute Two Parallel Worktrees

## Branch strategy

| Branch | Purpose |
|--------|---------|
| `main` | B4 baseline — **unchanged** |
| `feature/get-transaction-by-id` | Lane A output |
| `feature/account-stats` | Lane B output |
| `exercise/a2-worktrees` | **Integration branch** — both features merged |

Plan: [a1-parallel-plan.md](./a1-parallel-plan.md)

---

## Worktree setup commands

```bash
cd /Users/atul/Desktop/repos/balance-api

git worktree add ../balance-api-wt-a -b feature/get-transaction-by-id main
git worktree add ../balance-api-wt-b -b feature/account-stats main

git worktree list
```

**Output:**
```
/Users/atul/Desktop/repos/balance-api       d4d43cb [main]
/Users/atul/Desktop/repos/balance-api-wt-a  d4d43cb [feature/get-transaction-by-id]
/Users/atul/Desktop/repos/balance-api-wt-b  d4d43cb [feature/account-stats]
```

---

## Lane outputs

### Lane A — `feature/get-transaction-by-id`

**Worktree:** `balance-api-wt-a`  
**Commit:** `c3041a0`

- Added `GET /transactions/{tx_id}` — returns transaction or 404
- Tests: `test_get_transaction_by_id`, `test_get_transaction_not_found`
- Lane tests: **7 passed**

### Lane B — `feature/account-stats`

**Worktree:** `balance-api-wt-b`  
**Commit:** `a398091`

- Added `GET /stats` — balance, transaction_count, total_credits, total_debits
- Tests: `test_stats_empty_account`, `test_stats_after_transactions`
- Lane tests: **7 passed**

---

## Merge steps (onto `exercise/a2-worktrees`)

```bash
cd /Users/atul/Desktop/repos/balance-api
git checkout exercise/a2-worktrees

# Merge Lane B first
git merge feature/account-stats -m "Merge feature/account-stats into exercise/a2-worktrees (Lane B)"

# Merge Lane A second
git merge feature/get-transaction-by-id -m "Merge feature/get-transaction-by-id into exercise/a2-worktrees (Lane A)"
```

---

## Conflict notes

| File | Conflict? | Resolution |
|------|-----------|------------|
| `main.py` | No | Auto-merged — both route blocks kept |
| `tests/test_api.py` | **Yes** | Kept both Lane B stats tests and Lane A get-by-id tests |

Conflict was in `tests/test_api.py` at appended test section — resolved by keeping all four new tests.

---

## Post-merge verification

```bash
cd /Users/atul/Desktop/repos/balance-api
git checkout exercise/a2-worktrees
pytest tests/ -v
```

**Result: 9 passed** (5 original B4 + 4 new)

### Manual curl checks (on integration branch)

```bash
uvicorn main:app --reload

curl -X POST http://127.0.0.1:8000/transactions \
  -H "Content-Type: application/json" \
  -d '{"type":"credit","amount":100}'

curl http://127.0.0.1:8000/transactions/1
curl http://127.0.0.1:8000/stats
```

---

## Cleanup worktrees (optional)

```bash
git worktree remove ../balance-api-wt-a
git worktree remove ../balance-api-wt-b
```

---

## What to submit

| Item | Link / location |
|------|-----------------|
| A1 plan | `docs/a1-parallel-plan.md` |
| A2 execution | This file + branch `exercise/a2-worktrees` |
| B4 unchanged | branch `main` |
| Feature branches | `feature/get-transaction-by-id`, `feature/account-stats` |

# Exercise A1 — Multi-Worktree Parallel Plan

## Goal

Split one balance-api feature effort into **two parallel lanes** using git worktrees and agent sessions, then integrate the result **without modifying `main`**.

`main` remains the original **B4** submission (frozen baseline).

## Repo and branch strategy

| Branch / path | Purpose |
|---------------|---------|
| `main` | **B4 baseline** — do not merge A2 work here |
| `feature/get-transaction-by-id` | Lane A — `GET /transactions/{id}` |
| `feature/account-stats` | Lane B — `GET /stats` |
| `exercise/a2-worktrees` | **A2 integration branch** — merge both feature branches here (final A2 output) |

### Worktree layout (for A2 execution)

| Worktree directory | Branch | Lane |
|--------------------|--------|------|
| `balance-api/` (main checkout) | stays on `main` or `exercise/a2-worktrees` for merges | integration |
| `balance-api-wt-a/` | `feature/get-transaction-by-id` | A |
| `balance-api-wt-b/` | `feature/account-stats` | B |

Base commit for all branches: current `main` (`d4d43cb` — B4 + images).

---

## Task decomposition

### Lane A — Get transaction by ID

**Scope:** Add `GET /transactions/{id}` returning a single transaction or 404.

**Acceptance criteria:**
- Valid id → 200 + transaction JSON (no password fields; same shape as list items)
- Unknown id → 404 with clear message
- Existing POST/GET list/GET balance behavior unchanged
- At least 2 new pytest tests: found, not found

**Files (expected):**
- `main.py` — new route handler
- `tests/test_api.py` — append tests at end of file

### Lane B — Account stats

**Scope:** Add `GET /stats` returning summary metrics.

**Response shape:**
```json
{
  "balance": 60.0,
  "transaction_count": 3,
  "total_credits": 100.0,
  "total_debits": 40.0
}
```

**Acceptance criteria:**
- Empty account → zeros
- After credits/debits → correct aggregates
- At least 2 new pytest tests
- Do not implement `GET /transactions/{id}` (Lane A owns that)

**Files (expected):**
- `main.py` — new route below `get_balance`
- `tests/test_api.py` — append tests at end of file

---

## Agent prompt — Lane A

```text
Repository: balance-api (worktree balance-api-wt-a)
Branch: feature/get-transaction-by-id
Base: main (B4 only — do not change POST/GET list/GET balance logic)

Task:
Add GET /transactions/{id} that returns one transaction or 404 if missing.

Requirements:
- Minimal diff in main.py and tests/test_api.py only
- Append new tests at END of test_api.py (do not reorder existing tests)
- Run: pytest tests/ -v — all tests must pass
- Do NOT add GET /stats or GET /health
- Do NOT refactor unrelated code

Commit on feature/get-transaction-by-id when done.
```

---

## Agent prompt — Lane B

```text
Repository: balance-api (worktree balance-api-wt-b)
Branch: feature/account-stats
Base: main (B4 only)

Task:
Add GET /stats returning balance, transaction_count, total_credits, total_debits.

Requirements:
- Compute from in-memory _transactions and _balance
- Minimal diff in main.py and tests/test_api.py only
- Append new tests at END of test_api.py
- Run: pytest tests/ -v — all tests must pass
- Do NOT add GET /transactions/{id}
- Do NOT refactor unrelated code

Commit on feature/account-stats when done.
```

---

## Shared constraints (both lanes)

1. **Do not touch `main`** — commit only on feature branches.
2. **Do not change** existing endpoint behavior or existing tests.
3. **Append** new tests at the bottom of `tests/test_api.py`.
4. **No new dependencies** in `requirements.txt`.
5. **Lane A** adds routes in the transactions section of `main.py`.
6. **Lane B** adds `GET /stats` after `get_balance`.
7. Both lanes run full `pytest tests/ -v` before declaring done.
8. Use the same in-memory globals (`_transactions`, `_balance`) — read-only for new endpoints.

---

## Merge order (A2 — onto `exercise/a2-worktrees`)

1. Create integration branch from `main`:
   ```bash
   git checkout main
   git checkout -b exercise/a2-worktrees
   ```
2. Merge **Lane B** first (`feature/account-stats`) — adds stats route lower in file.
3. Merge **Lane A** second (`feature/get-transaction-by-id`).
4. Run `pytest tests/ -v` on `exercise/a2-worktrees`.
5. Push `exercise/a2-worktrees` — **do not merge into `main`**.

---

## Conflict and risk plan

| Risk | Likelihood | Mitigation |
|------|------------|------------|
| Both edit `main.py` | Medium | Merge B before A; resolve by keeping both route blocks |
| Both edit `tests/test_api.py` | Medium | Append-only rule; if conflict, keep both test functions |
| Duplicate route paths | Low | Lanes own disjoint paths (`/stats` vs `/transactions/{id}`) |
| Breaking B4 behavior | Low | Full pytest suite after each merge step |
| Accidental merge to `main` | Medium | Never `git merge` into `main`; use integration branch only |

If `main.py` conflicts during merge:
- Keep both `@app.get("/stats")` and `@app.get("/transactions/{tx_id}")` handlers
- Preserve original B4 routes unchanged
- Re-run full test suite

---

## Verification plan

### Per lane (before merge)
```bash
pytest tests/ -v
```

### After integration merge on `exercise/a2-worktrees`
```bash
pytest tests/ -v
uvicorn main:app --reload
curl http://127.0.0.1:8000/balance
curl http://127.0.0.1:8000/stats
curl http://127.0.0.1:8000/transactions/1   # after creating a txn via POST
```

### Success criteria
- All original B4 tests still pass
- New lane tests pass
- Manual curls work for new endpoints
- `main` branch unchanged on GitHub

---

## What to submit

| Exercise | Artifact |
|----------|----------|
| A1 | This file (`docs/a1-parallel-plan.md`) |
| A2 | `docs/a2-worktrees.md` + branch `exercise/a2-worktrees` with merge commits |
| B4 | Branch `main` (unchanged) |

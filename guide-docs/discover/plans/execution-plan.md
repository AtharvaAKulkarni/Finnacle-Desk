# Module 5: Execution Plan

## Files to change

1. **`links.py`** — Fill in the four functions: `sign()`, `make_token()`, `check_token()`, and `record_decision()`.

No other files change. The given files (`approvals.py`, `approval_pages.py`) and the locked test file (`tests/test_module5.py`) are not modified.

## Implementation order

1. **`sign(payload, key)`** — Compute HMAC-SHA256 and return as 64 lowercase hex characters.
2. **`make_token(claim_id, decision, expires_at, key)`** — Join the first three parts with dots, sign them, append the signature.
3. **`check_token(token, key, now)`** — Validate format (4 parts, correct patterns), recompute signature and compare with `hmac.compare_digest()`, check expiry, return the appropriate outcome tuple.
4. **`record_decision(conn, claim_id, new_status)`** — Execute one guarded UPDATE with WHERE clause checking `status = 'manager_review'`, return True if rowcount is 1.

## Tests

The locked tests in `tests/test_module5.py` cover all four functions:
- `sign()`: correct signature for a known input, different outputs for different inputs or keys, lowercase hex
- `make_token()`: correct format with 4 parts
- `check_token()`: good token returns ok, changed character returns invalid, wrong key returns invalid, expired token returns expired with correct claim and decision, badly formed token returns invalid
- `record_decision()`: first click returns True and updates status, second click returns False, non-waiting claim returns False

After implementation, I will also run:
- `uv run pytest` to confirm all earlier modules' tests still pass
- `uv run approvals.py list` to see a waiting claim with links
- `uv run approvals.py decide "<link>"` to record a decision and confirm the second call reports "already recorded"
- `uv run check.py` to verify code quality

## What I will not do

- Change any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or key printing to `links.py`
- Modify the database schema
- Change how `approvals.py` manages transactions
- Add web routes or CLI commands

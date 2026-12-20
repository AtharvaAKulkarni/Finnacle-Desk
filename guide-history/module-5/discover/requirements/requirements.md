# Module 5: Requirements

## Goal

Add four functions to `links.py` that create and verify signed approval links, and record the manager's decision exactly once. A manager can approve or reject claims that failed automatic checks in Module 4. Each link carries an HMAC-SHA256 signature so it cannot be forged, and the first click records the decision—later clicks change nothing, even if two arrive at the same moment.

## Functional Requirements

### FR1: Sign a payload with HMAC-SHA256
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload string (UTF-8 encoded) using the given key, written as 64 lowercase hexadecimal characters (0-9, a-f).

**Test:** The signature of `"EXP-0035.approve.1800172800"` with a 32-byte key of all `k` characters is `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Different payloads or keys produce different signatures.

### FR2: Make a signed token
`make_token(claim_id, decision, expires_at, key)` returns a token in the format `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 (from `sign()`) of the first three parts joined with dots.

**Test:** A token for claim `EXP-0035`, decision `approve`, expiry `1800172800` (later time), starts with `"EXP-0035.approve.1800172800."` and has exactly 3 dots. The signature is 64 hex characters.

### FR3: Check a token's validity
`check_token(token, key, now)` validates the token and returns `(outcome, claim_id, decision)`:
- `outcome` is `"ok"`, `"invalid"` or `"expired"`
- For `"invalid"`: wrong format (not 4 parts separated by dots, claim ID not matching `EXP-\d+`, decision not `approve` or `reject`, expiry not digits, signature not 64 hex characters), or signature mismatch. Return `("invalid", "", "")`.
- For `"expired"`: valid format and signature, but `now >= expires_at`. Return `("expired", claim_id, decision)`.
- For `"ok"`: everything valid and not expired. Return `("ok", claim_id, decision)`.

**Test:** A good token returns `("ok", "EXP-0035", "approve")`. Changing any character in the token (the claim ID, decision, expiry, or any part of the signature) returns `("invalid", "", "")`. A token signed with a different key returns `("invalid", "", "")`. A token where `now >= expires_at` returns `("expired", "EXP-0035", "reject")`.

### FR4: Record the manager's decision once
`record_decision(conn, claim_id, new_status)` updates the claim's status and sets `decided_by` to `'manager'`, but only if the claim's status is still `'manager_review'`. Returns `True` if the row was updated (this click was first), `False` if nothing changed (a decision was already recorded, or the claim is not waiting).

**Test:** Starting with claim `EXP-0035` at status `manager_review`, calling `record_decision(conn, "EXP-0035", "approved")` returns `True` and the database shows status `approved` and `decided_by` `manager`. Calling it again with `"rejected"` returns `False` and the status stays `approved`. If the claim's status is not `manager_review`, the function returns `False` and changes nothing.

## Guardrails

### G1: Signatures cannot be forged
The signature uses HMAC-SHA256 with a secret key that never leaves `approvals.py` and is never logged or committed to git. Changing a single character in the token (claim ID, decision, expiry, or signature) makes `check_token()` return `"invalid"`.

**Code enforcement:** `sign()` uses Python's `hmac` module with `hashlib.sha256`. `check_token()` recomputes the signature and compares it with `hmac.compare_digest()`, not `==`, so the comparison time does not reveal how much of a forged signature matched.

### G2: Only the first click counts
If the manager clicks Approve twice, or Approve and then Reject, the second click changes nothing. Two clicks arriving at the same moment both run the same UPDATE, but only one can find `status = 'manager_review'`.

**Code enforcement:** `record_decision()` uses one guarded UPDATE: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`. The row count tells whether the row changed. No separate read-then-write, so two simultaneous clicks cannot both pass a check and then both write.

### G3: Transaction safety
`record_decision()` runs inside a transaction that `approvals.py` manages. It must not call `commit()` or `rollback()`.

**Code enforcement:** `record_decision()` only calls `execute()` and checks `rowcount`. `approvals.py` wraps it in `BEGIN IMMEDIATE ... COMMIT` or `ROLLBACK`.

## Changes

One file changes: `links.py`. The four functions are filled in. No other files change. The locked test file `tests/test_module5.py` is not modified.

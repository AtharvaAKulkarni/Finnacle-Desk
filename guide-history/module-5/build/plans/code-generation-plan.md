# Module 5: Code Generation Plan

## Step 1: Implement `sign(payload, key)`
- [x] Import `hmac` and `hashlib` at the top of `links.py`
- [x] Encode the payload string as UTF-8 bytes
- [x] Compute HMAC using `hmac.new(key, payload_bytes, hashlib.sha256)`
- [x] Return the digest as lowercase hexadecimal using `.hexdigest()`

## Step 2: Implement `make_token(claim_id, decision, expires_at, key)`
- [x] Join the first three parameters with dots: `f"{claim_id}.{decision}.{expires_at}"`
- [x] Call `sign()` on the joined string with the key
- [x] Return the joined string with a dot and the signature appended

## Step 3: Implement `check_token(token, key, now)`
- [x] Import `re` at the top of `links.py` for pattern matching
- [x] Split the token by dots; if not exactly 4 parts, return `("invalid", "", "")`
- [x] Extract claim_id, decision, expiry_str, and signature from the parts
- [x] Validate claim_id matches pattern `^EXP-\d+$` using regex; if not, return `("invalid", "", "")`
- [x] Validate decision is exactly `"approve"` or `"reject"`; if not, return `("invalid", "", "")`
- [x] Validate expiry_str is all digits; if not, return `("invalid", "", "")`
- [x] Validate signature is exactly 64 hexadecimal characters (0-9, a-f); if not, return `("invalid", "", "")`
- [x] Convert expiry_str to integer
- [x] Recompute the signature by calling `sign()` on the first three parts joined with dots
- [x] Compare the recomputed signature with the token's signature using `hmac.compare_digest()`; if mismatch, return `("invalid", "", "")`
- [x] Check if `now >= expires_at`; if true, return `("expired", claim_id, decision)`
- [x] Return `("ok", claim_id, decision)`

## Step 4: Implement `record_decision(conn, claim_id, new_status)`
- [x] Execute UPDATE statement: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
- [x] Pass parameters `(new_status, claim_id)` to the execute call
- [x] Get the cursor result from execute
- [x] Check `cursor.rowcount`; if it equals 1, return `True`; otherwise return `False`

## Step 5: Verify implementation
- [x] Run `uv run pytest tests/test_module5.py` and confirm all tests pass
- [x] Run `uv run pytest` and confirm all earlier module tests still pass
- [x] Run `uv run check.py` and confirm all checks pass

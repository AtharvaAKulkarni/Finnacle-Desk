# Module 5: Requirements Verification Questions

## Question 1: What should `check_token()` return for a token with the wrong format?

A token might have too few parts, the wrong decision word, non-numeric expiry, or wrong signature length.

A. Return `("invalid", "", "")` for any format problem  
B. Return `("invalid", claim_id, decision)` with whatever could be parsed  
C. Raise an exception  
D. Return `("ok", "", "")` and let the caller check  
E. Other (please describe)

**Recommended: A** — The test expects `("invalid", "", "")` for badly formed tokens, keeping error handling simple.

[Answer]: A

---

## Question 2: When is a token expired—at the expiry second, or after it?

If `expires_at` is 1800000000 and `now` is 1800000000, is the token still valid?

A. Expired: a token is expired when `now >= expires_at`  
B. Valid: a token is expired when `now > expires_at`  
C. Other (please describe)

**Recommended: A** — The test checks `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, which shows that a token at its own expiry second is already expired.

[Answer]: A

---

## Question 3: What should the HMAC signature cover?

The token is `claim_id.decision.expiry.signature`. What string gets signed?

A. `claim_id.decision.expiry` (the first three parts joined with dots)  
B. `claim_id.decision.expiry.` (with a trailing dot)  
C. Each part signed separately, then concatenated  
D. Other (please describe)

**Recommended: A** — The docstring says "the first three parts joined by dots", and the test example signature matches HMAC-SHA256 of `"EXP-0035.approve.1800172800"`.

[Answer]: A

---

## Question 4: What counts as a valid claim ID format?

A. Exactly the pattern `EXP-` followed by digits (like `EXP-0035`)  
B. Any non-empty string  
C. Any string that's in the database  
D. Other (please describe)

**Recommended: A** — All test examples use `EXP-\d+`, the docstring mentions this pattern, and `approvals.py` uses the same pattern in `TOKEN_PATTERN`.

[Answer]: A

---

## Question 5: What should `record_decision()` return?

The function updates the claims table if the status is still `manager_review`.

A. `True` if the update changed a row (this click was first), `False` otherwise  
B. The number of rows changed  
C. Nothing (None)  
D. Other (please describe)

**Recommended: A** — The test checks `assert record_decision(conn, "EXP-0035", "approved") is True` and `assert record_decision(conn, "EXP-0035", "rejected") is False`, expecting a boolean.

[Answer]: A

---

## Question 6: What character case should the signature use?

HMAC can be written as uppercase or lowercase hexadecimal.

A. Lowercase (0-9, a-f)  
B. Uppercase (0-9, A-F)  
C. Either—compare case-insensitively  
D. Other (please describe)

**Recommended: A** — The test checks `all(c in "0123456789abcdef" for c in sign("a", KEY))` and the expected signature `"c4cc7040..."` is lowercase.

[Answer]: A

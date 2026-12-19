# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
Replace the `NotImplementedError` stub in `decide_claim()` with the implementation of the three rules:
- Build a set of normalized (vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: meal limit by grade
- Check FIN-003: deadline (30 days, comparing dates as `datetime.date` objects)
- Check FIN-008: duplicate using the pre-built set
- Return decision, decided_by, and the three checks

**Why only this file:** The given files (`claim_decision.py`, `claims_store.py`, `receipt_reader.py`, etc.) already work and call `decide_claim()`. The locked test file `tests/test_module4.py` must not change. The scope is to fill in the one empty function.

## Tests to Run

### Unit tests
`uv run pytest tests/test_module4.py` — 11 tests covering:
- All three rules passing → approved
- Exactly at limit → approved
- Over limit → manager_review
- Limits vary by grade
- No known grade → manager_review
- 30 days old → approved
- 31 days old → refused (FIN-003)
- Duplicate → refused (FIN-008)
- Same vendor, different date → not a duplicate
- Duplicate wins over deadline
- Each check has "checked" field with what was compared

### Integration tests
`uv run pytest` — all tests from earlier modules still pass, confirming `decide_claim()` integrates correctly with the given `claim_decision.py`.

### End-to-end test
1. `uv run ask.py --receipt receipts/RC-14.png --as E012` (read receipt, show it, wait for confirmation)
2. `uv run ask.py "Yes, file it" --as E012` (file the claim)
3. Expected: "Approved automatically (AUTO-001)"

This tests the full flow: receipt reading (Module 3), claim decision (Module 4), and filing.

### Code quality
`uv run check.py` — lint, type checking, and security checks all pass.

## What This Plan Will NOT Do

- **Will not change the given files:** `claim_decision.py`, `claims_store.py`, `receipt_reader.py`, `receipt_flow.py`, `handler.py`, `app_now.py`, the rule card CSV, the employees CSV, or the handbook are all given and already work.
- **Will not change the locked tests:** `tests/test_module4.py` is locked. Any extra tests I might write would go in a new file (but none are planned for this module).
- **Will not add AI calls, file I/O, database queries, or system clock access** to `decide_claim()`. It stays pure: everything it needs arrives as arguments.
- **Will not add extra features:** No logging, no caching, no configuration, no extra validation beyond the three rules. The scope is exactly the three rules described in the docstring.

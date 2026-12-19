# Requirements: Module 4 — decide_claim()

## Goal

Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim should be approved, refused, or sent to a manager, using three financial rules applied in pure Python code. The function is pure (no AI, no files, no database, no clock), making it reliable, testable, and impossible to manipulate through receipt text.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
The function checks if the claim amount is at or under the meal limit for the employee's grade (grade "1": ₹1500, "2": ₹2000, "3": ₹2500). If the grade has no known limit or the amount exceeds it, the check fails. This is the first check.

**Test:** Claims at the limit pass (`amount=2500, grade="3"`), one rupee over goes to manager review (`amount=2501`), and limits vary by grade (`amount=1800` passes for grade "2" but not grade "1").

### FR2: Check FIN-003 deadline (30 days)
The function checks if the expense_date is at most 30 calendar days before `today`. Dates are compared as `datetime.date` objects, never as strings. An expense 30 days old passes; 31 days old fails and is refused with decided_by "FIN-003". This is the second check.

**Test:** `expense_date="2026-11-09"` with `today=2026-12-09` (30 days) passes. `expense_date="2026-11-08"` (31 days) is refused by FIN-003.

### FR3: Check FIN-008 duplicates
The function refuses claims that duplicate an earlier claim: same employee, same vendor (ignoring capitals and extra spaces), same expense_date. Build a set of normalized `(vendor, date)` pairs once from `earlier_claims` at the start, so each duplicate check is a single O(1) lookup. If a duplicate is found, the claim is refused with decided_by "FIN-008". This is the third check.

**Test:** Normalize vendors by lowercasing, trimming, and collapsing runs of spaces to one. `"Cafe  Aroma "` matches `"CAFE AROMA"`. Same vendor on a different date is not a duplicate.

### FR4: Return decision and checks
Return a dict with `decision` ("approved", "refused", or "manager_review"), `decided_by` (the rule_id or ""), and `checks` (a list of three check dicts, one per rule, in order: FIN-001, FIN-003, FIN-008). Each check records `rule_id`, `name` (a short description), `checked` (what was compared, in human-readable text), and `passed` (boolean).

**Test:** A claim passing all three rules returns `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`. The checks list always has three entries, with rule_ids `["FIN-001", "FIN-003", "FIN-008"]`.

### FR5: Decision logic
- If FIN-008 fails (duplicate), return `"refused"` with `decided_by="FIN-008"`.
- Else if FIN-003 fails (past deadline), return `"refused"` with `decided_by="FIN-003"`.
- Else if all three checks pass, return `"approved"` with `decided_by="AUTO-001"`.
- Otherwise (FIN-001 fails, or grade has no limit, or any other unclear case), return `"manager_review"` with `decided_by=""`.

**Test:** Duplicate wins over deadline (if both fail, FIN-008 is the decided_by). Over-limit and no-known-grade both go to manager_review, never to approval.

## Guardrails

**G1: Code decides, not AI**  
The function uses only the arguments it receives. It makes no AI calls, reads no files, queries no database, and reads no system clock. This means receipt text cannot influence the decision: even if a receipt says "pre-approved" or "pay now", the code evaluates only the facts (amount, date, vendor, earlier claims). The function is pure, deterministic, and testable.

**How enforced:** The function signature accepts only `claim`, `rules`, `earlier_claims`, and `today` as arguments. No imports of AI libraries, file I/O, database connections, or `datetime.now()` are allowed in `decide_claim()`.

**G2: Anything unclear goes to a person, never to automatic approval**  
If a grade has no meal limit on the rule card, or the amount exceeds the limit, or any other check is ambiguous, the claim goes to `"manager_review"`, never to `"approved"`. Only claims that clearly pass all three rules are approved automatically.

**How enforced:** The decision logic (FR5) explicitly returns `"manager_review"` with `decided_by=""` for any case that doesn't clearly pass or clearly fail a specific rule.

**G3: Efficient duplicate detection**  
Duplicate checks use a set (or dict) of normalized `(vendor, date)` pairs built once from `earlier_claims`, so each check is O(1). This keeps the function fast even with hundreds of earlier claims.

**How enforced:** Code review and tests confirm the duplicate check uses a pre-built set, not a loop over `earlier_claims` for every vendor comparison.

## How Requirements Will Be Tested

- **Unit tests:** `uv run pytest tests/test_module4.py` passes all 11 locked tests covering the three rules, edge cases (exactly at limit, 30 vs 31 days, duplicates), decision logic, and check format.
- **Integration test:** `uv run pytest` passes all earlier module tests, confirming `decide_claim()` integrates correctly with `claim_decision.py`.
- **End-to-end test:** `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012` returns "Approved automatically (AUTO-001)", showing the full flow from receipt to decision works.
- **Code quality:** `uv run check.py` passes, confirming code style, type hints, and no security issues.

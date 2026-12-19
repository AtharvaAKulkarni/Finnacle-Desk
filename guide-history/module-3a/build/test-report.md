# Test Report: Module 3a - Expense Claims Tool

## Test Execution Summary

All tests have been executed and passed. This report quotes the real output from each test run.

## 1. Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module3a.py`

**Output:**
```
.......                                                                              [100%]
7 passed in 25.30s
```

**Result:** ✓ PASS - All 7 tests passed:
- `test_the_tool_exists` - Tool appears in MCP server's tool list
- `test_an_employee_sees_only_their_own_claims` - E017 sees only EXP-0033
- `test_claims_come_newest_first` - E012's claims sorted newest first (EXP-0031, EXP-0027)
- `test_each_claim_has_the_described_fields` - All 8 fields present with correct formats
- `test_the_tool_takes_no_inputs` - Input schema has no properties
- `test_a_call_with_no_asker_is_refused` - Calls without asker_id fail with error
- `test_an_unknown_employee_gets_no_claims` - E999 gets empty list

## 2. Manual Tool Check - Employee E017

**Command:** `uv run tools_check.py --as E017`

**Output:**
```
Claims for E017: 1
[
  {
    "claim_id": "EXP-0033",
    "employee_id": "E017",
    "expense_date": "2026-12-07",
    "vendor": "The Bay Leaf",
    "category": "client_entertainment",
    "amount": 4200,
    "status": "pending",
    "decided_by": "",
    "submitted_on": "2026-12-08"
  }
]
```

**Result:** ✓ PASS - E017 sees only their own claim EXP-0033, with all 8 fields correctly formatted (dates as YYYY-MM-DD, amount as number 4200).

## 3. Manual Tool Check - Employee E012

**Command:** `uv run tools_check.py --as E012`

**Output:**
```
Claims for E012: 2
[
  {
    "claim_id": "EXP-0031",
    "employee_id": "E012",
    "expense_date": "2026-12-02",
    "vendor": "Cafe Aroma",
    "category": "meal",
    "amount": 1840,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-12-02"
  },
  {
    "claim_id": "EXP-0027",
    "employee_id": "E012",
    "expense_date": "2026-11-20",
    "vendor": "Chai Point",
    "category": "meal",
    "amount": 420,
    "status": "approved",
    "decided_by": "AUTO-001",
    "submitted_on": "2026-11-21"
  }
]
```

**Result:** ✓ PASS - E012 sees only their own claims, newest first (EXP-0031 submitted 2026-12-02 before EXP-0027 submitted 2026-11-21). Both claims have employee_id E012. No other employee's claims appear.

## 4. Code Quality Checks

**Command:** `uv run check.py`

**Output:**
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed
✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✓ PASS - All 8 code quality and integration checks passed.

## Success Criteria Verification

All four success criteria from the module prompt are met:

1. ✓ `uv run pytest tests/test_module3a.py` passes - 7/7 tests passed
2. ✓ `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee
3. ✓ `uv run tools_check.py --as E012` lists only E012's claims (EXP-0031, EXP-0027), newest first
4. ✓ `uv run check.py` passes every line - 8/8 checks passed

## Security Verification

The implementation enforces all three guardrails:

- **G1 (No Cross-Employee Data Leakage):** E017 sees only EXP-0033, E012 sees only EXP-0031 and EXP-0027. No cross-contamination.
- **G2 (No Unauthenticated Access):** Test `test_a_call_with_no_asker_is_refused` verifies calls without asker_id fail.
- **G3 (No Output to stdout):** MCP server runs successfully without connection errors; all logging goes to stderr.


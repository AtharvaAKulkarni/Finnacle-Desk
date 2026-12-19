# Code Generation Plan: Module 3a - Expense Claims Tool

This plan lists every step needed to implement the `get_my_expense_claims` tool. Each checkbox will be ticked as the step is completed.

## Steps

### 1. Import csv module
- [x] Add `import csv` at the top of `finnacle_mcp_server/server.py` (after the existing imports)

### 2. Define empty input model
- [x] Create `GetMyExpenseClaimsInput` class as a Pydantic BaseModel with no fields
- [x] Add docstring: "The checked input of get_my_expense_claims. No fields: the tool takes no input."

### 3. Create tool function signature
- [x] Define `get_my_expense_claims(ctx: Context) -> str` function
- [x] Add `@mcp.tool()` decorator
- [x] Add comprehensive docstring describing what the tool returns, each field format, and that it takes no input

### 4. Implement asker validation
- [x] Call `asker_id_from(ctx)` to get the asker's employee ID
- [x] Check if asker_id is None
- [x] If None, raise ValueError with message "Cannot retrieve claims: the asker's identity is missing"
- [x] Add logging: `logger.info("get_my_expense_claims called by %s", asker_id)`

### 5. Read CSV file
- [x] Construct path to `data/expense_claims.csv` using `Path(__file__).parent.parent / "data" / "expense_claims.csv"`
- [x] Open the CSV file with utf-8 encoding
- [x] Create csv.DictReader to read rows as dictionaries

### 6. Filter and collect claims
- [x] Loop through CSV rows
- [x] For each row where `employee_id` matches `asker_id`, add to results list
- [x] Convert `amount` field from string to integer
- [x] Keep all eight fields: claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on

### 7. Sort claims newest first
- [x] Sort the results list by `submitted_on` field in descending order
- [x] Use `sorted(claims, key=lambda c: c["submitted_on"], reverse=True)`

### 8. Return JSON
- [x] Convert the sorted list to JSON string using `json.dumps(result, ensure_ascii=False)`
- [x] Return the JSON string

### 9. Run all tests
- [x] Run `uv run pytest tests/test_module3a.py` and verify all tests pass
- [x] Run `uv run tools_check.py --as E017` and verify only EXP-0033 is listed
- [x] Run `uv run tools_check.py --as E012` and verify only E012's claims appear, newest first
- [x] Run `uv run check.py` and verify all checks pass

## Success Criteria

All checkboxes above are ticked, and all four test commands show passing results with real output quoted in the test report.


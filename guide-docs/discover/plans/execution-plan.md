# Execution Plan: Module 3a - Expense Claims Tool

## Overview

This module adds one secure tool to the MCP server. The work is small and focused: implement a function that reads CSV data, filters by employee ID, and returns JSON.

## Files to Add

None. All work happens in existing files.

## Files to Modify

### 1. `finnacle_mcp_server/server.py`

**What will change:** Add the `get_my_expense_claims` tool function at the end of the file (after the comment "Module 3a: add the get_my_expense_claims tool below this line").

**Why:** This is where all MCP tools are registered. The existing `search_handbook` tool shows the exact pattern to follow.

**What the tool will do:**
1. Define an empty Pydantic input model (like `SearchHandbookInput` but with no fields)
2. Declare the tool function with `@mcp.tool()` decorator
3. Write a comprehensive docstring describing what it returns and that it takes no input
4. Read `asker_id` from metadata using `asker_id_from(ctx)` helper
5. If no asker_id, raise an error
6. Read `data/expense_claims.csv` using Python's csv.DictReader
7. Filter rows where `employee_id` matches the asker
8. Sort filtered claims by `submitted_on` date, newest first
9. Convert each claim to a dictionary with proper types (amount as number)
10. Return JSON using `json.dumps()`
11. Log the call to stderr using the logger

## Tests to Write

No new tests. The locked test file `tests/test_module3a.py` already has seven tests that fully specify the tool's behavior.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module3a.py` - must pass all tests
2. **Manual tool check:** `uv run tools_check.py --as E017` - should list only EXP-0033
3. **Manual tool check:** `uv run tools_check.py --as E012` - should list EXP-0031 and EXP-0027, newest first
4. **Code quality:** `uv run check.py` - must pass all checks

## What We Will Not Do

- **No new data files:** Use existing `data/expense_claims.csv` and `data/employees.csv` as-is
- **No changes to mcp_runtime.py:** The metadata passing already works
- **No changes to test files:** Tests are locked
- **No database or caching:** Read the CSV directly each time (simple and correct for this module's scope)
- **No employee validation:** If an employee ID doesn't exist, return empty list (per FR7)
- **No joining with employees.csv:** Return only fields from expense_claims.csv (per requirements)

## Order of Work

1. Add the empty input model (Pydantic BaseModel with no fields)
2. Add the tool function skeleton with decorator and docstring
3. Implement asker_id extraction and validation
4. Implement CSV reading and filtering
5. Implement sorting by submitted_on date
6. Implement JSON formatting and return
7. Add logging
8. Run tests and fix any issues

## Risk Mitigation

**Risk:** Accidentally allowing the model to specify an employee ID as input.
**Mitigation:** The input model has no fields, enforced by Pydantic. Test `test_the_tool_takes_no_inputs()` verifies this.

**Risk:** Returning another employee's claims due to filtering bug.
**Mitigation:** Filter with exact string match on employee_id. Tests verify E017 sees only EXP-0033, not E012's claims.

**Risk:** Breaking MCP connection with stdout output.
**Mitigation:** Use only `logger` for output, never `print()`. Review code before testing.


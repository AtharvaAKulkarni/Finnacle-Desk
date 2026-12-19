# Requirements: Module 3a - Expense Claims Tool

## Goal

Add a secure tool to the MCP server that allows employees to retrieve their own expense claims. The tool must enforce data privacy: an employee can only see their own claims, never another employee's data.

## Functional Requirements

### FR1: Tool Declaration
The tool `get_my_expense_claims` must be registered as an MCP tool in `finnacle_mcp_server/server.py` using the `@mcp.tool()` decorator, following the same pattern as `search_handbook`.

**Test:** The test `test_the_tool_exists()` checks that the tool appears in the MCP server's tool list.

### FR2: Zero-Input Interface
The tool must accept no input parameters. The Pydantic input model must have no fields, so the AI model has no way to specify which employee's claims to retrieve.

**Test:** The test `test_the_tool_takes_no_inputs()` verifies the tool's input schema has no properties.

### FR3: Identity from System
The tool must read the asker's employee ID from the request metadata using `getattr(ctx.request_context.meta, "asker_id", None)`. If no asker_id is present, the tool must raise an error with the message "Cannot retrieve claims: the asker's identity is missing".

**Test:** The test `test_a_call_with_no_asker_is_refused()` verifies that a call without asker_id fails with an error mentioning "asker".

### FR4: Data Filtering
The tool must return only the expense claims where the `employee_id` field matches the asker's ID. Claims of other employees must never be included.

**Test:** The test `test_an_employee_sees_only_their_own_claims()` checks that employee E017 sees only claim EXP-0033, and `test_claims_come_newest_first()` verifies that E012's claims all have employee_id E012.

### FR5: Sorting
Claims must be returned with the newest first, sorted by `submitted_on` date in descending order.

**Test:** The test `test_claims_come_newest_first()` verifies that E012's claims appear as EXP-0031 then EXP-0027 (submitted 2026-12-02 before 2026-11-21).

### FR6: Response Structure
The tool must return a JSON array. Each claim must include these fields:
- `claim_id` (string, e.g. "EXP-0033")
- `employee_id` (string, e.g. "E017")
- `expense_date` (string in YYYY-MM-DD format, e.g. "2026-12-07")
- `vendor` (string, e.g. "The Bay Leaf")
- `category` (string, e.g. "client_entertainment")
- `amount` (number in rupees, e.g. 4200)
- `status` (string, e.g. "pending" or "approved")
- `decided_by` (string, empty if pending)
- `submitted_on` (string in YYYY-MM-DD format, e.g. "2026-12-08")

**Test:** The test `test_each_claim_has_the_described_fields()` validates all eight fields are present and `expense_date` is formatted as "2026-12-07".

### FR7: Empty Result for Unknown Employee
If the asker_id is not found in any expense claims (e.g., a new employee or ID like E999), the tool must return an empty list, not an error.

**Test:** The test `test_an_unknown_employee_gets_no_claims()` expects an empty list for E999.

### FR8: Tool Description
The tool's docstring must describe what it returns, the format of each field (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input. This description is what the AI model sees when deciding whether to call the tool.

**Test:** Manual review of the docstring confirms it guides the model correctly.

## Guardrails

### G1: No Cross-Employee Data Leakage
**Risk:** An employee seeing another employee's expense claims violates data privacy and could expose sensitive financial information.

**Enforcement:** The tool reads `asker_id` from system-controlled metadata, never from model-generated arguments. The tool filters claims by exact employee_id match. The input schema is validated to have zero fields.

**Test:** The test suite verifies E017 sees only EXP-0033 (their claim), not E012's claims EXP-0031 and EXP-0027.

### G2: No Unauthenticated Access
**Risk:** A tool call without an asker could return all claims or fail silently, exposing data.

**Enforcement:** The tool checks for `asker_id` and raises an error immediately if it's None or missing, before reading any data.

**Test:** The test `test_a_call_with_no_asker_is_refused()` confirms the tool fails and returns an error when called without metadata.

### G3: No Output to stdout
**Risk:** The MCP server uses stdout for protocol messages. Any print() statement breaks the connection.

**Enforcement:** All logging must use the `logger` and go to stderr. No print() calls are allowed in the tool.

**Test:** The tool runs successfully in the MCP server without connection errors.

## How Requirements Will Be Tested

1. **Unit tests:** `uv run pytest tests/test_module3a.py` must pass all seven tests.
2. **Manual verification:** `uv run tools_check.py --as E017` returns only EXP-0033, and `--as E012` returns only E012's claims, newest first.
3. **Code quality:** `uv run check.py` validates code style and correctness.
4. **Integration:** The tool appears in the MCP server's tool list and responds to calls through `mcp_runtime.py` with the correct data format.


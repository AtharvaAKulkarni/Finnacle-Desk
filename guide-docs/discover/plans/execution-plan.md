# Execution Plan: Module 3b

## Files to Change

### 1. `guard.py`
Fill in `refusal_for(text, asker_id)`:
- Use regex `re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)` to find all staff IDs in the message.
- If any ID is found and it's not the asker's ID (case-insensitive comparison), return `{"title": "Cannot access other employee data", "reason": "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."}`.
- Otherwise return `None`.

### 2. `agent.py`
Fill in `answer(session, text, asker_id)` as a LangGraph StateGraph:

**State:** A TypedDict with:
- `conversation`: list of `types.Content` (the messages for Gemini, using `Annotated` with `operator.add` as the reducer so each step appends).
- `tools`: list of tool schemas (fetched once at the start).
- `asker_id`: string (the employee asking).
- `reply`: string (the model's final text, starts empty).
- `steps`: list of dicts (the "What I did" lines).
- `ai_calls`: int (count of AI calls).
- `input_tokens`, `output_tokens`, `total_tokens`: int (summed usage).
- `tool_results`: list of `{"name": str, "data": any}` (what each tool returned).

**Nodes:**
- `model_step`: Call `await model_tools.call_model(state["conversation"], state["tools"])`. Increment `ai_calls`. Add the usage to the token counters. Append the model's `content` to `conversation`. If the model returned text (no tool calls), store it in `reply`. Append an `ai_step()` to `steps`.
- `tool_step`: For each tool call in the last model reply, call `await model_tools.call_tool(session, name, arguments, state["asker_id"])`. Collect results (or exceptions if a tool failed). Append a `tool_step()` for each call to `steps`. Append each result to `tool_results`. Build the tool reply message with `model_tools.tool_reply()` and append it to `conversation`.

**Edges:**
- Start → `model_step`.
- `model_step` → router: if the model asked for tools and `ai_calls < MAX_AI_CALLS`, go to `tool_step`; otherwise END.
- `tool_step` → `model_step`.

**Return:** A dict with `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`.

## Tests to Write

No new tests are needed; the locked tests in `tests/test_module3b.py` cover all requirements. I will verify with:
- `uv run pytest tests/test_module3b.py` (all tests pass).
- The four `ask.py` commands from the success criteria.
- `uv run check.py`.

## What Will Not Be Done

- Modifying any given files (`mcp_runtime.py`, `model_tools.py`, `handler.py`, `tests/test_module3b.py`).
- Adding conversation memory, questions back to the user, or a YAML allow-list.
- Creating an extra test file (the locked tests are sufficient).

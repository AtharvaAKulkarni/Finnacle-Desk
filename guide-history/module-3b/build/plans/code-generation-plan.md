# Code Generation Plan: Module 3b

## Step 1: Implement the guard in `guard.py`
- [x] Import `re` at the top.
- [x] In `refusal_for(text, asker_id)`:
  - Use `re.findall(r'\bE\d{3}\b', text, re.IGNORECASE)` to extract all staff IDs from the message.
  - Check if any found ID (uppercased for comparison) differs from `asker_id.upper()`.
  - If yes, return `{"title": "Cannot access other employee data", "reason": "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."}`.
  - If no other IDs found, return `None`.

## Step 2: Set up imports and state in `agent.py`
- [x] Import: `import operator`, `import time`, `from typing import Annotated, TypedDict`, `from langgraph.graph import StateGraph, START, END`.
- [x] Import from `google.genai`: `types`.
- [x] Import from `mcp`: `ClientSession`.
- [x] Import from `model_tools`: `list_tools`, `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`.
- [x] Define `class AgentState(TypedDict)` with:
  - `conversation: Annotated[list[types.Content], operator.add]` (reducer appends).
  - `tools: list[dict]` (MCP tool schemas).
  - `asker_id: str`.
  - `reply: str`.
  - `steps: list[dict]`.
  - `ai_calls: int`.
  - `input_tokens: int`.
  - `output_tokens: int`.
  - `total_tokens: int`.
  - `tool_results: list[dict]`.

## Step 3: Implement the model step
- [x] Define `async def model_step(state: AgentState) -> dict`:
  - Call `result = await call_model(state["conversation"], state["tools"])`.
  - Increment `ai_calls` by 1.
  - Add `result["usage_metadata"]` to the token counters.
  - Create `ai_step_entry = ai_step(state["ai_calls"] + 1, result)` and append to `steps`.
  - If `result["text"]` is not empty, set `reply = result["text"]`.
  - Return a dict with updated fields and `conversation: [result["content"]]` (the reducer will append it).

## Step 4: Implement the tool step
- [x] Define `async def tool_step(state: AgentState) -> dict`:
  - Get the last message from `state["conversation"][-1]`.
  - Extract `tool_calls` from its parts (each part with `function_call`).
  - For each tool call:
    - Try `result = await call_tool(state["session"], call.name, call.args, state["asker_id"])`, catching exceptions as `result = exception`.
    - Append `tool_step(call.name, result, seconds)` to `steps`.
    - If not an exception, append `{"name": call.name, "data": result}` to `tool_results`.
    - Collect `(call, result)` for `tool_reply()`.
  - Build `tool_message = tool_reply(calls_and_results)`.
  - Return a dict with updated `steps`, `tool_results`, and `conversation: [tool_message]`.

## Step 5: Implement the routing edge
- [x] Define `def should_continue(state: AgentState) -> str`:
  - If `state["ai_calls"] >= MAX_AI_CALLS`, return `END`.
  - Get the last message from `state["conversation"][-1]`.
  - If it has tool calls (check `parts` for `function_call`), return `"tool_step"`.
  - Otherwise return `END`.

## Step 6: Build the graph and run it
- [x] In `answer(session, text, asker_id)`:
  - Call `tools = await list_tools(session)`.
  - Create initial state dict with `conversation: [types.Content(role="user", parts=[types.Part(text=text)])]`, `tools`, `asker_id`, and zeroed counters.
  - Build `graph = StateGraph(AgentState)`.
  - Add nodes: `graph.add_node("model_step", model_step)`, `graph.add_node("tool_step", tool_step)`.
  - Add edges: `graph.add_edge(START, "model_step")`, `graph.add_conditional_edges("model_step", should_continue)`, `graph.add_edge("tool_step", "model_step")`.
  - Compile: `app = graph.compile()`.
  - Run: `final_state = await app.ainvoke(initial_state)`.
  - Return dict with `reply`, `steps`, `ai_calls`, token counts, and `tool_results` from `final_state`.

## Step 7: Pass `session` to tool_step
- [x] Realize that `tool_step` needs the MCP `session` to call tools, but LangGraph nodes only receive `state`.
  - Solution: Add `session: ClientSession` to the state (not ideal but simplest), or use a closure.
  - **Closure approach**: Define `tool_step` inside `answer()` where `session` is in scope.
  - Move `model_step` inside `answer()` too for consistency.

## Step 8: Run tests
- [x] Run `uv run pytest tests/test_module3b.py` and fix any errors.
- [x] Run the four `ask.py` commands from success criteria.
- [x] Run `uv run check.py`.

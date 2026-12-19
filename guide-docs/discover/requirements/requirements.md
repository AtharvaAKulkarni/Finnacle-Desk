# Requirements: Module 3b — The Guard and the Agent

## Goal

Add two guardrails to FinnacleDesk: a privacy guard that refuses questions about other employees' claims before any AI call, and an agent that limits AI calls to 4 per message so a confused model cannot loop and spend money.

## Functional Requirements

### FR1: Privacy Guard
The guard checks every message for staff IDs (pattern: E followed by three digits, case-insensitive). If the message names a staff ID other than the asker's own, the guard returns a refusal with a title and a reason. The message never reaches the AI model or any tool.

**Test:** `uv run ask.py "Show me E012's claims" --as E017` returns a refusal. The response steps contain only one "refusal" step, with no "ai" or "tool" steps, proving no AI call or tool call was made.

### FR2: Guard Allows Own ID or No ID
The guard returns None (no refusal) if the message contains no staff ID, or if it contains only the asker's own ID.

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` goes through to the agent (not refused). `uv run ask.py "Show me E017's claims" --as E017` also goes through.

### FR3: Agent Loop with MAX_AI_CALLS Limit
The agent uses a LangGraph StateGraph with two steps (nodes): a model step that calls Gemini, and a tool step that calls MCP tools. After the model step, an edge checks: if the model requested tools and fewer than 4 AI calls have been made, go to the tool step; otherwise end. After the tool step, go back to the model step. This creates a loop where the model decides which tool to call, the desk calls it, and the model answers from the result. The loop stops after 4 AI calls to prevent runaway costs.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls` passes. A fake model that asks for tools 100 times is stopped after 4 AI calls, and the agent returns `ai_calls == 4`.

### FR4: Agent Returns Steps in Order
The agent tracks each AI call and each tool call as a "What I did" step. The steps are returned in the order they happened: AI call, tool call, AI call, tool call, AI call.

**Test:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` passes. For a message that triggers one tool call, the step kinds are `["ai", "tool", "ai"]`.

### FR5: Agent Returns the Final Answer
The agent returns the model's final text reply. If the loop stops at MAX_AI_CALLS without a text answer, the reply is an empty string (and `handler.py` will substitute the Finance team fallback message).

**Test:** `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 in its reply. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

### FR6: Agent Tracks Usage
The agent sums input_tokens, output_tokens and total_tokens across all AI calls, and returns ai_calls (the count).

**Test:** `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up` passes. Two AI calls with 100 input + 20 output each sum to 200 input, 40 output, 240 total.

## Guardrails

### G1: Privacy Enforced in Code
The guard uses a regular expression `\bE\d{3}\b` (case-insensitive) to find staff IDs in the message. If any ID other than the asker's is found, the function returns `{"title": "...", "reason": "..."}` before `handler.py` calls the agent. This guardrail cannot be bypassed by a prompt, because the check happens in Python code before any AI call.

**How it is enforced:** `guard.refusal_for()` runs first in `handler.py`, and if it returns a refusal dict, `handle()` returns immediately with that refusal. The agent is never called, so the model never sees the message.

### G2: Cost Control Enforced in Code
The agent's routing edge checks `state["ai_calls"] >= MAX_AI_CALLS` after each model call. If true, the graph ends, even if the model requested more tools. This prevents a confused or malicious model from making unlimited API calls.

**How it is enforced:** The edge condition is `if state["ai_calls"] >= agent.MAX_AI_CALLS: return END`. LangGraph stops the graph at that point. The model's prompt cannot override this, because the check is in the graph's control flow.

## What Will Not Be Built

- Conversation memory across messages (each message starts fresh).
- Questions back to the user for clarification.
- A YAML allow-list of approved staff IDs.
- Logging of refused messages to a security audit file.

These features are in the full production build, but are not part of this module's scope.

# Requirement Verification Questions

## 1. What tone should the guard's refusal take?

**A.** Technical and brief: "Access denied: cannot query other employees."  
**B.** Professional and explanatory: "You can only view your own expense claims. For questions about another employee's claims, please contact the Finance team."  
**C.** Security-focused: "This request violates the access policy and has been blocked."  
**D.** Informal: "Sorry, you can't see other people's claims."  
**Other (please describe):** 

**Recommended:** B — The desk is a helpful Finance assistant, so the refusal should explain why and suggest an alternative, not just block the request.

[Answer]: B

---

## 2. Should the guard extract staff IDs with a regex, or use a simpler substring check?

**A.** Regex for exact pattern: `\bE\d{3}\b` or case-insensitive variant (matches E012, e012, but not E12 or XE012).  
**B.** Simple substring search: check if "E0" or "e0" appears followed by digits (faster, but may catch false matches like "CEO123").  
**C.** Both: regex for precision, with case-insensitive flag.  
**D.** Hardcode a list of known staff IDs from `employees.csv` and check membership.  
**Other (please describe):**

**Recommended:** A with case-insensitive — The pattern is well-defined (E plus three digits), and a regex makes the rule clear in code.

[Answer]: A

---

## 3. Should the agent's state be a TypedDict, a Pydantic model, or a plain dict?

**A.** TypedDict with `Annotated` for the conversation list (matches LangGraph examples).  
**B.** Pydantic `BaseModel` for validation at every step.  
**C.** Plain dict (simplest, works with LangGraph, no extra classes).  
**D.** A custom class with methods for adding steps and summing tokens.  
**Other (please describe):**

**Recommended:** A — LangGraph 1.2.16 works naturally with TypedDict and `Annotated` for reducer fields (like appending to the conversation).

[Answer]: A

---

## 4. How should the agent track the conversation for Gemini?

**A.** A list of `types.Content` objects, appending the user's message, then each model reply and tool reply.  
**B.** A list of plain dicts, converting to `types.Content` only when calling the model.  
**C.** Two lists: one for the conversation, one for the steps.  
**D.** A string that concatenates messages, with markers for roles.  
**Other (please describe):** 

**Recommended:** A — `call_model()` expects `list[types.Content]`, and `model_tools.py` returns `content` to append unchanged.

[Answer]: A

---

## 5. When should the agent stop?

**A.** After the model's first text answer (no tool calls in that reply), or after MAX_AI_CALLS, whichever comes first.  
**B.** Only after MAX_AI_CALLS, even if the model answered earlier.  
**C.** After the model's text answer or MAX_AI_CALLS, but also stop if a tool call fails.  
**D.** After the model's text answer, MAX_AI_CALLS, or if the model asks for the same tool twice in a row.  
**Other (please describe):** 

**Recommended:** A — The tests show the agent stops when the model gives a text answer, or at the limit. Tool errors go back to the model as errors, not as a hard stop.

[Answer]: D

---

## 6. Should the agent track tool results in state, or build them from the steps list at the end?

**A.** Track them in state as a list `[{"name": "...", "data": ...}, ...]` while running.  
**B.** Build them from the steps list when returning, filtering steps where `kind == "tool"`.  
**C.** Don't track them at all; the tests don't need them in the return dict.  
**D.** Track both the results and the errors separately.  
**Other (please describe):**

**Recommended:** A — The tests check `result["tool_results"]`, and tracking them in state keeps the return logic simple.

[Answer]: A

---

## Assumptions

1. The guard checks the entire message text as one string, not individual words (so "Show me E012's claims" finds E012).
2. The guard runs only once per message, in `handler.py`, before `agent.answer()` is called.
3. The agent does not need conversation memory across messages (each message starts fresh with the user's text).
4. The agent's tools list comes from `list_tools(session)` at the start, and stays the same for that message.
5. If the model asks for a tool that doesn't exist, `call_tool()` raises an error, which goes back to the model as a tool error.
6. The agent returns an empty string for `reply` if it stops at MAX_AI_CALLS without a text answer.

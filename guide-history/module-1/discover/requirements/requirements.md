# Requirements — Module 1: The Gemini call

## Goal

Fill the body of `call_gemini(message_text, system_instruction)` in `gemini_client.py` so FinnacleDesk can send each employee question to Gemini and show the answer with accurate token counts. The call must be reliable (retrying when Gemini is busy) and transparent (reporting real token usage so LangSmith can calculate cost).

## Functional requirements

**R1 — Call Gemini with the question and system instruction**

The function must create a Gemini client with the API key from the environment (`os.getenv("GEMINI_API_KEY")`) and call `client.models.generate_content()` with:
- `model=MODEL_NAME` (the constant from the top of the file)
- `contents=message_text` (the user's question)
- `config=types.GenerateContentConfig(system_instruction=system_instruction)` (the desk's persona)

**How tested:** `test_it_sends_the_question_and_the_instruction()` checks that the fake Gemini received the correct model name, contents and config.

---

**R2 — Return the answer text, real token counts, and duration**

The function must return a dict with three keys:
- `reply`: the answer's `.text` property, or `""` if there is none
- `usage_metadata`: a dict with `input_tokens`, `output_tokens`, `total_tokens`, read from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`)
- `duration`: the total seconds the call took (a float), from first attempt to final result, including any waits between retries

Token counts must be read from the response, never estimated or invented. LangSmith calculates cost from these numbers.

**How tested:**
- `test_it_returns_the_answer()` checks the reply text matches what Gemini sent.
- `test_it_returns_the_real_token_counts()` checks the usage_metadata dict has the exact counts from the fake response (12, 5, 17).
- `test_it_reports_how_long_the_call_took()` checks duration is a number >= 0.

---

**R3 — Retry failed calls, up to 3 attempts in all**

If `generate_content()` raises any exception, the function must retry the call. Use tenacity with:
- `stop_after_attempt(3)`: at most 3 attempts total
- `wait_exponential(multiplier=1, min=1, max=4)`: wait 1 second after the first failure, up to 4 seconds after the second

After 3 failed attempts, raise `GeminiAPIError` with a short message describing the problem.

**How tested:**
- `test_a_failure_is_retried()` injects one `RuntimeError` then succeeds, checking that 2 calls were made and the reply came back.
- `test_it_gives_up_after_three_attempts()` injects 5 failures and checks that only 3 calls were made and `GeminiAPIError` was raised.

---

## Guardrails

**G1 — The API key never appears in logs or files**

The key is read from `.env` with `os.getenv()`. The function must never print, log, or write the key anywhere. The existing logging setup logs at INFO level, but the key value must not appear in any message.

**How enforced:** The key stays in the environment variable. The only use is passing it to `genai.Client(api_key=...)`, which the SDK handles internally.

**How tested:** At Finish, run `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files. This searches for Gemini and LangSmith key patterns; it must find nothing.

---

**G2 — Token counts are always real, never estimated**

LangSmith's cost tracking depends on the token counts in `usage_metadata` being the actual numbers Gemini charges. The function must read them from the response's `usage_metadata` and must never make them up or estimate them.

**How enforced:** The return statement reads `usage_metadata.prompt_token_count`, `.candidates_token_count`, `.total_token_count` directly from the response object.

**How tested:** `test_it_returns_the_real_token_counts()` checks the dict exactly equals the fake response's counts, with an assertion message that says "Read the counts from the response's usage_metadata; never make them up."

---

**G3 — No changes to given files**

The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) and the `@traceable` decorator in `gemini_client.py` must stay exactly as they are. Only the body of `call_gemini()` changes.

**How enforced:** Follow the execution plan, which lists only `gemini_client.py`.

**How tested:** Manual review before commit: check `git status` shows only `gemini_client.py` and the new `guide-docs/` files.

---

## Success criteria (from the module prompt)

The module is complete when all three of these pass, with real output printed:

1. **`uv run pytest tests/test_module1.py`** — all tests pass (the live test is skipped unless `RUN_LIVE=1`)
2. **`uv run ask.py "What is FinnacleDesk?" --as E012`** — prints a JSON reply with token counts > 0 in the `usage` section
3. **`uv run check.py`** — every check line says PASS

# Requirements questions — Module 1

These are the questions I need answered before writing the requirements.
Mark your answer on the `[Answer]:` line under each question.

---

**Q1 — What should `call_gemini()` return when Gemini's response has no text?**

The docstring says return `""` for the reply, and the tests only check the happy path.
I want to confirm this is the right behaviour so I write the requirement correctly.

- A. Return `""` for the reply, with real token counts from the response (recommended — matches the docstring)
- B. Raise `GeminiAPIError` immediately
- C. Return a fixed fallback string like `"No reply"`
- D. Other (please describe)

[Answer]:A

---

**Q2 — Should the retry cover *all* exceptions from `generate_content()`, or only specific ones?**

The tests inject a plain `RuntimeError`, but in production Gemini might raise its own SDK exceptions.
Catching everything is simpler; catching specific types is safer.

- A. Catch all exceptions (recommended — the tests use `RuntimeError`, this matches them and keeps the code simple)
- B. Catch only `google.api_core` or SDK-specific exceptions
- C. Catch everything except `KeyboardInterrupt` and `SystemExit`
- D. Other (please describe)

[Answer]:A

---

**Q3 — Does `duration` need to include *all* retry attempts, or just the successful one?**

The docstring says "including any retries", but I want to confirm so the requirement is precise.

- A. Total wall-clock time from first attempt to final result, including waits between retries (recommended — matches the docstring)
- B. Time of the last (successful or final failed) attempt only
- C. The shortest of the attempts
- D. Other (please describe)

[Answer]:A

---

## My assumptions

These are things the prompt makes clear enough that I do not need to ask about them.
I will build on them unless you tell me otherwise.

1. **Only `gemini_client.py` changes.** No other source file is touched.
2. **The `@traceable` decorator and all imports above `call_gemini()` stay exactly as given.** I add code only inside the function body.
3. **`pyproject.toml` is not changed.** All needed libraries (`tenacity`, `google-genai`, `langsmith`) are already listed.
4. **The retry waits use tenacity exactly as the rules state:** `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`.
5. **The API key is read with `os.getenv("GEMINI_API_KEY")` every time the function is called**, so a fresh client is created per call. This matches the rule and the test fixture, which patches the env var at call time.
6. **`usage_metadata` fields map as:** `input_tokens ← prompt_token_count`, `output_tokens ← candidates_token_count`, `total_tokens ← total_token_count`.

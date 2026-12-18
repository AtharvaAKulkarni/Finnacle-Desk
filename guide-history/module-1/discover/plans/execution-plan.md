# Execution plan — Module 1

## What will change

**File to modify:**
- `gemini_client.py` — replace the `raise NotImplementedError(...)` line in the `call_gemini()` function body with the implementation

**No other files change.** The given files (`handler.py`, `main.py`, `ask.py`, `check.py`, `ui/`, `tests/test_module1.py`) stay as they are.

## Implementation order

### 1. Fill `call_gemini()` function body in `gemini_client.py`

The existing function has the `@traceable` decorator and an empty body that raises `NotImplementedError`. I will replace the body with:

a. **Start timing** — record the start time with `time.time()` so we can calculate total duration

b. **Define the retry-wrapped inner function** — wrap the actual Gemini call with tenacity's `@retry` decorator using:
   - `stop=stop_after_attempt(3)` — at most 3 attempts
   - `wait=wait_exponential(multiplier=1, min=1, max=4)` — exponential backoff

c. **Inside the inner function:**
   - Create the Gemini client: `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
   - Call `client.models.generate_content()` with:
     - `model=MODEL_NAME`
     - `contents=message_text`
     - `config=types.GenerateContentConfig(system_instruction=system_instruction)`
   - Return the response object

d. **Call the inner function and handle exceptions:**
   - Try calling the inner function
   - If it succeeds, extract the reply text (`.text`, or `""` if missing) and token counts from `usage_metadata`
   - If all retries fail (tenacity raises `RetryError`), raise `GeminiAPIError` with a short message

e. **Calculate duration** — `time.time() - start_time`

f. **Return the result dict** with keys: `reply`, `usage_metadata` (with `input_tokens`, `output_tokens`, `total_tokens`), `duration`

### 2. Run the tests

Run `uv run pytest tests/test_module1.py` to verify all tests pass (the live test will be skipped).

### 3. Test through the CLI

Run `uv run ask.py "What is FinnacleDesk?" --as E012` to verify the function works with the real Gemini API and returns token counts.

### 4. Run the full check

Run `uv run check.py` to verify all integration checks pass.

## What will NOT be done

- **No changes to any other files** — the handler, main, UI, tests, or configuration files stay exactly as given
- **No extra error handling beyond retry** — the requirements say catch all exceptions for retry; any other error handling would be extra
- **No logging of the API key** — the key is passed to `genai.Client()` and never printed or logged
- **No estimated token counts** — if Gemini's response somehow lacks `usage_metadata`, that would be an unexpected error; we do not make up fallback values
- **No extra tests** — the given test file is locked; if I wanted to add tests, they would go in a new file, but the module prompt does not ask for extra tests

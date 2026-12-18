# Code generation plan — Module 1

This is the step-by-step plan for filling `call_gemini()`. I will tick each checkbox as I complete the step.

---

## Step 1: Record the start time
- [x] At the top of the function body, capture `start_time = time.time()` so we can calculate the total duration including retries

---

## Step 2: Define the retry decorator
- [x] Import `RetryError` from `tenacity` at the top of the file (it is already imported in the existing imports)
- [x] Create an inner function decorated with `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))`
- [x] This inner function will contain the actual Gemini API call

---

## Step 3: Implement the inner function that calls Gemini
- [x] Create a Gemini client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [x] Call `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=types.GenerateContentConfig(system_instruction=system_instruction))`
- [x] Return the response object

---

## Step 4: Call the inner function and handle success
- [x] Wrap the call to the inner function in a try/except block
- [x] On success, extract `reply = response.text` (use `getattr(response, "text", "")` to safely return `""` if text is missing)
- [x] Extract token counts from `response.usage_metadata`:
  - `input_tokens = response.usage_metadata.prompt_token_count`
  - `output_tokens = response.usage_metadata.candidates_token_count`
  - `total_tokens = response.usage_metadata.total_token_count`

---

## Step 5: Handle retry exhaustion
- [x] Catch `RetryError` (or the base `Exception` after retries are exhausted by tenacity)
- [x] Raise `GeminiAPIError` with a short message like `"Gemini API unavailable after 3 attempts"`

---

## Step 6: Calculate duration and return the result
- [x] Calculate `duration = time.time() - start_time`
- [x] Return a dict with:
  - `"reply": reply`
  - `"usage_metadata": {"input_tokens": input_tokens, "output_tokens": output_tokens, "total_tokens": total_tokens}`
  - `"duration": duration`

---

## Step 7: Run the tests
- [x] Run `uv run pytest tests/test_module1.py` and verify all tests pass
- [x] Check the output summary line shows all passed (the live test should be skipped)

---

## Step 8: Test with the CLI
- [x] Run `uv run ask.py "What is FinnacleDesk?" --as E012`
- [x] Verify the JSON output has a `"reply"` field with text
- [x] Verify the `"usage"` section shows `input_tokens`, `output_tokens`, `total_tokens` all greater than 0

---

## Step 9: Run the full check
- [x] Run `uv run check.py`
- [x] Verify all checks print PASS

---

## Step 10: Write the test report
- [x] Create a short test report quoting the real output from steps 7, 8, and 9

# Test report — Module 1

## Unit tests (pytest)

Command: `uv run pytest tests/test_module1.py`

Output:
```
......s                                                                  [100%]
6 passed, 1 skipped in 4.84s
```

**Result:** ✅ All 6 tests pass. The 7th test (live Gemini call) is skipped as expected.

---

## CLI test (ask.py)

Command: `uv run ask.py "What is FinnacleDesk?" --as E012`

Output (JSON reply):
```json
{
  "reply": "I am FinnacleDesk, the FinWorks employee service desk assistant. I'm here to help you with HR, IT, and internal support questions. How can I assist you today?",
  "steps": [
    {
      "kind": "ai",
      "title": "Asked Gemini",
      "seconds": 3.26,
      "tokens": 82
    }
  ],
  "usage": {
    "ai_calls": 1,
    "input_tokens": 44,
    "output_tokens": 38,
    "total_tokens": 82,
    "seconds": 3.26
  }
}
```

**Result:** ✅ Reply received with real token counts: `input_tokens: 44`, `output_tokens: 38`, `total_tokens: 82` (all > 0)

---

## Full integration check (check.py)

Command: `uv run check.py`

Output (summary):
```
============================================================
FinnacleDesk Module 1 - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
============================================================
Results: 7/7 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✅ All 7 checks pass

---

## Conclusion

All three success criteria met:
1. ✅ `uv run pytest tests/test_module1.py` passes (6 passed, 1 skipped)
2. ✅ `uv run ask.py "What is FinnacleDesk?" --as E012` prints reply with real token counts > 0
3. ✅ `uv run check.py` passes every line (7/7 checks)

The implementation is complete and working correctly.

# Test report — Module 2

## Unit tests (pytest)

Command: `uv run pytest tests/test_module2.py`

Output:
```
......s                                                                       [100%]
6 passed, 1 skipped in 3.48s
```

**Result:** ✅ All 6 tests pass. The 7th test (live search) is skipped as expected.

---

## Index building (build_index.py)

Command: `uv run build_index.py`

Output (final lines):
```
2026-12-18 15:59:59,300 - __main__ - INFO - ============================================================
2026-12-18 15:59:59,300 - __main__ - INFO - ✓ Index building complete!
2026-12-18 15:59:59,300 - __main__ - INFO -   - Handbook: handbook\finance-policy.md
2026-12-18 15:59:59,300 - __main__ - INFO -   - Index: chroma_data/
2026-12-18 15:59:59,300 - __main__ - INFO -   - Rules indexed: 12
2026-12-18 15:59:59,300 - __main__ - INFO - ============================================================
```

**Result:** ✅ Successfully parsed 12 rules and built the index

---

## CLI test - meal limit question

Command: `uv run ask.py "What is my meal limit?" --as E012`

Output (JSON reply, citations section):
```json
{
  "reply": "Your meal limit depends on your grade, as set out in rule HR-017 and rule FIN-001:\n\n* **Grade 1:** ₹1,500 per meal (the whole bill)\n* **Grade 2:** ₹2,000 per meal (the whole bill)\n* **Grade 3:** ₹2,500 per meal (the whole bill)\n\nThis applies to a meal for FinWorks staff only, during business travel or a working day spent on client work (FIN-001).",
  "citations": [
    {
      "id": "FIN-001",
      "title": "Meals",
      "text": "A meal for FinWorks staff only, during business travel or a working day spent on client work, up to your grade's limit per meal (the whole bill):\n\n* Grade 1: ₹1,500  \n* Grade 2: ₹2,000  \n* Grade 3: ₹2,500\n\nYour grade is set out in HR-017. If a client eats with you, it is client entertainment (FIN-007), not a meal.",
      "source": "FinWorks Finance Policy",
      "score": 0.71
    }
  ],
  "confidence": {
    "level": "verified",
    "score": 0.71
  }
}
```

**Result:** ✅ Reply cites FIN-001, and citations list contains only FIN-001 (the reply also mentions HR-017, but doesn't cite it with the FIN-NNN pattern, so it's not shown as a source). Confidence is "verified" (score 0.71 ≥ 0.7).

---

## CLI test - made-up rule FIN-099

Command: `uv run ask.py "What does rule FIN-099 say?" --as E012`

Output (JSON reply):
```json
{
  "reply": "The handbook passages provided do not contain rule FIN-099. If you have questions about rules not covered in the handbook, please ask the Finance team.",
  "confidence": {
    "level": "unsure",
    "score": 0.75,
    "note": "The answer cites no handbook rule."
  }
}
```

**Result:** ✅ No citations array (meaning no valid rule IDs were cited). Confidence is "unsure" with note explaining no handbook rule was cited. FIN-099 correctly filtered out.

---

## Full integration check (check.py)

Command: `uv run check.py`

Output (summary):
```
============================================================
FinnacleDesk - Setup Verification
============================================================
PASS: All .env settings have values
PASS: GET / returns the chat page
PASS: GET /api/employees returns staff list
PASS: POST /api/chat returns reply, steps, usage
PASS: Gemini answers test question
PASS: LangSmith tracing is configured
PASS: handle() returns a reply
PASS: Handbook index exists
============================================================
Results: 8/8 checks passed

✓ All checks passed! FinnacleDesk is ready to use.
```

**Result:** ✅ All 8 checks pass (including the new "Handbook index exists" check for Module 2)

---

## Conclusion

All five success criteria met:

1. ✅ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✅ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✅ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001, citations list only FIN-001
4. ✅ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✅ `uv run check.py` passes every line (8/8 checks)

The implementation is complete and working correctly. RAG is now functional: the desk searches the handbook, retrieves relevant passages, gives them to Gemini, and shows only the sources the search actually found.

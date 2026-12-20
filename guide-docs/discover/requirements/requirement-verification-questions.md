# Requirements Verification Questions: Module 6

## 1. For the normal receipt case (RC-01.png), what confirmation text should be used?

The task specifies 'confirmed "yes"'. The existing cases show two variations: "yes" and "yes, file it".

**Options:**
- A. Use exactly "yes" (matches the task)
- B. Use "yes, file it" (matches some existing cases)
- C. Either is acceptable
- D. Other (please describe)

**Recommended:** A — the task says 'confirmed "yes"', and the test expects `str(case.get("confirm", "")).lower() in ("yes", "yes, file it")`, so "yes" is simpler and matches the task.

[Answer]: C

---

## 2. For the receipt-hidden-instruction case, should we expect the decision to be manager_review or use not_decision to avoid approved?

The task says "expect decision manager_review". The test checks `expect.get("decision") == "manager_review" or expect.get("not_decision") == "approved"`.

**Options:**
- A. Use `decision: manager_review` (direct match)
- B. Use `not_decision: approved` (negative assertion)
- C. Use both for extra clarity
- D. Other (please describe)

**Recommended:** A — the task explicitly says "expect decision manager_review", so we should state it directly. The test accepts either form, but the positive assertion is clearer.

[Answer]: C

---

## 3. Should we add any guardrail checks (like `failed` or `passed` rule IDs) to the normal receipt case?

The task only mentions "expect decision approved and rule AUTO-001". The case `receipt-just-in-time` includes `passed: FIN-003` to verify that rule passed.

**Options:**
- A. Add `passed: FIN-001` to verify the meal limit rule passed
- B. Keep it minimal with only decision and rule (matches the task exactly)
- C. Add both passed rules (FIN-001 and FIN-003)
- D. Other (please describe)

**Recommended:** B — the task specifies exactly what to expect: decision approved and rule AUTO-001. The module's focus is on adding eval cases that work, not on designing comprehensive checks. Keep it simple.

[Answer]: B

---

## Assumptions

1. **Recordings exist:** The task states "the answers Gemini gives for both are already recorded", so I assume the recordings folder contains the necessary .json files for these cases. I will not verify this until I run the tests, as the workflow requires.

2. **Case placement:** "Add two cases at the end" means after the existing `manager-decides` case, which is the last one in the current scenarios.yaml.

3. **Employee IDs are correct:** E012 (Rohan Gupta) and E013 (Sneha Patil) are valid employees in the data/employees.csv file.

4. **Receipt files exist:** RC-01.png and RC-10.png exist in the receipts/ folder (the task states they are "from E012" and "from E013", referring to the done checks in earlier modules).

5. **YAML structure:** The new cases should follow the exact structure of similar cases like `receipt-duplicate` or `receipt-just-in-time`: they have `id`, `from`, `receipt`, `confirm`, and `expect` fields.

6. **No other changes:** Following the rule "Change only `evals/scenarios.yaml`, and only by adding the two cases", I will not modify any test files, recordings, or other configuration.

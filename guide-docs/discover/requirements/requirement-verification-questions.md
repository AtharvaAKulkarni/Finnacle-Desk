# Requirement Verification Questions: Module 4

## Question 1: What happens when a claim has multiple failures?

For example, if a claim is both over the limit AND past the deadline, which decision and decided_by should be returned?

**Options:**
- A. Return "refused" with the first failing rule (the limit check, FIN-001)
- B. Return "refused" with the second failing rule (the deadline, FIN-003)
- C. Return "manager_review" with decided_by "" because there are multiple problems
- D. **Other (please describe)**

**Recommended:** C — "manager_review" because it's not clearly fine. The docstring says refusal is only for FIN-008 (duplicate) or FIN-003 (deadline), and "anything not clearly fine goes to manager_review".

**Rationale:** Looking at the tests and docstring, refusal happens only when FIN-003 or FIN-008 fails on its own. If the limit fails, we go to manager_review. If both limit and deadline fail, it's still not clearly fine, so manager_review is safer.

[Answer]: C


## Question 2: When comparing vendors for duplicates, should punctuation matter?

For example, should "Cafe-Aroma" match "Cafe Aroma" or "Café Aroma"?

**Options:**
- A. **Exact match after normalizing: lowercase, trim, collapse spaces (recommended)** — the docstring says "ignoring capitals and extra spaces", nothing about punctuation
- B. Remove all punctuation before comparing
- C. Remove all non-alphanumeric characters before comparing
- D. Other (please describe)

**Recommended:** A — the docstring is specific: "ignoring capitals and extra spaces". Hyphens and accents are not mentioned, so they stay.

**Rationale:** The requirement says vendors match "ignoring capitals and extra spaces". The test has `"Cafe  Aroma "` matching `"CAFE AROMA"`. I'll normalize by lowercasing, stripping outer spaces, and collapsing runs of spaces inside to one, but leave punctuation intact.

[Answer]: A


## Question 3: What rule_id should be in the FIN-001 check result?

The check tests whether the amount is at or under the meal limit.

**Options:**
- A. **"FIN-001" (recommended)** — it's the meal limit rule
- B. "AUTO-001" — because automatic approval depends on it
- C. Both, in separate check entries
- D. Other (please describe)

**Recommended:** A — the docstring lists "three rules" and the test expects `["FIN-001", "FIN-003", "FIN-008"]`.

**Rationale:** The test `test_a_claim_that_passes_all_three_rules_is_approved` asserts the checks have rule_ids `["FIN-001", "FIN-003", "FIN-008"]`, so each of the three rules gets one check.

[Answer]: A


## Question 4: What should the "checked" field contain for each rule?

**Options:**
- A. **A human-readable description of what was compared (recommended)** — e.g. "₹2501 against limit ₹2500 for grade 3"
- B. The rule's parameter name and value
- C. A short code or identifier
- D. Other (please describe)

**Recommended:** A — the test `test_each_check_says_what_was_compared` asserts that `check["checked"]` exists and is truthy, so it should be a readable string showing what was actually compared.

**Rationale:** The test checks that `check["checked"]` exists and is a non-empty value. For learning and audit purposes, it should clearly show what values were compared, like "₹2600 against limit ₹2500 for grade 3".

[Answer]: A


## Assumptions

Based on the docstring, tests, and given files, I'm assuming:

1. **Dates arrive as strings in YYYY-MM-DD format** (from `expense_date` field) and need to be converted to `datetime.date` objects for comparison.

2. **The "max_age_days" is inclusive:** 30 days old passes, 31 fails. This is explicit in the docstring: "at most max_age_days old passes (30 days passes, 31 fails)".

3. **The three checks always run and are always returned** in the checks list, even if an earlier one fails. The test expects all three rule_ids in every result.

4. **If a grade has no entry in the meal_limit dict**, we return "manager_review" with decided_by "" (the test `test_no_known_limit_for_the_grade_goes_to_the_manager` confirms this).

5. **The function is pure**: no side effects, no I/O. Everything needed arrives as arguments, making it trivial to test.

6. **Rule execution order matters for decided_by**: if multiple rules fail, the duplicate check (FIN-008) wins over the deadline (FIN-003), shown in `test_a_duplicate_wins_over_the_deadline`.

Please confirm these assumptions or let me know if anything needs adjustment.

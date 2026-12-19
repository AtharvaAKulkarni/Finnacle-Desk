# Code Generation Plan: Module 4

## File: claim_rules.py

### Step 1: Helper function to normalize vendor names
- [x] Write a helper function `_normalize_vendor(vendor: str) -> str` inside `claim_rules.py`
- [x] Lowercase the vendor string
- [x] Strip leading and trailing whitespace
- [x] Collapse runs of internal spaces to a single space using a regex or split/join
- [x] Return the normalized string
- [x] **Why:** Vendors match "ignoring capitals and extra spaces" per the docstring. This helper will be used once to build the duplicate set, and once per claim to check against it.

### Step 2: Helper function to format currency
- [x] Write a helper function `_rupees(amount: float) -> str` inside `claim_rules.py`
- [x] Format as "₹X" with comma separators and no decimal places if the amount is a whole number, else two decimal places
- [x] Return the formatted string
- [x] **Why:** The "checked" field in each check should show human-readable currency values like "₹2,500" for audit and learning purposes.

### Step 3: Build the duplicate detection set
- [x] At the start of `decide_claim()`, create an empty set called `earlier_vendor_dates`
- [x] Loop through `earlier_claims`, and for each claim extract `vendor` and `expense_date`
- [x] Normalize the vendor using `_normalize_vendor()`
- [x] Add the tuple `(normalized_vendor, expense_date)` to the set
- [x] **Why:** Building the set once makes each duplicate check O(1) instead of O(n), keeping the function fast even with many earlier claims.

### Step 4: Parse the expense_date to a date object
- [x] Extract `expense_date` from the `claim` dict (it's a string in YYYY-MM-DD format)
- [x] Parse it to a `datetime.date` object using `date.fromisoformat(expense_date)`
- [x] Store it in a variable `expense_date_obj`
- [x] **Why:** Dates must be compared as date objects, not strings, per the requirements. This ensures "2026-11-08" is correctly identified as 31 days before "2026-12-09".

### Step 5: Check FIN-001 meal limit by grade
- [x] Extract `grade` and `amount` from the `claim` dict
- [x] Look up `grade` in `rules["meal_limit"]` to get the limit (returns a float or None if grade not found)
- [x] Compare `amount` to the limit: passes if the grade has a limit and `amount <= limit`
- [x] Build the check dict:
  - `rule_id`: `"FIN-001"`
  - `name`: `"Meal limit by grade"`
  - `checked`: A string showing the amount, limit, and grade, e.g. "₹2,600 against limit ₹2,500 for grade 3" (or "no limit found for grade X" if the grade has no entry)
  - `passed`: `True` if the check passed, `False` otherwise
- [x] Store this check in a list called `checks`
- [x] **Why:** This is the first of the three rules. The check must record exactly what was compared so the student can see why a claim passed or failed.

### Step 6: Check FIN-003 deadline (30 days)
- [x] Calculate the age in days: `(today - expense_date_obj).days`
- [x] The check passes if `age <= rules["max_age_days"]` (which is 30)
- [x] Build the check dict:
  - `rule_id`: `"FIN-003"`
  - `name`: `"Deadline (30 days)"`
  - `checked`: A string showing the expense date, today's date, and the age, e.g. "expense date 2026-11-08 is 31 days old (today 2026-12-09)"
  - `passed`: `True` if the check passed, `False` otherwise
- [x] Append this check to the `checks` list
- [x] **Why:** This is the second rule. Comparing dates as `datetime.date` objects gives the correct number of days, and the "checked" field shows the student exactly what was compared.

### Step 7: Check FIN-008 duplicate
- [x] Normalize the claim's vendor using `_normalize_vendor(claim["vendor"])`
- [x] Create a tuple `(normalized_vendor, claim["expense_date"])`
- [x] Check if this tuple is in the `earlier_vendor_dates` set
- [x] The check passes if the tuple is NOT in the set (not a duplicate)
- [x] Build the check dict:
  - `rule_id`: `"FIN-008"`
  - `name`: `"Duplicate check"`
  - `checked`: A string showing the vendor and date, e.g. "vendor 'Cafe Aroma' on 2026-12-07: duplicate found" or "...no duplicate"
  - `passed`: `True` if the check passed (not a duplicate), `False` otherwise
- [x] Append this check to the `checks` list
- [x] **Why:** This is the third rule. Using the pre-built set makes this check O(1). The "checked" field shows what was looked up.

### Step 8: Decide the outcome
- [x] Initialize `decision` and `decided_by` variables
- [x] Check the three rules in reverse order of priority (highest priority last):
  - If FIN-003 failed (deadline), set `decision = "refused"` and `decided_by = "FIN-003"`
  - If FIN-008 failed (duplicate), set `decision = "refused"` and `decided_by = "FIN-008"` (this overwrites FIN-003 if both failed, so duplicate wins)
  - Else if all three checks passed, set `decision = "approved"` and `decided_by = "AUTO-001"`
  - Else (FIN-001 failed or any unclear case), set `decision = "manager_review"` and `decided_by = ""`
- [x] **Why:** This logic implements FR5 from the requirements. Duplicate always wins if present. Only claims passing all three rules are approved. Everything else (over limit, no limit, unclear) goes to manager review.

### Step 9: Return the result
- [x] Return a dict with keys `"decision"`, `"decided_by"`, and `"checks"`
- [x] The `checks` value is the list of three check dicts built in steps 5-7
- [x] **Why:** This is the shape expected by `claim_decision.py` and asserted by the tests.

### Step 10: Remove the NotImplementedError
- [x] Delete the line `raise NotImplementedError("Module 4: fill in decide_claim()")`
- [x] **Why:** The function is now fully implemented.

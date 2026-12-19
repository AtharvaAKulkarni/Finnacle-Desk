"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

import re
from datetime import date


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: lowercase, trim, collapse internal spaces to one."""
    return re.sub(r"\s+", " ", vendor.strip()).lower()


def _rupees(amount: float) -> str:
    """Format amount as rupees with comma separators."""
    if float(amount).is_integer():
        return f"₹{amount:,.0f}"
    return f"₹{amount:,.2f}"


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Step 3: Build duplicate detection set
    earlier_vendor_dates = {
        (_normalize_vendor(c["vendor"]), c["expense_date"])
        for c in earlier_claims
    }
    
    # Step 4: Parse expense_date to date object
    expense_date_obj = date.fromisoformat(claim["expense_date"])
    
    # Step 5: Check FIN-001 meal limit by grade
    grade = claim["grade"]
    amount = float(claim["amount"])
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        fin001_checked = f"{_rupees(amount)} against limit {_rupees(limit)} for grade {grade}"
    else:
        fin001_passed = False
        fin001_checked = f"no limit found for grade '{grade}'"
    
    checks = [{
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": fin001_checked,
        "passed": fin001_passed
    }]
    
    # Step 6: Check FIN-003 deadline (30 days)
    age_days = (today - expense_date_obj).days
    max_age = rules["max_age_days"]
    fin003_passed = age_days <= max_age
    fin003_checked = f"expense date {claim['expense_date']} is {age_days} days old (today {today.isoformat()})"
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Deadline (30 days)",
        "checked": fin003_checked,
        "passed": fin003_passed
    })
    
    # Step 7: Check FIN-008 duplicate
    normalized_vendor = _normalize_vendor(claim["vendor"])
    claim_key = (normalized_vendor, claim["expense_date"])
    is_duplicate = claim_key in earlier_vendor_dates
    fin008_passed = not is_duplicate
    
    if is_duplicate:
        fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}: duplicate found"
    else:
        fin008_checked = f"vendor '{claim['vendor']}' on {claim['expense_date']}: no duplicate"
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Duplicate check",
        "checked": fin008_checked,
        "passed": fin008_passed
    })
    
    # Step 8: Decide the outcome
    # Check in order: FIN-008 (duplicate) has highest priority for refusal
    if not fin008_passed:
        decision = "refused"
        decided_by = "FIN-008"
    elif not fin003_passed:
        decision = "refused"
        decided_by = "FIN-003"
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three rules pass
        decision = "approved"
        decided_by = "AUTO-001"
    else:
        # FIN-001 failed or any unclear case
        decision = "manager_review"
        decided_by = ""
    
    # Step 9: Return the result
    return {
        "decision": decision,
        "decided_by": decided_by,
        "checks": checks
    }

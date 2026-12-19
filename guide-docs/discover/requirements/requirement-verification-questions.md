# Requirements Verification Questions: Module 3a

These questions will help clarify the requirements before writing the requirements document.

---

## Question 1: Status field handling
When returning expense claims, should the tool return claims with any status (pending, approved, rejected), or only specific statuses?

**Options:**
- A. Return all claims regardless of status
- B. Return only pending claims
- C. Return only approved claims
- D. Other (please describe)

**Recommended:** A. Return all claims regardless of status

**Reason:** An employee needs to see the full history of their expense claims to track what's pending, what was approved, and what might have been rejected.

**[Answer]:** A

---

## Question 2: Error message specificity
When the tool is called with no asker_id in the metadata, what level of detail should the error message contain?

**Options:**
- A. Generic "Missing required information"
- B. Specific "No asker_id in request metadata"
- C. Descriptive "Cannot retrieve claims: the asker's identity is missing"
- D. Other (please describe)

**Recommended:** C. Descriptive "Cannot retrieve claims: the asker's identity is missing"

**Reason:** The error message should be clear for debugging but not expose internal implementation details like "asker_id" or "metadata" which are system concepts.

**[Answer]:** C

---

## Question 3: Date field formats in CSV
The CSV has expense_date and submitted_on fields. Should both be returned in the same format (YYYY-MM-DD), or should submitted_on include time?

**Options:**
- A. Both as YYYY-MM-DD (date only)
- B. expense_date as YYYY-MM-DD, submitted_on as YYYY-MM-DDTHH:MM:SS
- C. Both as YYYY-MM-DDTHH:MM:SS
- D. Other (please describe)

**Recommended:** A. Both as YYYY-MM-DD (date only)

**Reason:** The CSV data only contains dates without times, and the requirements specify "dates as YYYY-MM-DD", which suggests date-only format for all date fields.

**[Answer]:** B

---

## Question 4: Empty result for unknown employee
When an employee ID doesn't exist in the system (like E999 in the tests), should the tool return an empty list or an error?

**Options:**
- A. Return an empty list []
- B. Raise an error "Unknown employee ID"
- C. Return an error message in the result
- D. Other (please describe)

**Recommended:** A. Return an empty list []

**Reason:** The test `test_an_unknown_employee_gets_no_claims` expects an empty list. This is also more practical: a new employee with no claims yet is not an error condition.

**[Answer]:** A

---

## Question 5: Field inclusion from employees.csv
Should the tool include any employee information (name, department, grade) in the response, or only the fields from expense_claims.csv?

**Options:**
- A. Only fields from expense_claims.csv
- B. Add employee name from employees.csv
- C. Add employee name and department
- D. Other (please describe)

**Recommended:** A. Only fields from expense_claims.csv

**Reason:** The requirements state "each field and its format" for the claims. The test validates specific fields from the CSV. Adding employee data would be scope creep for this module.

**[Answer]:** A

---

## Assumptions

Based on the given files and tests, I am making these assumptions:

1. **CSV reading:** The tool will read `data/expense_claims.csv` directly from the filesystem, following the same pattern that `handbook_search.py` likely uses for reading data files.

2. **Sorting logic:** "Newest first" means sorting by `submitted_on` in descending order, as this is when the claim entered the system.

3. **Field mapping:** All eight fields from the CSV (claim_id, employee_id, expense_date, vendor, category, amount, status, decided_by, submitted_on) will be included in the JSON output.

4. **Amount format:** The amount field will be returned as a number (integer or float) in rupees, not as a string with currency symbol.

5. **Empty decided_by field:** When a claim is pending and has no decided_by value (empty in CSV), it will be returned as an empty string or null in the JSON.

6. **Logging standard:** The tool will log at INFO level (like search_handbook does) to stderr, logging who called it and basic execution information.


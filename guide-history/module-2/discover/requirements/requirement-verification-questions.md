# Requirements questions — Module 2

These are the questions I need answered before writing the requirements.
Mark your answer on the `[Answer]:` line under each question.

---

**Q1 — When splitting the handbook, should the heading line itself be included in the rule's text, or only the content after it?**

Looking at the handbook, each rule starts with `### **FIN-001 Meals**`. The docstring says the text runs "from the end of its heading", but I want to confirm whether that includes the heading or not.

- A. The heading line is NOT included in `text` — text starts right after the heading (recommended — matches "from the end of its heading")
- B. The heading IS included in `text`
- C. The heading goes in `full_content` but not in `text`
- D. Other (please describe)

[Answer]: C

---

**Q2 — Should `split_into_rules()` validate that exactly 12 rules are found, or just return whatever it finds?**

The test expects 12 rules from the saved handbook. If the handbook is malformed or missing rules, should the function raise an error or just return what it parsed?

- A. Return whatever rules are found — let the caller decide if the count is right (recommended — simpler, matches the docstring's job)
- B. Raise an error if the count is not 12
- C. Log a warning if the count is not 12, but return the results
- D. Other (please describe)

[Answer]: C

---

**Q3 — When extracting rule IDs from the reply, should we match case-insensitively (fin-001) or only exact uppercase matches (FIN-001)?**

The handbook uses uppercase (FIN-001), and the prompt says Gemini should "cite its rule ID (e.g., FIN-001)". But Gemini might lowercase it.

- A. Only exact uppercase matches like FIN-001 (recommended — matches the handbook format and the RULE_ID pattern)
- B. Case-insensitive matching (fin-001 would match FIN-001)
- C. Normalize the reply to uppercase before matching
- D. Other (please describe)

[Answer]: B

---

**Q4 — Should `found_rule_ids()` preserve duplicate IDs if the reply mentions the same rule multiple times?**

For example, if the reply says "FIN-001 covers meals (FIN-001 again)", should the returned list be `["FIN-001"]` or `["FIN-001", "FIN-001"]`?

- A. Return each ID only once, in the order first mentioned (recommended — matches "the order the reply first names them")
- B. Return every occurrence, including duplicates
- C. Other (please describe)

[Answer]: A

---

**Q5 — What should `search()` return when the collection is empty or the question cannot be embedded?**

The function's job is to return passages, but errors can happen (empty index, embedding failure).

- A. Return an empty list — let the caller handle the "no results" case (recommended — consistent with "no matches found")
- B. Raise an exception
- C. Other (please describe)

[Answer]: A 

---

## My assumptions

These are things the prompt makes clear enough that I do not need to ask about them.
I will build on them unless you tell me otherwise.

1. **Only the three named functions change.** The given helpers, download, embedding, and handler logic stay as they are.
2. **`RULE_ID_PATTERN` is already defined** in `build_index.py` as `re.compile(r'### \*\*([A-Z]+-\d{3}) (.+?)\*\*', re.MULTILINE)`, which captures the rule ID and title from headings.
3. **The handbook format is fixed:** Each rule is a level-3 heading (`###`) with the pattern `### **FIN-001 Title**`, followed by the rule's content, until the next heading.
4. **`full_content` format is `f"{rule_id} {title}\n\n{text}"`** as stated in the docstring, which is what gets embedded.
5. **Chroma's `query()` returns distances in the `distances` field**, which are cosine distances in [0, 2] for the cosine metric. Score = 1 - distance, clamped to [0, 1].
6. **The `TOP_K` constant (5) is already defined** in `handbook_search.py` and should be used as the limit for search results.
7. **The `RULE_ID` regex in `handbook_search.py`** (`r"\b[A-Z]+-\d{3}\b"`) is already defined for extracting rule IDs from text.
8. **`found_rule_ids()` uses the `RULE_ID` regex** to find all rule IDs in the reply, then filters them against the passages list.

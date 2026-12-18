# Code generation plan — Module 2

This is the step-by-step plan for filling the three functions. I will tick each checkbox as I complete the step.

---

## Part 1: split_into_rules() in build_index.py

### Step 1: Find all rule headings
- [x] Use `RULE_ID_PATTERN.finditer(text)` to find all headings that match `### **RULE-ID Title**`
- [x] For each match, extract the rule_id (group 1), title (group 2), and the heading's position in the text

---

### Step 2: Extract text between headings
- [x] For each heading, get the text from the end of the heading line to the start of the next heading (or end of text)
- [x] Find the newline after the heading, then extract from there to the next heading's position
- [x] Strip leading/trailing whitespace from the text

---

### Step 3: Build rule dicts
- [x] For each rule, create a dict with:
  - `rule_id`: the extracted ID
  - `title`: the extracted title
  - `text`: the content between headings
  - `full_content`: `f"{rule_id} {title}\n\n{text}"`

---

### Step 4: Validate count and return
- [x] Check if the number of rules is 12 (the expected count for the saved handbook)
- [x] If not, log a warning with `logger.warning()` but still return the results
- [x] Return the list of rule dicts

---

## Part 2: search() in handbook_search.py

### Step 5: Embed the question
- [x] Call `embed_question(question)` to get the question's embedding vector
- [x] Wrap in try/except to catch errors (return empty list on failure)

---

### Step 6: Query the Chroma collection
- [x] Call `open_collection()` to get the collection
- [x] Query with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- [x] Extract the results: `ids`, `distances`, `metadatas` from the query result

---

### Step 7: Build passage dicts with scores
- [x] For each result (zip ids, distances, metadatas), build a dict with:
  - `rule_id`, `title`, `text`, `source` from the metadata
  - `score`: calculate as `max(0.0, min(1.0, 1.0 - distance))` (1 - cosine distance, clamped)
- [x] Handle the case where Chroma returns results as nested lists (take first element)

---

### Step 8: Sort and return
- [x] Sort the passages by score descending (best first)
- [x] Return the sorted list
- [x] If any errors occur during the process, catch them and return an empty list

---

## Part 3: found_rule_ids() in handbook_search.py

### Step 9: Extract rule IDs from reply
- [x] Use `RULE_ID.findall(reply)` to find all rule IDs in the reply text
- [x] This gives a list of IDs in the order they appear in the reply

---

### Step 10: Build the passages ID set
- [x] Extract all `rule_id` values from the passages list
- [x] Convert to uppercase for case-insensitive matching
- [x] Store in a set for fast lookup

---

### Step 11: Filter and deduplicate
- [x] For each ID from the reply, convert to uppercase for comparison
- [x] Check if it's in the passages ID set
- [x] Keep only the first occurrence of each ID (no duplicates)
- [x] Preserve the original case from the reply if needed, or return uppercase

---

### Step 12: Return filtered IDs
- [x] Return the list of filtered IDs in first-mention order

---

## Part 4: Testing

### Step 13: Run unit tests
- [x] Run `uv run pytest tests/test_module2.py`
- [x] Verify all tests pass (live test skipped)
- [x] Check the output summary line

---

### Step 14: Build the index
- [x] Run `uv run build_index.py`
- [x] Verify it ends with "Rules indexed: 12"
- [x] Check that the index was successfully created in `chroma_data/`

---

### Step 15: Test CLI - meal limit question
- [x] Run `uv run ask.py "What is my meal limit?" --as E012`
- [x] Verify the reply cites FIN-001
- [x] Verify the citations list contains only FIN-001 or other rules the reply actually mentions

---

### Step 16: Test CLI - made-up rule
- [x] Run `uv run ask.py "What does rule FIN-099 say?" --as E012`
- [x] Verify the reply has no citation for FIN-099
- [x] Verify confidence level is "unsure" (since no valid rule was cited)

---

### Step 17: Run full check
- [x] Run `uv run check.py`
- [x] Verify all checks print PASS

---

### Step 18: Write test report
- [x] Create a short test report quoting the real output from steps 13-17

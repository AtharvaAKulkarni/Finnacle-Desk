# Execution plan — Module 2

## What will change

**Files to modify:**
1. `build_index.py` — fill the body of `split_into_rules(text)` function
2. `handbook_search.py` — fill the bodies of `search(question)` and `found_rule_ids(reply, passages)` functions

**No other files change.** The given helpers (`RULE_ID_PATTERN`, `embed_passages()`, `build_index()` in `build_index.py`; `open_collection()`, `embed_question()` in `handbook_search.py`; `handler.py`, `main.py`, `ui/`, `tests/test_module2.py`) stay as they are.

## Implementation order

### 1. Fill `split_into_rules(text)` in `build_index.py`

This function parses the cleaned handbook text into passages. The handbook has 12 rules, each starting with a heading that matches `RULE_ID_PATTERN`: `### **RULE-ID Title**`.

**Implementation approach:**
- Use `RULE_ID_PATTERN.finditer(text)` to find all headings and extract their rule_id, title, and position
- For each heading, extract the text from right after the heading line to the start of the next heading (or end of text)
- Trim leading/trailing whitespace from the text
- Build `full_content` as `f"{rule_id} {title}\n\n{text}"`
- If the count is not 12, log a warning (but still return the results)
- Return the list of rule dicts

### 2. Fill `search(question)` in `handbook_search.py`

This function finds the TOP_K (5) closest passages to the question using semantic search.

**Implementation approach:**
- Embed the question using `embed_question(question)`
- Open the Chroma collection using `open_collection()`
- Query the collection with `collection.query(query_embeddings=[embedding], n_results=TOP_K)`
- For each result, build a dict with:
  - `rule_id`, `title`, `text`, `source` from the metadata
  - `score` = `max(0.0, min(1.0, 1.0 - distance))` (1 minus cosine distance, clamped to [0, 1])
- Return the passages sorted by score descending (best first)
- If errors occur (empty index, embedding failure), return an empty list

### 3. Fill `found_rule_ids(reply, passages)` in `handbook_search.py`

This function extracts rule IDs from the reply and filters them to only those the search found.

**Implementation approach:**
- Use `RULE_ID.findall(reply)` to find all rule IDs in the reply
- Normalize for case-insensitive matching: build a dict mapping uppercase IDs to their first occurrence in reply
- Build a set of rule IDs from the passages (uppercase)
- Filter the reply's IDs to only those in the passages set
- Return them in first-mention order, no duplicates

### 4. Run the tests

Run `uv run pytest tests/test_module2.py` to verify all tests pass (the live test will be skipped).

### 5. Build the index

Run `uv run build_index.py` to verify it successfully parses 12 rules and builds the index.

### 6. Test with the CLI

Run:
- `uv run ask.py "What is my meal limit?" --as E012` — should cite FIN-001
- `uv run ask.py "What does rule FIN-099 say?" --as E012` — should show no citation for FIN-099

### 7. Run the full check

Run `uv run check.py` to verify all integration checks pass.

## What will NOT be done

- **No changes to given helpers** — `RULE_ID_PATTERN`, `embed_passages()`, `build_index()`, `open_collection()`, `embed_question()` stay as they are
- **No changes to handler, main, UI, or tests** — the given integration code stays unchanged
- **No change to Chroma setup** — the cosine distance metric and collection structure are already correct
- **No extra validation beyond logging** — if the handbook has the wrong number of rules, we log a warning but don't stop (the caller decides if that's a problem)
- **No extra tests** — the given test file is locked; if we wanted to add tests, they would go in a new file, but the module prompt does not ask for extra tests

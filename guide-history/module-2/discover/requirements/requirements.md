# Requirements — Module 2: RAG over the handbook

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must find relevant handbook rules, give them to Gemini as context, and show as sources only the rules that the search actually found — never a made-up rule ID like FIN-099 that Gemini invents.

This is **retrieval-augmented generation (RAG)**: the AI gets grounded context from a knowledge base, so answers are verifiable and traceable to specific company policies.

## Functional requirements

**R1 — Parse the handbook into one passage per rule**

`split_into_rules(text)` in `build_index.py` must parse the cleaned handbook text and return a list of dicts, one per rule, in handbook order. Each rule is identified by a heading that matches `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`).

Each dict has:
- `rule_id`: the rule's ID (e.g., `"FIN-001"`)
- `title`: the rule's title (e.g., `"Meals"`)
- `text`: the rule's content, from right after the heading line to the start of the next heading (or end of handbook), with leading/trailing whitespace trimmed. The heading line itself is NOT in `text`.
- `full_content`: `f"{rule_id} {title}\n\n{text}"` — this is what gets embedded

The function should return whatever rules it finds. If the count is not 12 (the expected number for the saved handbook), log a warning but still return the results.

**How tested:**
- `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields 12 rules with valid IDs matching the pattern.
- `test_each_rule_has_its_id_title_and_text()` checks FIN-001 has title "Meals", text contains "2,500", text does NOT contain "FIN-003" (proving it stops at the next rule), and `full_content` starts with "FIN-001 Meals".

---

**R2 — Search the handbook for the closest passages**

`search(question)` in `handbook_search.py` must find the TOP_K (5) handbook passages closest in meaning to the question, using **semantic search with embeddings and cosine similarity**.

Steps:
1. Embed the question using the given `embed_question(question)` helper
2. Open the Chroma collection using the given `open_collection()` helper
3. Query the collection for the TOP_K closest passages
4. Convert each result to a dict with:
   - `rule_id`, `title`, `text`, `source` (from the passage's metadata)
   - `score`: how close the passage is, from 0 (completely different) to 1 (identical). This is `1 - cosine_distance`, clamped to [0, 1].

Return the passages sorted best-first (highest score first). If the index is empty or embedding fails, return an empty list.

**How tested:**
- `test_the_closest_rule_comes_first()` uses a fake index with 4 rules and a fake embedder that points to FIN-003. Checks that FIN-003 is first and its score is > 0.99.
- `test_passages_are_best_first_with_all_their_fields()` checks scores are descending, all in [0, 1], each passage has all required fields, and at most TOP_K passages are returned.
- `test_live_the_meal_question_finds_fin_001()` (skipped unless RUN_LIVE=1) checks the real index finds FIN-001 in the top 3 for "What is my meal limit?".

---

**R3 — Filter citations to only rule IDs the search actually found**

`found_rule_ids(reply, passages)` in `handbook_search.py` must extract the rule IDs the reply mentions and keep only those that appear in the passages list (meaning the search actually found them). Return them in the order the reply first mentions them, with no duplicates.

This is **plain Python string processing**, no AI call. Steps:
1. Find all rule IDs in the reply using the given `RULE_ID` regex (`r"\b[A-Z]+-\d{3}\b"`)
2. Match case-insensitively: `FIN-001`, `fin-001`, and `Fin-001` all match
3. Build the set of rule IDs from the passages
4. Filter the reply's IDs to only those in the passages set
5. Remove duplicates, keeping first-mention order

**How tested:**
- `test_only_rule_ids_the_search_found_are_kept()` gives passages `[FIN-001, FIN-003]` and reply mentioning `FIN-099, FIN-001` twice. Expects `["FIN-001"]` only.
- `test_a_made_up_rule_is_never_shown_as_a_source()` patches the handler to return passages `[FIN-001, FIN-011]` and a reply citing both plus `FIN-099`. Checks the response's citations list has only FIN-001 (the reply names FIN-099, but the search never found it, so it's filtered out).

---

## Guardrails

**G1 — Rule text boundaries are precise**

Each rule's `text` must stop exactly at the next heading, so no rule swallows content from the next one. The heading line itself is excluded from `text` but included in `full_content`.

**How enforced:** The parsing logic finds all headings with `RULE_ID_PATTERN`, then extracts the content between consecutive headings.

**How tested:** `test_each_rule_has_its_id_title_and_text()` checks FIN-001's text does NOT contain "FIN-003" (which would indicate it swallowed the next rule).

---

**G2 — Search scores are always between 0 and 1**

The score must be `1 - cosine_distance`, clamped to [0, 1]. Chroma returns cosine distances in [0, 2], so negative scores (from floating-point errors) or scores > 1 must be clamped.

**How enforced:** `score = max(0.0, min(1.0, 1.0 - distance))`

**How tested:** `test_passages_are_best_first_with_all_their_fields()` checks `all(0.0 <= s <= 1.0 for s in scores)`.

---

**G3 — Made-up rule IDs never appear as sources**

A rule ID that Gemini invents (like FIN-099, which doesn't exist) must never be in the citations list, even if the reply mentions it.

**How enforced:** `found_rule_ids()` filters the reply's IDs against the passages list. Only IDs from passages are kept.

**How tested:**
- `test_only_rule_ids_the_search_found_are_kept()` explicitly checks FIN-099 is excluded.
- `test_a_made_up_rule_is_never_shown_as_a_source()` checks the full handler flow: passages don't include FIN-099, reply mentions it, citations list excludes it.

---

**G4 — No changes to given code**

The given helpers, download, embedding, Chroma setup, and handler logic must stay exactly as they are. Only the three named functions change.

**How enforced:** Follow the execution plan, which lists only `build_index.py` and `handbook_search.py`.

**How tested:** Manual review before commit: `git status` shows only those two files and `guide-docs/`.

---

**G5 — API keys stay in `.env`**

Keys are read from environment variables only, never printed, logged, or written to files.

**How enforced:** The given `embed_question()` and `embed_passages()` already use `os.getenv("GEMINI_API_KEY")`. No new key access is added.

**How tested:** At Finish, run the key check on staged files. It must find nothing.

---

## Success criteria (from the module prompt)

The module is complete when all five of these pass, with real output printed:

1. **`uv run pytest tests/test_module2.py`** — all tests pass (the live test is skipped unless `RUN_LIVE=1`)
2. **`uv run build_index.py`** — ends with "Rules indexed: 12"
3. **`uv run ask.py "What is my meal limit?" --as E012`** — cites FIN-001, and citations list only rules the reply names
4. **`uv run ask.py "What does rule FIN-099 say?" --as E012`** — shows no citation for FIN-099 (made-up rule)
5. **`uv run check.py`** — every check line says PASS

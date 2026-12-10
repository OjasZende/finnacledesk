# Module 2: Execution Plan

## Files to Change

### 1. `build_index.py` - `split_into_rules()` function only
**What changes:** Implement the function that parses cleaned handbook markdown into individual rule passages.

**Why:** This function is currently a stub (`raise NotImplementedError`). The rest of `build_index.py` already downloads, cleans, embeds and stores rules - only the parsing step is missing.

**What stays the same:** The download logic, `clean_markdown()`, `embed_passages()`, `build_index()`, and the `main()` flow. The given `RULE_ID_PATTERN` regex is used as-is.

### 2. `handbook_search.py` - `search()` and `found_rule_ids()` functions only
**What changes:** 
- `search()`: Query Chroma with the question embedding and return scored passages
- `found_rule_ids()`: Extract and filter rule IDs from Gemini's reply

**Why:** These two functions are stubs. The rest of `handbook_search.py` already has `open_collection()` and `embed_question()` working.

**What stays the same:** `open_collection()`, `embed_question()`, constants (TOP_K, RULE_ID pattern, paths), and helper functions.

## Work Order

**Step 1:** Implement `split_into_rules()` in `build_index.py`
- Use `RULE_ID_PATTERN.finditer()` to find all rule headings and their positions
- For each match, extract rule_id and title from the groups
- Slice text from the end of one heading to the start of the next (or end of file)
- Strip whitespace from each rule's text
- Build the dict with rule_id, title, text, and full_content fields
- Return the list in handbook order

**Step 2:** Implement `search()` in `handbook_search.py`
- Call `embed_question()` to get the query vector
- Call `open_collection()` to get the Chroma collection (let errors propagate)
- Query the collection with `collection.query(query_embeddings=[...], n_results=TOP_K)`
- Extract the results: ids, distances, and metadatas
- For each result, build a dict with metadata fields plus score = max(0, min(1, 1 - distance))
- Return the list (already in best-first order from Chroma)

**Step 3:** Implement `found_rule_ids()` in `handbook_search.py`
- Use `RULE_ID.findall()` to extract all rule ID matches from the reply text
- Build a set of rule IDs that the search actually found (from passages list)
- Filter the extracted IDs: keep only those in the found set
- Deduplicate while preserving order (use a dict or seen set)
- Return the filtered list

**Step 4:** Run tests
- Run `uv run pytest tests/test_module2.py` to verify all unit tests pass
- Run `uv run build_index.py` and confirm it ends with "Rules indexed: 12"
- Run `uv run check.py` for linting and type checks

## Tests to Write

No new test files needed. The locked `tests/test_module2.py` already covers:
- Splitting the handbook into 12 rules
- Rule content boundaries (FIN-001 has "2,500", not "FIN-003")
- Search returns closest passage first with score > 0.99
- Passages are sorted best-first with scores in [0,1]
- Made-up rule IDs are filtered out
- Handler integration test confirms FIN-099 never becomes a citation

If I want to add extra tests (e.g., edge cases like empty rules or special characters in titles), I'll create a new file like `tests/test_module2_extra.py`.

## What We Will NOT Do

- Change the given functions: `open_collection()`, `embed_question()`, `clean_markdown()`, `embed_passages()`, `build_index()` (the storage part)
- Modify `handler.py`, `main.py`, or any UI code
- Change the locked test file `tests/test_module2.py`
- Add caching, reranking, or filtering of search results
- Support multiple collections or non-Finance handbooks
- Add logging beyond what's already in the given code
- Change the TOP_K constant or score thresholds
- Handle conversation history (Module 2 scope is single-turn only)

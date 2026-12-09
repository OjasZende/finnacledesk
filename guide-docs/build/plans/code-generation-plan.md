# Module 2: Code Generation Plan

## Function 1: split_into_rules() in build_index.py

- [x] **Step 1.1:** Find all rule headings using `RULE_ID_PATTERN.finditer(text)`
  - Each match has groups: (1) rule_id like "FIN-001", (2) title like "Meals"
  - Store match objects in a list to access their positions

- [x] **Step 1.2:** For each match, extract the rule components
  - Get `rule_id` from match.group(1)
  - Get `title` from match.group(2)
  - Calculate text start: `match.end()` (right after the heading line)
  - Calculate text end: start of next heading, or `len(text)` for the last rule
  - Slice the text: `text[start:end]`
  - Strip leading and trailing whitespace: `rule_text = text[start:end].strip()`

- [x] **Step 1.3:** Build the full_content field
  - Format as: `f"{rule_id} {title}\n\n{rule_text}"`
  - This is what gets embedded, so it includes the heading for context

- [x] **Step 1.4:** Append the dict to results list
  - Dict structure: `{"rule_id": rule_id, "title": title, "text": rule_text, "full_content": full_content}`
  - Maintain handbook order (matches are already in document order)

- [x] **Step 1.5:** Return the list of rule dicts
  - Should contain 12 rules for the saved handbook
  - Each rule has all four required fields

## Function 2: search() in handbook_search.py

- [x] **Step 2.1:** Embed the question
  - Call `embed_question(question)` to get the query vector
  - This returns a list of floats

- [x] **Step 2.2:** Open the Chroma collection
  - Call `open_collection()` to get the collection object
  - Don't catch FileNotFoundError - let it propagate if index is missing

- [x] **Step 2.3:** Query Chroma for nearest neighbors
  - Call `collection.query(query_embeddings=[query_embedding], n_results=TOP_K)`
  - Returns a dict with keys: 'ids', 'distances', 'metadatas', 'documents'
  - Each value is a list of lists (batch results); we have one query so use index [0]

- [x] **Step 2.4:** Build the passages list
  - Iterate through results using `zip(ids[0], distances[0], metadatas[0])`
  - For each result, extract: id (unused), distance, metadata dict
  - Calculate score: `max(0.0, min(1.0, 1.0 - distance))`
  - Build passage dict: `{"rule_id": metadata["rule_id"], "title": metadata["title"], "text": metadata["text"], "source": metadata["source"], "score": score}`

- [x] **Step 2.5:** Return the passages list
  - Already in best-first order from Chroma
  - Length is at most TOP_K (5)

## Function 3: found_rule_ids() in handbook_search.py

- [x] **Step 3.1:** Extract all rule IDs mentioned in the reply
  - Use `RULE_ID.findall(reply)` to find all matches
  - This gives a list of strings like ["FIN-001", "FIN-003", "FIN-099", "FIN-001"]

- [x] **Step 3.2:** Build a set of IDs the search actually found
  - Extract rule_id from each passage: `{p["rule_id"] for p in passages}`
  - This is the allowed set - only these can be citations

- [x] **Step 3.3:** Filter and deduplicate the mentioned IDs
  - Iterate through the findall results (preserves order)
  - Keep only IDs that are in the found set
  - Use a seen set to skip duplicates: only include each ID on its first mention
  - Append to result list

- [x] **Step 3.4:** Return the filtered list
  - In first-mention order from the reply
  - Each ID appears at most once
  - Only IDs from the passages list

## Testing After Implementation

- [x] **Step 4.1:** Run unit tests
  - Command: `uv run pytest tests/test_module2.py`
  - Expected: All tests pass except the @pytest.mark.live test (skipped by default)
  - Quote the summary line from pytest output

- [x] **Step 4.2:** Build the index
  - Command: `uv run build_index.py`
  - Expected: Ends with "Rules indexed: 12"
  - Quote the final output lines

- [x] **Step 4.3:** Run linting and type checks
  - Command: `uv run check.py`
  - Expected: Every line shows PASS
  - Quote any failures if they occur

- [x] **Step 4.4:** Manual test - valid rule question
  - Command: `uv run ask.py "What is my meal limit?" --as E012`
  - Expected: Reply cites FIN-001, citations list shows only FIN-001 (or other rules Gemini mentions)
  - Verify the citations section

- [x] **Step 4.5:** Manual test - made-up rule question
  - Command: `uv run ask.py "What does rule FIN-099 say?" --as E012`
  - Expected: No citation for FIN-099 appears (it's not in the handbook)
  - Verify FIN-099 does not appear in citations, even if mentioned in reply text

# Module 2: Requirements

## Goal

Enable FinnacleDesk to answer Finance questions using the company handbook instead of Gemini's general knowledge. The desk must show only verified sources: rule IDs that the search actually found, never made-up IDs like FIN-099.

## Functional Requirements

### FR1: Parse the handbook into searchable rules
**What:** `split_into_rules(text)` in `build_index.py` splits the cleaned handbook markdown into individual rules.

**Details:** Each rule starts with a heading matching the given `RULE_ID_PATTERN` (e.g., `### **FIN-001 Meals**`). A rule's text runs from the end of its heading to the start of the next rule heading (or the end of the handbook), including blockquotes and bullet lists that are part of the rule content. Leading and trailing whitespace is trimmed.

**Returns:** A list of dicts, in handbook order, each with:
- `rule_id`: the rule identifier (e.g., "FIN-001")
- `title`: the rule title (e.g., "Meals")
- `text`: the rule's content
- `full_content`: formatted as `"{rule_id} {title}\n\n{text}"` for embedding

**Test:** `test_the_handbook_splits_into_its_12_rules()` checks that the saved handbook yields 12 rules with valid IDs. `test_each_rule_has_its_id_title_and_text()` verifies FIN-001 contains "2,500" and doesn't include FIN-003's content.

### FR2: Find the most relevant handbook passages
**What:** `search(question)` in `handbook_search.py` finds the TOP_K (5) handbook passages closest to the question by semantic similarity.

**Details:** Uses the given `embed_question()` to convert the question to a vector and `open_collection()` to access the Chroma index. Queries the collection and returns passages in best-match-first order. Each passage includes its metadata (rule_id, title, text, source) plus a score from 0 to 1, calculated as `max(0, min(1, 1 - cosine_distance))`, where higher scores mean closer matches.

If the index hasn't been built, the given `open_collection()` raises a clear FileNotFoundError asking to run `build_index.py`. `search()` doesn't catch this error, so the caller sees the helpful message.

**Returns:** A list of up to 5 dicts, best first, each with: `rule_id`, `title`, `text`, `source`, and `score`.

**Test:** `test_the_closest_rule_comes_first()` checks that a fake embedder pointing at FIN-003 returns FIN-003 first with score > 0.99. `test_passages_are_best_first_with_all_their_fields()` verifies descending scores, all fields present, and score range [0,1].

### FR3: Filter citations to verified sources only
**What:** `found_rule_ids(reply, passages)` in `handbook_search.py` extracts rule IDs that Gemini mentioned AND that the search actually found.

**Details:** Plain Python function (no AI call) that scans the reply text for rule IDs matching the pattern `[A-Z]+-\d{3}` (e.g., FIN-001, AUTO-001). Returns only IDs that appear in the passages list, deduplicated and in the order the reply first mentions them. A rule ID the search didn't find (like a hallucinated FIN-099) is never returned, so it can never become a citation.

**Returns:** A list of rule ID strings, in first-mention order, each appearing once.

**Test:** `test_only_rule_ids_the_search_found_are_kept()` checks that FIN-099 is filtered out even if Gemini mentions it. `test_a_made_up_rule_is_never_shown_as_a_source()` verifies the full handler flow rejects FIN-099 from citations.

## Guardrails

### G1: No hallucinated sources
**Risk:** Gemini might cite a rule ID that doesn't exist (like FIN-099) or that the search didn't find.

**Enforcement:** `found_rule_ids()` acts as a filter: it only returns IDs present in the `passages` list from the search. Even if Gemini's reply mentions FIN-099, if that ID isn't in the search results, it won't appear in the citations shown to the user.

**Verification:** Test `test_a_made_up_rule_is_never_shown_as_a_source()` confirms that when Gemini mentions FIN-099 but the search only found FIN-001 and FIN-011, the citations list contains only FIN-001.

### G2: Rule boundaries are precise
**Risk:** One rule's text could include the next rule's heading or content, making the embeddings and answers inaccurate.

**Enforcement:** `split_into_rules()` uses regex to find heading positions, then slices text from one heading to the next. Each rule's text stops exactly at the next heading's start position.

**Verification:** Test `test_each_rule_has_its_id_title_and_text()` checks that FIN-001's text contains "2,500" (its own limit) but not "FIN-003" (the next rule).

### G3: Score interpretation is consistent
**Risk:** Chroma returns cosine distance (lower = better), which is unintuitive. Without normalization, scores could be negative or > 1.

**Enforcement:** `search()` converts distance to similarity score as `1 - distance`, then clamps to [0, 1]. This ensures a higher score always means a better match, and all scores are on the same scale.

**Verification:** Test `test_passages_are_best_first_with_all_their_fields()` asserts `0.0 <= score <= 1.0` for every passage, and `test_the_closest_rule_comes_first()` checks that the best match has score > 0.99.

## Testing Strategy

**Unit tests (no API key needed):** 
- Tests use the saved handbook copy (`handbook/finance-policy.md`), a fake embedder that returns fixed vectors, and an ephemeral Chroma collection.
- The `fake_index` fixture creates a throwaway collection with 4 rules and known embeddings, so tests are fast and deterministic.
- Run with: `uv run pytest tests/test_module2.py`

**Integration tests (require API key):**
- One test marked `@pytest.mark.live` queries the real index and verifies FIN-001 appears in the top 3 results for "What is my meal limit?"
- Skipped by default; run with `RUN_LIVE=1` environment variable.

**Manual verification:**
- `uv run build_index.py` must end with "Rules indexed: 12"
- `uv run ask.py "What is my meal limit?" --as E012` must cite FIN-001 and show only rules Gemini actually mentioned
- `uv run ask.py "What does rule FIN-099 say?" --as E012` must show no citation for FIN-099
- `uv run check.py` must pass (linting and type checks)

## Out of Scope

- Multi-turn conversations with history (Module 1 already ignores history; Module 2 keeps that behavior)
- Reranking or filtering passages before sending to Gemini
- Customizable TOP_K or score thresholds
- Handling non-Finance handbooks or multiple collections
- Updating the index automatically when the handbook changes

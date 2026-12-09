# Module 2: Test Report

## Test Execution Summary

**Date:** 2026-12-09  
**All tests:** PASSED ✓

## 1. Unit Tests (pytest)

**Command:** `uv run pytest tests/test_module2.py`

**Result:**
```
======================== 6 passed, 1 skipped in 4.02s =========================
```

**Details:**
- ✓ `test_the_handbook_splits_into_its_12_rules`: Verified split_into_rules() returns 12 rules with valid IDs
- ✓ `test_each_rule_has_its_id_title_and_text`: Verified FIN-001 contains "2,500", excludes "FIN-003"
- ✓ `test_the_closest_rule_comes_first`: Verified search() returns best match first with score > 0.99
- ✓ `test_passages_are_best_first_with_all_their_fields`: Verified descending scores, all fields present
- ✓ `test_only_rule_ids_the_search_found_are_kept`: Verified found_rule_ids() filters out FIN-099
- ✓ `test_a_made_up_rule_is_never_shown_as_a_source`: Verified handler integration rejects FIN-099
- ⊘ `test_live_the_meal_question_finds_fin_001`: Skipped (requires RUN_LIVE=1)

## 2. Build Index

**Command:** `uv run build_index.py`

**Result:**
```
2026-12-09 16:55:54,301 - __main__ - INFO -   - Rules indexed: 12
```

**Details:**
- ✓ Downloaded handbook (3916 characters)
- ✓ Embedded 12 passages (5 at a time progress shown)
- ✓ Stored in ChromaDB collection 'finance_handbook'
- ✓ Index saved to: chroma_data/

## 3. System Checks

**Command:** `uv run check.py`

**Result:**
```
Results: 8/8 checks passed
```

**Details:**
- ✓ All .env settings have values
- ✓ GET / returns the chat page
- ✓ GET /api/employees returns staff list
- ✓ POST /api/chat returns reply, steps, usage
- ✓ Gemini answers test question
- ✓ LangSmith tracing is configured
- ✓ handle() returns a reply
- ✓ Handbook index exists

## 4. Manual Integration Tests

### Test 4.1: Valid Rule Question

**Input:** "What is my meal limit?" (employee E012)

**Result:**
```
Reply received: 185 characters
Citations: 1 found
Cited IDs: ['FIN-001']
PASS TEST 1: FIN-001 is cited
```

**Verification:** ✓ FIN-001 is correctly cited as the source

### Test 4.2: Made-up Rule Question

**Input:** "What does rule FIN-099 say?" (employee E012)

**Result:**
```
Reply received: 69 characters
Citations: 0 found
PASS TEST 2: No citations (FIN-099 doesn't exist in handbook)
```

**Verification:** ✓ FIN-099 is NOT cited (correctly rejected non-existent rule)

## Success Criteria Met

All five success criteria from the module prompt are verified:

1. ✓ `uv run pytest tests/test_module2.py` passes (6 passed, 1 skipped)
2. ✓ `uv run build_index.py` ends with "Rules indexed: 12"
3. ✓ `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001
4. ✓ `uv run ask.py "What does rule FIN-099 say?" --as E012` shows no citation for FIN-099
5. ✓ `uv run check.py` passes every line (8/8 checks)

## Notes

- Unicode encoding warnings in Windows console (₹ symbol, checkmarks) are display issues only and do not affect functionality
- The handbook search and citation filtering work as designed
- All three implemented functions (split_into_rules, search, found_rule_ids) are verified

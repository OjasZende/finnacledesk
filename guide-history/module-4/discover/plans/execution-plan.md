# Module 4 Execution Plan

## Files to Change

### 1. `claim_rules.py` (modify)
Fill in the `decide_claim()` function with the three-rule decision logic:
- Parse the expense date from string to `datetime.date`
- Build a set of (normalized_vendor, date) pairs from `earlier_claims` for O(1) duplicate lookup
- Check FIN-001: compare amount against the meal limit for the employee's grade
- Check FIN-003: calculate age in days using (today - expense_date).days, refuse if > 30
- Check FIN-008: check if (normalized_vendor, expense_date) is in the duplicate set
- Return the decision dict with `decision`, `decided_by`, and three checks

The function will:
- Normalize vendor names by converting to uppercase and collapsing whitespace to single spaces
- Handle edge cases: empty grade (no limit → manager review), unparseable dates (→ manager review)
- Apply precedence: duplicate beats deadline, both beat over-limit
- Build descriptive `checked` strings showing what was compared

This is the only file that changes. No other application code, test files, or given files will be modified.

## Tests to Write

No new test files. The locked tests in `tests/test_module4.py` are comprehensive:
- Test each rule individually (limit pass/fail, deadline pass/fail, duplicate detection)
- Test edge cases (exactly at limit, 30 vs 31 days, vendor normalization with extra spaces)
- Test precedence (duplicate wins over deadline)
- Test manager review cases (no known limit, over limit)
- Test the structure of returned checks (rule_id, name, checked, passed)

If I want to add extra tests for my own understanding (for example, testing date parsing edge cases or multiple duplicates), I'll create a new file like `tests/test_claim_rules_extra.py`, but the module's success criteria only require passing the locked tests.

## Tests to Run

1. **`uv run pytest tests/test_module4.py`** - the 11 locked tests for this module
2. **`uv run pytest`** - all tests including earlier modules (regression check)
3. **`uv run check.py`** - code quality checks (linting, formatting)
4. **Integration test via ask.py** - file receipt RC-14 as E012, confirm it, verify AUTO-001 approval

## What I Will Not Do

- **Not changing** `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, or `handler.py` - these are given and work
- **Not changing** `tests/test_module4.py` - locked test file
- **Not adding** AI calls, file I/O, database queries, or system clock calls inside `decide_claim()` - it must stay pure
- **Not building** extra features like claim amount validation, vendor name cleaning beyond what's needed for duplicates, or date format suggestions - the module scope is the three-rule decision only
- **Not creating** new data files or changing `data/rule_card.csv` or `data/employees.csv`

## Order of Work

1. Write the helper function to normalize vendor names (uppercase + collapse whitespace)
2. Write the duplicate-set builder that processes `earlier_claims`
3. Write the date parsing with error handling (unparseable → manager review)
4. Implement the three rule checks in order, each building its check dict
5. Implement the decision logic with correct precedence
6. Build and return the result dict
7. Run the tests and iterate until all pass

---

**Estimated scope:** One function in one file, approximately 60-80 lines of Python including comments and error handling. This is a focused, single-unit deliverable.

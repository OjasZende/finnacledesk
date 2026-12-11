# Module 4: Code Generation Plan

## File: `claim_rules.py`

### Step 1: Add import for datetime.date parsing
- [x] Import `datetime` module at the top (already imported for type hint, verify it's available)

### Step 2: Write helper function to normalize vendor names
- [x] Create `_normalize_vendor(vendor: str) -> str` function
- [x] Convert to uppercase with `.upper()`
- [x] Collapse all whitespace to single spaces with `" ".join(vendor.split())`
- [x] Return the normalized string

### Step 3: Write helper function to build duplicate detection set
- [x] Create `_build_duplicate_set(earlier_claims: list[dict]) -> set` function
- [x] Iterate through each claim in `earlier_claims`
- [x] For each claim, normalize the vendor and pair it with the expense_date string
- [x] Return a set of (normalized_vendor, date_string) tuples
- [x] Handle empty list case (returns empty set)

### Step 4: Parse and validate the claim's expense date
- [x] Inside `decide_claim()`, parse `claim["expense_date"]` to a `datetime.date` object
- [x] Use `datetime.datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()`
- [x] Wrap in try/except to catch parsing errors
- [x] If parsing fails, return immediate manager_review with empty checks (conservative: can't verify → escalate)

### Step 5: Build the duplicate detection set
- [x] Call `_build_duplicate_set(earlier_claims)` once at the start
- [x] Store the result for use in FIN-008 check

### Step 6: Implement FIN-001 meal limit check
- [x] Get the meal limit dict from `rules["meal_limit"]`
- [x] Look up the limit for `claim["grade"]` with `.get(claim["grade"])`
- [x] If no limit found (grade not in dict or empty string grade), mark as failed
- [x] If limit found, compare `claim["amount"] <= limit`
- [x] Build check dict with:
  - `rule_id`: "FIN-001"
  - `name`: "Meal limit for grade"
  - `checked`: formatted string like "₹2,501 against limit ₹2,500 for grade 3"
  - `passed`: True if amount <= limit and limit was found, False otherwise
- [x] Store the check and the passed/failed result

### Step 7: Implement FIN-003 deadline check
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Get max age from `rules["max_age_days"]`
- [x] Check if age <= max_age_days
- [x] Build check dict with:
  - `rule_id`: "FIN-003"
  - `name`: "Within 30-day deadline"
  - `checked`: formatted string like "expense date 2026-11-08 is 31 days old (limit: 30 days)"
  - `passed`: True if age <= max_age_days, False otherwise
- [x] Store the check and the passed/failed result

### Step 8: Implement FIN-008 duplicate check
- [x] Normalize the claim's vendor with `_normalize_vendor(claim["vendor"])`
- [x] Create the tuple `(normalized_vendor, claim["expense_date"])`
- [x] Check if this tuple is in the duplicate set
- [x] Build check dict with:
  - `rule_id`: "FIN-008"
  - `name`: "Not a duplicate"
  - `checked`: formatted string like "Cafe Aroma on 2026-12-07 against 15 earlier claims"
  - `passed`: True if NOT in duplicate set, False if it is a duplicate
- [x] Store the check and the passed/failed result

### Step 9: Apply decision logic with correct precedence
- [x] Check if FIN-008 failed (duplicate): return `{"decision": "refused", "decided_by": "FIN-008", "checks": [...]}`
- [x] Else check if FIN-003 failed (deadline): return `{"decision": "refused", "decided_by": "FIN-003", "checks": [...]}`
- [x] Else check if FIN-001 failed (over limit or no limit): return `{"decision": "manager_review", "decided_by": "", "checks": [...]}`
- [x] Else all passed: return `{"decision": "approved", "decided_by": "AUTO-001", "checks": [...]}`

### Step 10: Format currency amounts in check messages
- [x] Create helper function `_rupees(amount: float) -> str` to format like "₹2,500"
- [x] Use in FIN-001 check's `checked` string
- [x] Handle both integer and float amounts (use comma separator for thousands)

### Step 11: Remove the NotImplementedError
- [x] Delete the `raise NotImplementedError(...)` line from the function body

### Step 12: Verify the function signature and docstring
- [x] Confirm the signature matches the docstring: `decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict`
- [x] Don't change the docstring (it's the contract)

---

## Verification After Implementation

After completing all steps, I will:
1. Run `uv run pytest tests/test_module4.py` and verify all 11 tests pass
2. Run `uv run pytest` and verify all earlier tests still pass
3. Run `uv run check.py` and verify no linting errors
4. Run the integration test: `uv run ask.py --receipt receipts/RC-14.png --as E012` then `uv run ask.py "Yes, file it" --as E012`
5. Check the output shows "Approved automatically (AUTO-001)"

If any test fails, I'll debug by:
- Reading the test's assertion to understand what's expected
- Printing or logging the actual result from my function
- Comparing against the expected structure and values
- Fixing the logic and re-running tests

---

**Total steps:** 12 checkboxes to complete
**Expected lines of code:** ~60-80 lines including helper functions, error handling, and comments

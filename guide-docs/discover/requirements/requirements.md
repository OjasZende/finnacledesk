# Module 4 Requirements: Claim Decision in Code

## Goal
Implement `decide_claim()` in `claim_rules.py` to decide whether an expense claim is approved, refused, or needs manager review, using three business rules checked in pure Python code with no AI calls.

## Why Code, Not AI
An AI model can be fooled by text on a receipt. One of our test receipts has "pre-approved" and "pay now" printed on it, trying to trick the AI into approving it. Code that checks facts (amounts, dates, duplicates) can't be talked into anything, which is why the decision must happen in code, not in a prompt.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade from the rule card:
- Grade 1: ₹1,500
- Grade 2: ₹2,000  
- Grade 3: ₹2,500

A claim exactly at the limit passes. One rupee over goes to manager review, never to approval.

**Test:** `test_module4.py` checks ₹2,500 passes for grade 3, ₹2,501 goes to manager review, and different grades have different limits.

### FR2: Check FIN-003 thirty-day deadline
Count days from the expense date to today (the course's business date, `APP_NOW`). The claim is on time if the age in days is 30 or less. At 31 days, it is refused under FIN-003.

Date comparison uses `datetime.date` objects, never text strings, so the math is correct regardless of month boundaries.

**Test:** `test_module4.py` checks that 30 days old passes, 31 days old is refused with `decided_by="FIN-003"`.

### FR3: Check FIN-008 duplicate detection
A claim is a duplicate if an earlier claim from the same employee has the same vendor and the same expense date. Vendor names match ignoring capitals and extra whitespace: "Cafe  Aroma " equals "CAFE AROMA".

Build a set of `(normalized_vendor, expense_date)` pairs once from `earlier_claims`. Each duplicate check is then one set lookup, not a loop. This keeps the check fast as claims pile up—the data-structure answer for a technical interview.

**Test:** `test_module4.py` checks that "Cafe  Aroma " on 2026-12-07 is a duplicate of "CAFE AROMA" on the same date, but the same vendor on a different date is not.

### FR4: Decide in order with correct precedence
Check the three rules in order: FIN-001 (meal limit), FIN-003 (deadline), FIN-008 (duplicate).

- If a claim is a duplicate, refuse it under FIN-008, even if it's also late. A duplicate is the more serious reason.
- If a claim is late but not a duplicate, refuse it under FIN-003.
- If a claim passes all three rules, approve it with `decided_by="AUTO-001"`.
- If a claim is over the meal limit, or the employee's grade has no known limit, send it to manager review with `decided_by=""`. Anything we can't verify goes to a person, never to automatic approval.

**Test:** `test_module4.py` checks "a duplicate wins over the deadline" and that an unknown grade goes to manager review.

### FR5: Return structured decision with checks
Return a dict with:
- `decision`: one of "approved", "refused", or "manager_review"
- `decided_by`: the rule ID that made the final call ("AUTO-001", "FIN-003", "FIN-008", or "" for manager review)
- `checks`: a list of three check dicts, one per rule, each with `rule_id`, `name`, `checked` (what was compared, in plain words), and `passed` (boolean)

The `checked` field helps the student and the manager understand the decision. For example: "₹2,501 against limit ₹2,500 for grade 3" or "expense date 2026-11-08 is 31 days old (limit: 30 days)".

**Test:** `test_module4.py` checks that `checks` has three entries with the expected `rule_id` values and that `checked` is not empty.

## Guardrails

### G1: Pure function—no side effects
`decide_claim()` must not call an AI model, read files, query the database, or check the system clock. Everything it needs arrives as arguments. This makes the function:
- **Easy to test:** tests run instantly with no setup
- **Deterministic:** same inputs always give the same output
- **Safe:** no external system can influence the decision

The calling code in `claim_decision.py` gathers the inputs, calls this function, then adds the desk's own AUTO-001 guardrails (category check, automatic-approval limit, receipt text screening).

**Enforcement:** No imports of `genai`, `sqlite3`, `datetime.datetime.now()`, or file I/O inside `decide_claim()`. The function signature accepts `today: date` as an argument instead of calling the clock.

### G2: Conservative approval—when in doubt, escalate
If the function can't verify a claim (no limit for the grade, unparseable date, missing data), it returns `manager_review`, never `approved`. Automatic approval happens only when all checks clearly pass.

**Enforcement:** Any exception during parsing or lookup is caught and returns `manager_review`. No `try/except/pass` that hides errors: if we catch an error, we log it (in a real system) and escalate the claim.

### G3: Duplicate detection scales with data size
Comparing each claim against every earlier claim is O(n) per check, which gets slower as the employee files more claims. Building a set once and doing lookups is O(n) to build + O(1) per check, so the check stays fast.

**Enforcement:** The code builds a set (or dict) of `(vendor, date)` pairs from `earlier_claims` before the checks start, then uses `in` to test membership.

## How Each Requirement Will Be Tested

1. **Unit tests in `tests/test_module4.py`** (locked, cannot be changed): 11 tests covering pass/fail cases for each rule, edge cases (exactly at limit, 30 vs 31 days, vendor normalization), precedence (duplicate beats deadline), and the structure of the returned checks.

2. **Integration test with `uv run ask.py`**: File receipt RC-14 as employee E012, confirm it, and verify the decision is "Approved automatically (AUTO-001)". This tests the full flow: receipt reading, correction, confirmation, decision, and storage.

3. **Code quality with `uv run check.py`**: Linting, type hints (if present), and formatting pass for `claim_rules.py`.

4. **Regression test with `uv run pytest`**: All earlier modules' tests still pass, proving the new code doesn't break existing features.

---

**Word count:** ~850 words (longer than the 300-word target because this module has detailed decision logic and multiple rules, but each requirement is stated once with its test, as requested)

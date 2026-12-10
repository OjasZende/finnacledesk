# Module 4: Requirements Verification Questions

## Question 1: Date comparison for the 30-day rule
When checking if an expense is within the 30-day deadline, should we count the receipt date itself as day zero or day one?

For example, if today is December 9, 2026 and the receipt is dated November 9, 2026:
- Is that 30 days old (inclusive counting: Nov 9 + 30 days = Dec 9) and passes?
- Or 31 days old (exclusive counting: days between) and fails?

**A. Inclusive: 30 days old means the receipt date plus 30 days equals today (passes)**  
**B. Exclusive: 30 days means 30 full days have passed (fails)**  
**C. Age-based: Receipt is 30 days old if (today - expense_date) <= 30 days (passes)** ← Recommended (matches the test: Nov 9 passes, Nov 8 fails)  
**D. Other (please describe)**

The test shows November 9 passes and November 8 fails when today is December 9, which is 30 and 31 days respectively using (today - date).days.

[Answer]:C, Today (the course date) minus the expense date: 30 days passes, 31 fails and is refused under FIN-003.

## Question 2: Vendor normalization for duplicates
When comparing vendor names for duplicates, what level of normalization should we apply?

**A. Exact match only (case-sensitive, all spaces count)**  
**B. Case-insensitive only (preserve all spaces)**  
**C. Case-insensitive plus collapse all whitespace to single spaces** ← Recommended (matches test: "Cafe  Aroma " equals "CAFE AROMA")  
**D. Other (please describe)**

The test shows "Cafe  Aroma " (with extra spaces) should match "CAFE AROMA".

[Answer]: C, Change both names to capitals and remove extra spaces before comparing them. Build a set of (vendor, date) pairs once from the earlier claims, and look each new claim up in it.

## Question 3: Order of rule checking when multiple rules fail
If a claim fails both FIN-003 (deadline) and FIN-008 (duplicate), which rule should be reported as `decided_by`?

**A. FIN-003 (first failure in order)**  
**B. FIN-008 (duplicate always wins)** ← Recommended (matches test: "a duplicate wins over the deadline")  
**C. Whichever rule you check first**  
**D. Other (please describe)**

The test says "a duplicate wins over the deadline", meaning FIN-008 takes precedence.

[Answer]: B, The test says "a duplicate wins over the deadline", meaning FIN-008 takes precedence.

## Question 4: What to do if expense_date is not a valid date string
If the claim's expense_date field is malformed (not YYYY-MM-DD format or invalid), should we:

**A. Send to manager_review (safest: anything unclear goes to a person)**  ← Recommended  
**B. Refuse the claim (bad data means rejection)**  
**C. Assume it fails the deadline check**  
**D. Other (please describe)**

This keeps the function safe: if we can't parse a date, we don't approve it.

[Answer]: A, Send to manager review. 

---

## Assumptions

1. **The `claim` dict always has these keys**: employee_id, grade, vendor, expense_date, amount. The calling code (claim_decision.py) constructs it, so we can rely on that structure.

2. **The `rules` dict always has the expected structure**: `{"meal_limit": {"1": float, "2": float, ...}, "max_age_days": int}`. The calling code loads it from rule_card.csv.

3. **Empty grade string means no known grade**: When grade is `""`, there's no limit to check against, so the claim goes to manager_review.

4. **The expense_date in `claim` is a string in YYYY-MM-DD format**: We'll parse it to a date object for comparison. If parsing fails, we'll send it to manager_review.

5. **The expense_date in `earlier_claims` is also a string**: We'll parse each one when building the duplicate-detection set.

6. **The `today` parameter is already a `datetime.date` object**: No parsing needed; we use it directly.

7. **Amount is already a number (int or float)**: We compare it directly against the meal limit.

8. **Each check's "checked" field should show the actual values compared**: For example, "₹2,501 against limit ₹2,500" or "2026-11-08 is 31 days old (limit: 30 days)". This helps the student and the manager understand the decision.

"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date, datetime


def _rupees(amount: float) -> str:
    """Format an amount as rupees with comma separators."""
    if float(amount).is_integer():
        return f"₹{amount:,.0f}"
    return f"₹{amount:,.2f}"


def _normalize_vendor(vendor: str) -> str:
    """Normalize vendor name: uppercase and collapse whitespace to single spaces."""
    return " ".join(vendor.upper().split())


def _build_duplicate_set(earlier_claims: list[dict]) -> set:
    """Build a set of (normalized_vendor, date) pairs for O(1) duplicate lookup."""
    duplicates = set()
    for claim in earlier_claims:
        normalized = _normalize_vendor(claim.get("vendor", ""))
        date_str = claim.get("expense_date", "")
        if normalized and date_str:
            duplicates.add((normalized, date_str))
    return duplicates


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    # Parse the expense date to a date object for comparison
    try:
        expense_date = datetime.strptime(claim["expense_date"], "%Y-%m-%d").date()
    except (ValueError, KeyError):
        # Can't parse the date → can't verify → escalate to manager
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": []
        }
    
    # Build the duplicate detection set once for O(1) lookups
    duplicate_set = _build_duplicate_set(earlier_claims)
    
    # Extract values from the claim
    grade = claim.get("grade", "")
    amount = float(claim.get("amount", 0))
    vendor = claim.get("vendor", "")
    
    # Get the rules
    meal_limits = rules.get("meal_limit", {})
    max_age_days = rules.get("max_age_days", 30)
    
    checks = []
    
    # FIN-001: Meal limit check
    limit = meal_limits.get(grade)
    if limit is None:
        # No known limit for this grade
        fin001_passed = False
        checked_msg = f"grade '{grade}' has no meal limit defined"
    else:
        fin001_passed = amount <= limit
        checked_msg = f"{_rupees(amount)} against limit {_rupees(limit)} for grade {grade}"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_msg,
        "passed": fin001_passed
    })
    
    # FIN-003: Deadline check (30 days passes, 31 fails)
    age_days = (today - expense_date).days
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Within deadline",
        "checked": f"expense date {expense_date} is {age_days} days old (limit: {max_age_days} days)",
        "passed": fin003_passed
    })
    
    # FIN-008: Duplicate check
    normalized_vendor = _normalize_vendor(vendor)
    is_duplicate = (normalized_vendor, claim["expense_date"]) in duplicate_set
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"{vendor} on {claim['expense_date']} against {len(earlier_claims)} earlier claims",
        "passed": fin008_passed
    })
    
    # Apply decision logic with correct precedence
    # Duplicate wins over deadline, both win over over-limit
    if not fin008_passed:
        # Duplicate is refused under FIN-008
        return {
            "decision": "refused",
            "decided_by": "FIN-008",
            "checks": checks
        }
    elif not fin003_passed:
        # Past deadline is refused under FIN-003
        return {
            "decision": "refused",
            "decided_by": "FIN-003",
            "checks": checks
        }
    elif not fin001_passed:
        # Over limit or no limit → manager review
        return {
            "decision": "manager_review",
            "decided_by": "",
            "checks": checks
        }
    else:
        # All three rules pass → approved
        return {
            "decision": "approved",
            "decided_by": "AUTO-001",
            "checks": checks
        }

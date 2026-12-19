"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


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
    # Step 1: Parse the expense date from the claim
    expense_date = date.fromisoformat(claim["expense_date"])
    
    # Step 2: Build the duplicate-detection set
    seen = set()
    for earlier in earlier_claims:
        normalized_vendor = " ".join(earlier["vendor"].strip().lower().split())
        seen.add((normalized_vendor, earlier["expense_date"]))
    
    # Step 3: Normalize the current claim's vendor
    normalized_vendor = " ".join(claim["vendor"].strip().lower().split())
    
    # Initialize checks list
    checks = []
    
    # Step 4: Check FIN-001 meal limit
    grade = claim["grade"]
    amount = float(claim["amount"])
    limit = rules["meal_limit"].get(grade)
    
    if limit is not None:
        fin001_passed = amount <= limit
        checked_text = f"₹{amount:,.2f} against limit ₹{limit:,.2f} for grade {grade}"
    else:
        fin001_passed = False
        checked_text = f"Grade '{grade}' has no limit in the rule card"
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit for grade",
        "checked": checked_text,
        "passed": fin001_passed
    })
    
    # Step 5: Check FIN-003 deadline
    age_days = (today - expense_date).days
    max_age_days = rules["max_age_days"]
    fin003_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old, deadline {max_age_days} days",
        "passed": fin003_passed
    })
    
    # Step 6: Check FIN-008 duplicate
    is_duplicate = (normalized_vendor, claim["expense_date"]) in seen
    fin008_passed = not is_duplicate
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"Vendor '{claim['vendor']}' on {claim['expense_date']} against {len(earlier_claims)} earlier claim(s)",
        "passed": fin008_passed
    })
    
    # Step 7: Determine decision and decided_by
    if not fin008_passed:
        # Duplicate: refuse with FIN-008
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    elif not fin003_passed:
        # Past deadline: refuse with FIN-003
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    elif fin001_passed and fin003_passed and fin008_passed:
        # All three checks passed: approve
        return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
    else:
        # FIN-001 failed (over limit or no limit): manager review
        return {"decision": "manager_review", "decided_by": "", "checks": checks}

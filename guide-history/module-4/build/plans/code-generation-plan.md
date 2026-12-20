# Code Generation Plan: Module 4

## Steps

### Step 1: Parse the expense date from the claim
- [x] Import `datetime.date` (already imported at the top of claim_rules.py)
- [x] Parse `claim["expense_date"]` from "YYYY-MM-DD" string to a `date` object using `date.fromisoformat()`
- [x] Store in a variable `expense_date`

### Step 2: Build the duplicate-detection set
- [x] Create an empty set `seen = set()`
- [x] Loop through `earlier_claims`
- [x] For each earlier claim, normalize its vendor: lowercase, collapse multiple spaces to one using `" ".join(vendor.split())`
- [x] Add `(normalized_vendor, earlier_claim["expense_date"])` to the set
- [x] This set is built once; each duplicate check is then O(1)

### Step 3: Normalize the current claim's vendor
- [x] Get `claim["vendor"]` and normalize it the same way: `normalized_vendor = " ".join(claim["vendor"].strip().lower().split())`

### Step 4: Check FIN-001 meal limit
- [x] Get `claim["grade"]` and `claim["amount"]`
- [x] Look up `rules["meal_limit"].get(grade)` to find the limit for this grade (returns None if not found)
- [x] If limit is found, check `amount <= limit`; this check passes if True
- [x] If limit is None (grade not in dict), this check fails
- [x] Build the check dict: `{"rule_id": "FIN-001", "name": "Meal limit for grade", "checked": "<amount> against <limit> for grade <grade>", "passed": <bool>}`
- [x] Add to checks list

### Step 5: Check FIN-003 deadline
- [x] Calculate age in days: `(today - expense_date).days`
- [x] Compare against `rules["max_age_days"]`; passes if `age <= max_age_days`
- [x] Build the check dict: `{"rule_id": "FIN-003", "name": "Expense within deadline", "checked": "<age> days old, deadline <max_age_days> days", "passed": <bool>}`
- [x] Add to checks list

### Step 6: Check FIN-008 duplicate
- [x] Check if `(normalized_vendor, claim["expense_date"])` is in the `seen` set
- [x] This check passes if NOT in the set (not a duplicate)
- [x] Build the check dict: `{"rule_id": "FIN-008", "name": "Not a duplicate", "checked": "vendor '<vendor>' on <date> against <n> earlier claims", "passed": <bool>}`
- [x] Add to checks list

### Step 7: Determine decision and decided_by
- [x] If FIN-008 failed (duplicate), return `{"decision": "refused", "decided_by": "FIN-008", "checks": checks}`
- [x] Else if FIN-003 failed (deadline), return `{"decision": "refused", "decided_by": "FIN-003", "checks": checks}`
- [x] Else if all three checks passed, return `{"decision": "approved", "decided_by": "AUTO-001", "checks": checks}`
- [x] Else (FIN-001 failed or any other issue), return `{"decision": "manager_review", "decided_by": "", "checks": checks}`

### Step 8: Run the locked tests
- [x] Run `uv run pytest tests/test_module4.py -v` and confirm all 11 tests pass

### Step 9: Run all tests
- [x] Run `uv run pytest -v` and confirm every test from earlier modules still passes

### Step 10: Test end-to-end with RC-14
- [x] Run `uv run ask.py --receipt receipts/RC-14.png --as E012` to upload the receipt
- [x] Run `uv run ask.py "Yes, file it" --as E012` to approve it
- [x] Confirm the response includes "Approved automatically (AUTO-001)"

### Step 11: Run check.py
- [x] Run `uv run check.py` and confirm every line passes

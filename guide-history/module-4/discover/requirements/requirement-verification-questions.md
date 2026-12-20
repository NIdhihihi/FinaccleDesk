# Requirements Verification Questions — Module 4

## Question 1: Duplicate detection scope
When comparing vendors for duplicates, should we normalize only capitals and spaces, or should we also handle punctuation (like "Cafe-Aroma" vs "Cafe Aroma")?

**Options:**
- A. Normalize only capitals and extra spaces (as stated in the prompt) ✓ Recommended
- B. Also normalize punctuation (hyphens, periods, commas)
- C. Also normalize common business suffixes (Ltd, Pvt Ltd, LLC)
- D. Other (please describe)

**Why:** The prompt says "ignoring capitals and extra spaces". Doing only what's specified keeps the function simple and predictable. We can add more normalization later if duplicates slip through.

[Answer]:

---

## Question 2: Date comparison for the 30-day deadline
The rule is "at most max_age_days old". Should "today - 30 days" pass or fail when max_age_days is 30?

**Options:**
- A. Pass: "30 days passes, 31 fails" (as stated in test_thirty_days_old_passes) ✓ Recommended
- B. Fail: only 29 days or less passes
- C. Other (please describe)

**Why:** The test `test_thirty_days_old_passes` with `expense_date="2026-11-09"` and `today=2026-12-09` (exactly 30 days) expects "approved". This confirms: age <= 30 passes.

[Answer]:

---

## Question 3: Order of refusal reasons
If a claim fails both the duplicate check and the deadline check, which `decided_by` should we return?

**Options:**
- A. FIN-008 (duplicate wins over deadline) ✓ Recommended
- B. FIN-003 (deadline wins)
- C. The first one encountered in checking order
- D. Other (please describe)

**Why:** The test `test_a_duplicate_wins_over_the_deadline` expects `decided_by == "FIN-008"`. Duplicates are a data integrity issue and should be caught first.

[Answer]:

---

## Question 4: Unknown or missing grade handling
When the employee's grade is empty or not found in the meal_limit dictionary, what should happen?

**Options:**
- A. Send to manager_review with decided_by="" (anything not clearly fine) ✓ Recommended
- B. Send to manager_review with decided_by="FIN-001"
- C. Refuse with decided_by="FIN-001"
- D. Other (please describe)

**Why:** The prompt says "anything not clearly fine goes to 'manager_review', never to 'approved'" and gives "a grade with no limit on the rule card" as an example. The test `test_no_known_limit_for_the_grade_goes_to_the_manager` expects `decision == "manager_review"`.

[Answer]:

---

## Question 5: Date format in earlier_claims
Should we assume `expense_date` in `earlier_claims` is always a string in "YYYY-MM-DD" format, or could it be a date object?

**Options:**
- A. Always a string "YYYY-MM-DD" (match the claim input format) ✓ Recommended
- B. Could be either string or date object (handle both)
- C. Always a date object
- D. Other (please describe)

**Why:** The docstring says the claim has `expense_date (YYYY-MM-DD)` as a string. The test fixtures show strings. For consistency, earlier_claims should use the same format. We'll parse strings to date objects for comparison.

[Answer]:

---

## Question 6: Checks list content
What should the "checked" field contain for each check?

**Options:**
- A. What values were compared, with their actual values (e.g., "₹2600 against limit ₹2500 for grade 3") ✓ Recommended
- B. Just the rule name restated
- C. Only the values, no context
- D. Other (please describe)

**Why:** The test `test_each_check_says_what_was_compared` asserts `check["checked"]` is truthy (not empty). Clear, specific comparisons help the student and the manager understand what was checked. Looking at `claim_decision.py`, the AUTO-001 checks show detailed "checked" strings with actual values.

[Answer]:

---

## Assumptions

1. **Input validation**: The function assumes valid inputs (claim has all required fields, rules dict has the expected structure, today is a date object). Invalid inputs are not handled; they'll raise exceptions.

2. **Vendor normalization**: "Cafe  Aroma" (two spaces) becomes "cafe aroma" (lowercase, single spaces), stored in a set for O(1) duplicate lookups.

3. **Date parsing**: `expense_date` strings will be parsed with `datetime.date.fromisoformat()`. Invalid dates will raise ValueError.

4. **Rules order**: Check FIN-001 (meal limit) first, then FIN-003 (deadline), then FIN-008 (duplicates), but report refusals in priority order: duplicates first, then deadline, with the checks list showing all three in check order.

5. **Empty earlier_claims**: An employee with no earlier claims cannot have a duplicate; FIN-008 passes.

6. **Decision priority**: "refused" beats "manager_review" beats "approved". Only return "approved" when all three checks pass.

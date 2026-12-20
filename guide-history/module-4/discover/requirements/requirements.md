# Requirements: Module 4 — Claim Decision in Code

## Goal

Implement `decide_claim()` in `claim_rules.py` to approve, refuse or escalate an expense claim using three business rules applied in pure Python code. The AI reads the receipt but never decides; a model can be fooled by text printed on a receipt, but deterministic code that checks the facts cannot.

## Functional Requirements

### FR1: Check FIN-001 meal limit by grade
Compare the claim amount against the meal limit for the employee's grade (from the rules dict). A claim at or under the limit passes this check; over the limit fails. If the grade has no limit in the rules dict, the check fails (the claim cannot be automatically approved).

**Test:** Grade 3 employee with ₹2500 passes; ₹2501 fails and goes to manager review. Grade 1 with ₹1800 fails (over their ₹1500 limit). Empty grade goes to manager review.

### FR2: Check FIN-003 deadline
Compare the claim's expense date against today's date. A claim at most 30 days old passes (30 days exactly passes, 31 days fails). Parse dates from YYYY-MM-DD strings to `datetime.date` objects and compare them as dates, never as text.

**Test:** Expense from 2026-11-09 checked on 2026-12-09 (30 days) passes. Expense from 2026-11-08 (31 days) is refused with `decided_by="FIN-003"`.

### FR3: Check FIN-008 duplicate
Build a set of (normalized_vendor, expense_date) pairs from `earlier_claims` once, before the check. Normalize each vendor by converting to lowercase and collapsing multiple spaces to one. Compare the current claim's vendor and date against this set. A match means duplicate; refuse with `decided_by="FIN-008"`.

**Test:** Earlier claim from "CAFE AROMA" on 2026-12-07; current claim from "Cafe  Aroma " (two spaces, different capitalization) on the same date is refused. Same vendor on a different date is not a duplicate.

### FR4: Return the decision and checks
Return a dict with `decision`, `decided_by`, and `checks`:
- `decision`: "refused", "approved", or "manager_review"
- `decided_by`: "FIN-008" for duplicate, "FIN-003" for late, "AUTO-001" for approved, or "" for manager review
- `checks`: list of three dicts, one per rule, each with `rule_id`, `name`, `checked` (what was compared, with actual values), and `passed` (boolean)

A duplicate is refused first (even if also past deadline). A claim passing all three rules returns "approved". Anything else (over limit, unknown grade) goes to "manager_review", never to "approved".

**Test:** All three checks appear in the returned list. Each check's `checked` field is non-empty and shows what was compared.

## Guardrails

**G1: Pure function**  
`decide_claim()` has no side effects. It calls no AI, reads no files, queries no database, and reads no clock. Everything it needs arrives as arguments. This makes it easy to test, fast to run, and impossible to trick with manipulated inputs like a crafted receipt image.  
**Enforcement:** The function signature has only four arguments (claim dict, rules dict, earlier_claims list, today date). Code review confirms no imports of `genai`, file I/O, `sqlite3`, or `datetime.datetime.now()`.

**G2: Safe default**  
Any claim that is not clearly fine goes to a human manager, never to automatic approval. Unknown grade, missing rule, over limit: all go to `manager_review`. Only a claim passing all three rules with no ambiguity returns "approved".  
**Enforcement:** Every decision path that isn't a clear pass or a clear rule violation (duplicate, deadline) sets `decision = "manager_review"`. The test suite includes edge cases: unknown grade, amount one rupee over limit.

**G3: Duplicate detection wins**  
If a claim fails multiple rules, the most serious failure is reported. A duplicate is a data integrity issue and must be caught before anything else. The order is: duplicates first, then deadline, then limit checks.  
**Enforcement:** Check FIN-008 last in the code, but when building the final decision, check if the duplicate failed; if so, return `decided_by="FIN-008"` regardless of other failures. The test `test_a_duplicate_wins_over_the_deadline` confirms this.

## How Each Requirement Will Be Tested

- **FR1 & FR2 & FR3**: `tests/test_module4.py` has eleven locked tests covering each rule individually and in combination (at limit, over limit, different grades, 30 vs 31 days, duplicate with varied spacing/caps, same vendor on another day).
- **FR4**: `test_each_check_says_what_was_compared` asserts the `checks` list structure and that `checked` is non-empty.
- **End-to-end**: File receipt RC-14.png as E012, then approve it; the desk should return "Approved automatically (AUTO-001)".
- **Regression**: `uv run pytest` runs all earlier modules' tests to confirm nothing broke.
- **Code quality**: `uv run check.py` checks formatting, type hints, and style.

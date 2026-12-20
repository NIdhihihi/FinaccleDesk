# Execution Plan: Module 4

## Files to Change

### 1. `claim_rules.py`
**What:** Replace the `raise NotImplementedError` line in `decide_claim()` with the implementation of three rules.

**Why:** This is the only file that changes in Module 4. The function's docstring is the contract; the body is empty.

**How:** 
- Parse the expense_date from the claim (YYYY-MM-DD string to `datetime.date`)
- Build a set of (normalized_vendor, date) pairs from earlier_claims for O(1) duplicate lookup
- Check FIN-001: look up the grade in `rules["meal_limit"]`; if found, compare amount <= limit
- Check FIN-003: calculate `(today - expense_date).days` and compare against `rules["max_age_days"]`
- Check FIN-008: normalize the claim's vendor and check if (normalized_vendor, expense_date) is in the set
- Build the checks list with rule_id, name, checked, passed for each
- Determine decision and decided_by based on which checks passed
- Return the dict

## Tests to Write

None. The locked tests in `tests/test_module4.py` cover all requirements. If I want to add extra tests (for example, edge cases like leap year dates or vendor names with special characters), I'll create `tests/test_module4_extra.py`, but this is not required for the module.

## What Will Not Be Done

- **No changes** to `claim_decision.py`, `receipt_reader.py`, `receipt_flow.py`, `claims_store.py`, `handler.py`, or any other given files.
- **No changes** to `tests/test_module4.py` (it's locked).
- **No AI call, file I/O, database query, or clock read** inside `decide_claim()`: it stays pure.
- **No logging, printing, or debugging output** inside `decide_claim()`: tests run silently.
- **No new data files or configuration**: the rule card and employees CSV are given and unchanged.

## Work Units

This is one unit of work: fill in one function in one file. The function has about 40-50 lines (normalize vendors, build the set, three checks, build the checks list, decide).

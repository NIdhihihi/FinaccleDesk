# Execution Plan: Signed Approval Links

## Files to Change

### 1. `links.py` (modify)
Fill in the four empty functions with their implementations:
- `sign()`: Use `hmac.new()` with SHA256 to create the signature, return as hex
- `make_token()`: Join claim_id, decision, and expiry with dots, append the signature
- `check_token()`: Parse and validate the token structure, verify signature with timing-safe comparison, check expiry
- `record_decision()`: Execute a guarded UPDATE statement, return True/False based on rowcount

## Tests to Run

1. **Module 5 unit tests**: `uv run pytest tests/test_module5.py`
   - Tests all four functions in isolation with known inputs and outputs
   
2. **Full test suite**: `uv run pytest`
   - Ensures the new code doesn't break earlier modules

3. **Terminal approval flow**: `uv run approvals.py list` and `uv run approvals.py decide "<link>"`
   - Tests the functions through the given `approvals.py` interface with real database

4. **Code quality**: `uv run check.py`
   - Runs all project quality checks

## What I Will Not Do

- Change any file other than `links.py` (the given files `approvals.py`, `approval_pages.py`, and the locked test file remain untouched)
- Add logging or printing of the secret key
- Use `==` for signature comparison instead of `hmac.compare_digest()`
- Implement read-then-write logic for the decision recording (only atomic UPDATE)
- Add commit statements to `record_decision()`
- Create user stories (the module prompt doesn't ask for them)
- Build extra features beyond the four functions

## Work Units

This is one unit of work: implement four small, tightly related functions that together provide signed approval links. All four will be written and tested together since they depend on each other.

# Requirements: Signed Approval Links and "First Click Wins"

## Goal
Implement four functions in `links.py` that create cryptographically signed approval links and enforce that only the first manager decision on a claim is recorded, even if multiple clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 Signature Generation
The `sign()` function takes a payload string and a secret key, and returns the HMAC-SHA256 signature as 64 lowercase hexadecimal characters.

**Test**: Call `sign("EXP-0035.approve.1800172800", KEY)` and verify it returns `"c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"`. Verify different payloads or keys produce different signatures.

### FR2: Token Creation
The `make_token()` function assembles a token in the form `claim_id.decision.expiry.signature`, where the signature covers the first three parts joined by dots.

**Test**: Create a token for claim `EXP-0035`, decision `approve`, expiry `1800172800`. Verify it starts with `"EXP-0035.approve.1800172800."` and has exactly three dots. Verify `check_token()` returns `("ok", "EXP-0035", "approve")`.

### FR3: Token Validation
The `check_token()` function validates a token's structure, signature, and expiry. It returns `(outcome, claim_id, decision)` where outcome is `"ok"`, `"invalid"`, or `"expired"`.

**Test**: 
- A well-formed token with correct signature and future expiry returns `("ok", claim_id, decision)`.
- A token with any character changed, wrong structure, or mismatched signature returns `("invalid", "", "")`.
- A token where `now >= expiry` returns `("expired", claim_id, decision)`.

### FR4: First Click Wins
The `record_decision()` function records a manager decision only if the claim's status is still `manager_review`. It returns `True` if this click was first, `False` if the claim was already decided.

**Test**: 
- Call `record_decision()` on a claim with status `manager_review`: it updates the status to the new status (e.g., `approved`) and `decided_by` to `manager`, and returns `True`.
- Call it again on the same claim: nothing changes and it returns `False`.
- Call it on a claim with any other status (e.g., `refused`): nothing changes and it returns `False`.

## Guardrails

### G1: Timing-Safe Signature Comparison
Signatures must be compared using `hmac.compare_digest()`, never with `==`. This prevents timing attacks where the comparison time reveals how many characters of a forged signature were correct.

**Enforcement**: The code uses `hmac.compare_digest(expected_sig, provided_sig)` in `check_token()`.

### G2: Atomic "First Click Wins"
The decision must be recorded with one guarded UPDATE statement that includes `status = 'manager_review'` in its WHERE clause. The row count (0 or 1) determines whether this click was first. Never read the status first and then write, because two clicks at the same moment could both pass the read.

**Enforcement**: `record_decision()` executes `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'` and checks `cursor.rowcount`.

### G3: No Secret Key Leakage
The secret key in `data/approval.key` must never be printed, logged, committed to git, or exposed in any way. It stays in that file and is passed only as a parameter between functions.

**Enforcement**: 
- Code never prints or logs the key
- `data/approval.key` is already in `.gitignore`
- The finish checklist includes a key check that searches staged files for key patterns

### G4: Transaction Safety
`record_decision()` must not commit the database transaction. The caller (`approvals.py`) owns the transaction and may need to roll it back or add other operations.

**Enforcement**: `record_decision()` performs only the UPDATE statement and returns; it never calls `conn.commit()`.

## Summary
These four functions provide cryptographic integrity (a link can't be forged) and concurrency safety (only one decision counts) for manager approval links, using industry-standard HMAC-SHA256 and database-level atomic updates.

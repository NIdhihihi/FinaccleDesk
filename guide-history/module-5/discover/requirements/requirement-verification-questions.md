# Requirements Verification Questions - Module 5

Based on the module prompt and the given code, I have no questions that would change what I build. The contracts in the docstrings, the locked tests, and the module rules are complete and clear.

## Assumptions I am making:

1. **Token structure is fixed**: The token format `claim_id.decision.expiry.signature` is exactly as documented, with no optional parts or variations.

2. **Signature encoding**: The HMAC-SHA256 signature is encoded as 64 lowercase hexadecimal characters (not uppercase, not base64).

3. **Claim ID format**: Claim IDs follow the pattern `EXP-` followed by digits (e.g., `EXP-0035`), as shown in the tests and the module context.

4. **Decision values**: The only valid decision values are `approve` and `reject` (lowercase), as shown in `approvals.py` DECISIONS dict.

5. **Expiry comparison**: A token is expired when `now >= expiry` (at or after), not just strictly after.

6. **Record decision behavior**: The function sets `decided_by` to the literal string `'manager'` for any manager decision, whether approve or reject.

These assumptions come directly from the given code and tests, so they should be correct. If any of them is wrong, please let me know.

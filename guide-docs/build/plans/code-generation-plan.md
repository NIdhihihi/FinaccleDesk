# Code Generation Plan: Signed Approval Links

## Steps

- [x] **Step 1**: Import required modules (`hmac`, `hashlib`, `re`) at the top of `links.py`

- [x] **Step 2**: Implement `sign(payload: str, key: bytes) -> str`
  - Create HMAC with `hmac.new(key, payload.encode('utf-8'), hashlib.sha256)`
  - Return the hex digest as lowercase using `.hexdigest()`

- [x] **Step 3**: Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - Build the payload by joining claim_id, decision, and expires_at with dots: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign()` to get the signature
  - Return payload with signature appended: `f"{payload}.{signature}"`

- [x] **Step 4**: Implement `check_token(token: str, key: bytes, now: int) -> tuple[str, str, str]`
  - Use regex to parse the token: `(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})`
  - If regex doesn't match, return `("invalid", "", "")`
  - Extract claim_id, decision, expiry, and provided_signature from the match groups
  - Reconstruct the payload from the first three parts
  - Compute the expected signature by calling `sign(payload, key)`
  - Compare signatures using `hmac.compare_digest(expected_signature, provided_signature)`
  - If signatures don't match, return `("invalid", "", "")`
  - Convert expiry string to int and check if `now >= expiry`
  - If expired, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`

- [x] **Step 5**: Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - Execute: `UPDATE claims SET status = ?, decided_by = 'manager' WHERE claim_id = ? AND status = 'manager_review'`
  - Use parameters: `(new_status, claim_id)`
  - Get the cursor and check `cursor.rowcount`
  - Return `True` if rowcount is 1 (first click), `False` if 0 (already decided or not waiting)
  - Do NOT call `conn.commit()`

- [x] **Step 6**: Run `uv run pytest tests/test_module5.py` to verify all functions work correctly

- [x] **Step 7**: Run `uv run pytest` to ensure no regressions in earlier modules

- [x] **Step 8**: Run `uv run check.py` to verify code quality

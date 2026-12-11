# Code Generation Plan - Module 5

## Steps

### Phase 1: Signature functions

- [x] **Step 1.1**: Import required modules at top of `links.py`
  - Add `import hmac`
  - Add `import hashlib`
  - Add `import re` (for token validation regex)

- [x] **Step 1.2**: Implement `sign(payload: str, key: bytes) -> str`
  - Encode payload as UTF-8: `payload.encode('utf-8')`
  - Create HMAC: `hmac.new(key, payload_bytes, hashlib.sha256)`
  - Return hexdigest: `.hexdigest()` (automatically lowercase)

- [x] **Step 1.3**: Implement `make_token(claim_id: str, decision: str, expires_at: int, key: bytes) -> str`
  - Build payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Call `sign(payload, key)` to get signature
  - Return full token: `f"{payload}.{signature}"`

- [x] **Step 1.4**: Test Phase 1
  - Run `uv run pytest tests/test_module5.py::test_the_signature_is_hmac_sha256_in_hex -v`
  - Run `uv run pytest tests/test_module5.py::test_a_good_link_works -v`
  - Verify both pass before continuing

### Phase 2: Token validation

- [x] **Step 2.1**: Implement `check_token()` - basic structure and parsing
  - Define token pattern regex: `r'^(EXP-\d+)\.(approve|reject)\.(\d{1,12})\.([0-9a-f]{64})$'`
  - Try to match token against pattern
  - If no match, return `("invalid", "", "")`
  - Extract groups: `claim_id, decision, expiry_str, provided_sig = match.groups()`

- [x] **Step 2.2**: Implement `check_token()` - signature verification
  - Parse expiry as int: `expires_at = int(expiry_str)`
  - Rebuild payload: `f"{claim_id}.{decision}.{expires_at}"`
  - Calculate expected signature: `expected_sig = sign(payload, key)`
  - Compare with `hmac.compare_digest(expected_sig, provided_sig)`
  - If signatures don't match, return `("invalid", "", "")`

- [x] **Step 2.3**: Implement `check_token()` - expiry check
  - Check if `now >= expires_at`
  - If expired, return `("expired", claim_id, decision)`
  - Otherwise return `("ok", claim_id, decision)`

- [x] **Step 2.4**: Test Phase 2
  - Run `uv run pytest tests/test_module5.py::test_a_changed_letter_is_refused -v`
  - Run `uv run pytest tests/test_module5.py::test_a_link_signed_with_another_key_is_refused -v`
  - Run `uv run pytest tests/test_module5.py::test_a_badly_formed_token_is_refused -v`
  - Run `uv run pytest tests/test_module5.py::test_an_expired_link_is_refused -v`
  - Verify all pass before continuing

### Phase 3: Database decision recording

- [x] **Step 3.1**: Implement `record_decision(conn: sqlite3.Connection, claim_id: str, new_status: str) -> bool`
  - Execute guarded UPDATE: `cursor = conn.execute("UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'", (new_status, "manager", claim_id))`
  - Check row count: `return cursor.rowcount == 1`
  - Do not call `conn.commit()`

- [x] **Step 3.2**: Test Phase 3
  - Run `uv run pytest tests/test_module5.py::test_the_first_click_records_the_decision -v`
  - Run `uv run pytest tests/test_module5.py::test_a_second_click_changes_nothing -v`
  - Run `uv run pytest tests/test_module5.py::test_a_claim_that_is_not_waiting_is_never_changed -v`
  - Verify all pass before continuing

### Phase 4: Integration and verification

- [x] **Step 4.1**: Run all Module 5 tests
  - Run `uv run pytest tests/test_module5.py -v`
  - Verify all 10 tests pass

- [x] **Step 4.2**: Run all project tests
  - Run `uv run pytest`
  - Verify no regressions in earlier modules

- [x] **Step 4.3**: Manual testing with approvals.py
  - Run `uv run approvals.py list` to see waiting claims with links
  - If no claims waiting, file RC-10: `uv run ask.py --receipt receipts/RC-10.png --as E013`, then `uv run ask.py "Yes, file it" --as E013`
  - Copy one Approve link from the output

- [x] **Step 4.4**: Test decision recording
  - Run `uv run approvals.py decide "<approve_link>"`
  - Verify output: "Decision recorded: approved"
  - Run the same command again
  - Verify output: "Decision already recorded"

- [x] **Step 4.5**: Run final checks
  - Run `uv run check.py`
  - Verify all checks pass

- [x] **Step 4.6**: Write test report
  - Document all test results with actual output
  - Quote the pytest summary lines
  - Quote the approvals.py command outputs
  - Quote the check.py results

## Security checklist

Before marking any step complete, verify:
- ✓ Signatures compared with `hmac.compare_digest()`, never `==`
- ✓ No `print()` or `logging` statements added
- ✓ No `conn.commit()` in `record_decision()`
- ✓ Guarded UPDATE uses `WHERE claim_id = ? AND status = 'manager_review'`
- ✓ Row count checked to determine first vs. second click

## Expected outcome

A complete `links.py` with four working functions that:
1. Generate HMAC-SHA256 signatures as lowercase hex
2. Create tokens with proper structure
3. Validate tokens for format, signature, and expiry
4. Record decisions atomically with first-click-wins guarantee

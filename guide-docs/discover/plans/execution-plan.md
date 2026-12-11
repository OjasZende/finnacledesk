# Execution Plan - Module 5

## Files to change

### 1. `links.py`
Fill in the four empty functions:
- `sign(payload, key)` - HMAC-SHA256 signature generation
- `make_token(claim_id, decision, expires_at, key)` - Token construction
- `check_token(token, key, now)` - Token validation (format, signature, expiry)
- `record_decision(conn, claim_id, new_status)` - Guarded UPDATE for first-click-wins

No other files will be modified.

## Implementation order

### Phase 1: Signature functions (independent)
1. **Implement `sign()`** - Use `hmac.new()` with `hashlib.sha256`, encode payload as UTF-8, return `.hexdigest()`
2. **Implement `make_token()`** - Join the first three parts with dots, call `sign()`, append signature
3. **Test signatures** - Run `test_the_signature_is_hmac_sha256_in_hex()` and `test_a_good_link_works()`

### Phase 2: Token validation (depends on Phase 1)
4. **Implement `check_token()`** - Parse token, validate format with regex, check signature with `hmac.compare_digest()`, check expiry
5. **Test validation** - Run all `check_token` tests: changed letters, wrong key, bad format, expiry

### Phase 3: Database decision recording (independent of Phase 1-2)
6. **Implement `record_decision()`** - Execute guarded UPDATE with WHERE clause, return True/False based on `cursor.rowcount`
7. **Test recording** - Run all `record_decision` tests: first click, second click, non-waiting claim

### Phase 4: Integration testing
8. **Run all Module 5 tests** - `uv run pytest tests/test_module5.py`
9. **Run all project tests** - `uv run pytest` to verify earlier modules still work
10. **Manual testing** - Use `approvals.py list` and `approvals.py decide` commands
11. **Final checks** - Run `uv run check.py`

## Tests to write

No new test files needed. The locked test file `tests/test_module5.py` covers all requirements:
- Signature generation correctness
- Token format and construction
- Changed/forged/expired link rejection
- First-click-wins behavior
- Status-based decision recording

## What we will NOT do

- Modify any given files (`approvals.py`, `approval_pages.py`, `tests/test_module5.py`)
- Add logging or print statements in `links.py`
- Add input validation beyond what's specified (e.g., checking key length)
- Handle the secret key creation or storage (already done by `approvals.py`)
- Implement the web pages or terminal commands (already done)
- Add transaction management or commits in `record_decision()` (caller handles this)

## Key implementation notes

**Security considerations:**
- Use `hmac.compare_digest()` for constant-time signature comparison to prevent timing attacks
- Never print, log, or expose the secret key
- The guarded UPDATE prevents race conditions without explicit locking

**Format requirements:**
- Claim IDs: `EXP-` followed by digits (regex: `EXP-\d+`)
- Decisions: exactly "approve" or "reject"
- Expiry: 1-12 digits
- Signature: exactly 64 lowercase hexadecimal characters

**Database behavior:**
- The WHERE clause `claim_id = ? AND status = 'manager_review'` atomically checks and updates
- `cursor.rowcount == 1` means this click was first
- `cursor.rowcount == 0` means already decided or not waiting
- No commit in `record_decision()`; the caller commits after also updating `approval_requests`

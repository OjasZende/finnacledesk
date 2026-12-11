# Requirements - Module 5: Signed Links and "First Click Wins"

## Goal

Fill in four functions in `links.py` so that manager approval links are unforgeable and decisions are recorded exactly once, even when two clicks arrive at the same moment.

## Functional Requirements

### FR1: HMAC-SHA256 signature generation
`sign(payload, key)` returns the HMAC-SHA256 signature of the payload (UTF-8 encoded) with the given key, as 64 lowercase hexadecimal characters.

**How tested:** `test_the_signature_is_hmac_sha256_in_hex()` checks that the signature for a known input matches the expected hash, that different inputs or keys produce different signatures, and that all characters are lowercase hex digits (0-9, a-f).

### FR2: Token creation
`make_token(claim_id, decision, expires_at, key)` returns a token in the form `claim_id.decision.expires_at.signature`, where the signature is the HMAC-SHA256 of the first three parts joined by dots.

**How tested:** `test_a_good_link_works()` checks that a token starts with the claim ID and decision, has exactly 3 dots, and that `check_token()` accepts it.

(Note: `check_token(token, key, now)` returns `("ok", claim_id, decision)` for valid, unexpired tokens with correct form and matching signature.)

### FR3: Changed links are refused
A link with any changed character (in the claim ID, decision, expiry, or signature), wrong format, or signed with a different key is refused. `check_token(token, key, now)` returns `("invalid", "", "")` for such tokens.

**How tested:** `test_a_changed_letter_is_refused()` checks that changing any part (signature, decision, claim ID, or expiry) makes the token invalid. `test_a_link_signed_with_another_key_is_refused()` and `test_a_badly_formed_token_is_refused()` check various invalid formats.

### FR4: Expired links are refused
A link at or after its expiry time is refused. `check_token(token, key, now)` returns `("expired", claim_id, decision)` when `now >= expires_at`, even if the token's format and signature are valid.

**How tested:** `test_an_expired_link_is_refused()` checks that a token with `expires_at = now - 1` is expired, and that `expires_at = now` is also expired.

### FR5: A second click changes nothing
`record_decision(conn, claim_id, new_status)` updates the claim's status to `new_status` and sets `decided_by` to `"manager"` only if the claim's current status is `"manager_review"`. It returns `True` if a row was updated (this click was first), `False` otherwise. A second click, even with a different decision, changes nothing.

**How tested:** `test_the_first_click_records_the_decision()` checks that the first call returns `True` and updates the database. `test_a_second_click_changes_nothing()` verifies that a second call with a different decision returns `False` and leaves the first decision unchanged. `test_a_claim_that_is_not_waiting_is_never_changed()` confirms that claims not in `manager_review` status are never modified.

## Guardrails (what must never happen)

### G1: Timing attacks on signatures must not succeed
Signature comparison uses `hmac.compare_digest()`, never `==`. Why: `==` stops comparing at the first different character, so measuring how long the comparison takes reveals how many characters of a forged signature matched. `hmac.compare_digest()` takes constant time regardless of where the difference is, preventing this information leak.

**How enforced:** Code review will verify that `check_token()` calls `hmac.compare_digest()` to compare the expected and provided signatures.

**How tested:** Manual code inspection during the code review stage. The test suite cannot directly test timing behavior, but `test_a_changed_letter_is_refused()` and `test_a_link_signed_with_another_key_is_refused()` confirm that invalid signatures are rejected.

### G2: Race conditions must not allow double decisions
Two clicks arriving simultaneously must not both record a decision. The first to reach the database wins; the second changes nothing.

**How enforced:** `record_decision()` uses a single guarded UPDATE statement: `UPDATE claims SET status = ?, decided_by = ? WHERE claim_id = ? AND status = 'manager_review'`. The WHERE clause checks the status in the same statement that changes it, eliminating the gap between reading and writing. The UPDATE's row count indicates whether a row was changed.

**How tested:** `test_a_second_click_changes_nothing()` simulates two sequential clicks with opposite decisions and verifies the second returns `False` and leaves the status unchanged. While the test doesn't use threads, the guarded UPDATE prevents races at the database level regardless of timing.

### G3: Functions must not commit transactions
`record_decision()` must not call `conn.commit()`. The caller (`approvals.py`) manages the transaction and commits only after recording both the decision in the claims table and the timestamp in the approval_requests table.

**How enforced:** `record_decision()` will not include any commit statement. The caller wraps it in `BEGIN IMMEDIATE` and commits or rolls back based on the result.

**How tested:** `test_the_first_click_records_the_decision()` calls `record_decision()` and then queries the database, verifying that changes are visible. If `record_decision()` committed, subsequent operations in the caller's transaction would fail or behave unexpectedly. This is also verified by code review.

### G4: The secret key must never leak
The key in `data/approval.key` must never be printed, logged, or committed to version control. Our functions receive the key as a parameter but never output it.

**How enforced:** None of the four functions print, log, or return the key. `approvals.py` loads the key and passes it to our functions, but never exposes it. The file is already listed in `.gitignore`.

**How tested:** Code review confirms no print/log statements involve the key. `uv run check.py` includes a check that `data/approval.key` is in `.gitignore`. The Finish stage includes a check that runs `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` on staged files to ensure no keys are committed (this checks for API keys; the approval key is binary and wouldn't match, but the broader principle is enforced by never staging `data/approval.key`).

## Success Criteria Summary

The module is complete when:
1. All tests in `tests/test_module5.py` pass
2. All tests from earlier modules still pass
3. `uv run approvals.py list` shows waiting claims with links
4. `uv run approvals.py decide "<link>"` records a decision on first click, refuses the second
5. `uv run check.py` passes all checks
6. `data/approval.key` is never staged or committed

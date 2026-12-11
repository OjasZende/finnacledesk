# Requirements Verification Questions - Module 5

## Questions

### Q1: Token expiry boundary
When checking if a token has expired, should a token be considered expired when `now == expires_at`, or only when `now > expires_at`?

**Options:**
A. Expired when `now >= expires_at` (at or after the expiry time)
B. Expired only when `now > expires_at` (strictly after)
C. Use a small grace period (e.g., 1 second)
D. Other (please describe)

**Recommended:** A - The test file shows `check_token(make_token("EXP-0035", "reject", NOW, KEY), KEY, NOW)[0] == "expired"`, meaning exactly at expiry time counts as expired.

**Reasoning:** This is clearer and safer: once the clock reaches the expiry timestamp, the link is no longer valid.

[Answer]:A, at or after the expiry it is expired.

---

### Q2: Claim ID format validation
Should `check_token()` validate that claim IDs match the pattern `EXP-` followed by digits (like `EXP-0035`), or accept any claim ID as long as the signature is valid?

**Options:**
A. Validate the pattern strictly: `EXP-` followed by 1 or more digits
B. Accept any non-empty claim ID
C. Accept any claim ID that doesn't contain dots (since dots are the delimiter)
D. Other (please describe)

**Recommended:** A - The docstring says "claim IDs look like EXP-0035" and all examples follow this pattern. Strict validation prevents malformed tokens.

**Reasoning:** Defense in depth: even though the signature protects integrity, validating the expected format catches errors early.

[Answer]:A, Validate the pattern strictly: `EXP-` followed by 1 or more digits.

---

### Q3: Decision validation
Should `check_token()` accept only "approve" and "reject" as valid decisions, or accept other values as long as the signature is valid?

**Options:**
A. Accept only "approve" and "reject" (strict validation)
B. Accept any non-empty decision value
C. Accept any decision value that doesn't contain dots
D. Other (please describe)

**Recommended:** A - The docstring explicitly says "the decision is approve or reject", and `approvals.py` only uses these two values in the DECISIONS dict.

**Reasoning:** The system is designed for binary approve/reject decisions. Accepting other values would be meaningless in the context.

[Answer]:A, Accept only "approve" and "reject" (strict validation).

---

### Q4: Expiry timestamp validation
What range of expiry timestamps should be considered valid?

**Options:**
A. Any positive integer (1 to 9999999999999, allowing up to 12 digits as per the token pattern)
B. Must be a reasonable Unix timestamp (between 0 and 9999999999, limiting to 10 digits)
C. Must be in the future relative to some reference time
D. Other (please describe)

**Recommended:** A - The test shows the pattern allows "1 to 12 digits" (\\d{1,12}), so any integer in that range with valid signature should parse. We don't validate that it's reasonable, only that it matches the format and check expiry at validation time.

**Reasoning:** The expiry check happens separately from format validation. Format validation just ensures it's digits; the expiry check compares it to `now`.

[Answer]:A, Any positive integer (1 to 9999999999999, allowing up to 12 digits as per the token pattern).

---

### Q5: Error handling in record_decision
If the database UPDATE fails for reasons other than "claim not in manager_review status" (e.g., constraint violation, claim doesn't exist), should `record_decision()` raise an exception or return False?

**Options:**
A. Raise an exception - let the caller handle database errors
B. Return False for any failure
C. Check if the claim exists first and raise ValueError if not, return False only for status mismatch
D. Other (please describe)

**Recommended:** A - The function's contract is to return True if this click was first, False if already decided. Database errors are exceptional conditions that the caller (approvals.py) should handle in its transaction management.

**Reasoning:** Returning False means "already decided", which is semantically different from "database error". The caller wraps this in try/except anyway.

[Answer]:A, The function's contract is to return True if this click was first, False if already decided. Database errors are exceptional conditions that the caller (approvals.py) should handle in its transaction management.

---

### Q6: Signature encoding
Should the signature always be lowercase hexadecimal, or should `check_token()` accept uppercase as well?

**Options:**
A. Accept both lowercase and uppercase hex (case-insensitive comparison)
B. Accept only lowercase hex (strict validation)
C. Accept only the case that `sign()` produces
D. Other (please describe)

**Recommended:** B - The test shows `assert all(c in "0123456789abcdef" for c in sign("a", KEY))`, explicitly checking for lowercase. The docstring says "64 lower-case hexadecimal characters".

**Reasoning:** The spec is explicit about lowercase. This prevents ambiguity and potential confusion with different encodings.

[Answer]:B, Accept only lowercase hex (strict validation).

---

---

## Points explicitly covered

These requirements are already clear from your instructions and don't need questions:

1. ✓ **Signature construction**: The signature covers the first three parts joined by dots (claim_id.decision.expiry), so changing any part breaks it.

2. ✓ **Timing-safe comparison**: Signatures are compared with `hmac.compare_digest`, never `==`. Why: `==` stops at the first different character, so its timing can reveal how much of a forged signature was right.

3. ✓ **Expiry boundary**: At or after the expiry time (`now >= expires_at`), the link is expired. (Covered in Q1, answer is A)

4. ✓ **First click wins implementation**: `record_decision()` is one UPDATE with `WHERE claim_id = ? AND status = 'manager_review'`, and the row count says whether it changed a row; there is no separate read first. Why: reading the status and then writing leaves a gap in which a second click can also read "waiting".

5. ✓ **Transaction ownership**: `approvals.py` commits; `record_decision()` doesn't commit.

6. ✓ **Key security**: The secret key stays in `data/approval.key`, made by `approvals.py` and already in `.gitignore`; it is never printed, logged or committed by our code.

---

## Assumptions

1. **UTF-8 encoding**: The payload for HMAC signing is encoded as UTF-8 bytes (this is Python 3's default and what the docstring implies).

2. **No whitespace handling**: Tokens are expected to be exact strings with no leading/trailing whitespace. The caller (`approvals.py`) already strips with `(token or "").strip()` before calling our functions.

3. **Thread safety**: The database connection passed to `record_decision()` is owned by the caller, and the caller manages transaction isolation. We don't need to add locking beyond what SQLite provides with the guarded UPDATE.

4. **No logging**: The functions don't log anything. The caller (`approvals.py`) handles all logging.

5. **SHA-256 specifically**: We use `hashlib.sha256` for the HMAC, as specified in the module description.

6. **Empty key not checked**: We assume the caller provides a valid 32-byte key. We don't validate the key parameter.

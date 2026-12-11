#!/usr/bin/env python
import sys
sys.path.insert(0, '.')

from links import sign, make_token, check_token, record_decision

KEY = b"k" * 32
NOW = 1_800_000_000
LATER = NOW + 48 * 3600

# Test 1: Signature
result = sign("EXP-0035.approve.1800172800", KEY)
expected = "c4cc7040613084bd8ff103de8d4a19e38484fc1427fd9ca78c7308e21764bf9c"
print(f"Test 1 - Signature: {'PASS' if result == expected else 'FAIL'}")
if result != expected:
    print(f"  Expected: {expected}")
    print(f"  Got: {result}")

# Test 2: Good link
token = make_token("EXP-0035", "approve", LATER, KEY)
print(f"Test 2 - Token format: {'PASS' if token.startswith('EXP-0035.approve.') and token.count('.') == 3 else 'FAIL'}")
outcome, claim_id, decision = check_token(token, KEY, NOW)
print(f"Test 3 - Good token: {'PASS' if outcome == 'ok' else 'FAIL'}")

# Test 4: Changed letter
changed = token[:-1] + ("0" if token[-1] != "0" else "1")
outcome, _, _ = check_token(changed, KEY, NOW)
print(f"Test 4 - Changed letter: {'PASS' if outcome == 'invalid' else 'FAIL'}")

# Test 5: Expired
expired_token = make_token("EXP-0035", "reject", NOW - 1, KEY)
outcome, _, _ = check_token(expired_token, KEY, NOW)
print(f"Test 5 - Expired token: {'PASS' if outcome == 'expired' else 'FAIL'}")

# Test 6: Exactly at expiry
at_expiry = make_token("EXP-0035", "reject", NOW, KEY)
outcome, _, _ = check_token(at_expiry, KEY, NOW)
print(f"Test 6 - At expiry: {'PASS' if outcome == 'expired' else 'FAIL'}")

# Test 7: Database test
import sqlite3
conn = sqlite3.connect(":memory:")
conn.execute("CREATE TABLE claims (claim_id TEXT PRIMARY KEY, status TEXT, decided_by TEXT)")
conn.execute("INSERT INTO claims VALUES ('EXP-0035', 'manager_review', '')")

first = record_decision(conn, "EXP-0035", "approved")
print(f"Test 7 - First click: {'PASS' if first == True else 'FAIL'}")

row = conn.execute("SELECT status, decided_by FROM claims").fetchone()
print(f"Test 8 - Status updated: {'PASS' if row == ('approved', 'manager') else 'FAIL'}")

second = record_decision(conn, "EXP-0035", "rejected")
print(f"Test 9 - Second click: {'PASS' if second == False else 'FAIL'}")

row = conn.execute("SELECT status FROM claims").fetchone()
print(f"Test 10 - Status unchanged: {'PASS' if row == ('approved',) else 'FAIL'}")

print("\nQuick tests complete!")

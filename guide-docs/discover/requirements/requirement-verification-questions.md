# Module 3a: Requirements Verification Questions

## Questions for the Student

### 1. When an unknown employee ID calls the tool (like E999), what should it return?
**A.** An empty list (no claims)  
**B.** An error saying "employee not found"  
**C.** All claims in the system  
**D.** Other (please describe)

**Recommended:** A - The test expects an empty list for unknown employees.

**Why:** Returning an empty list is simpler and doesn't leak whether an employee ID exists. The test `test_an_unknown_employee_gets_no_claims` expects this behavior.

[Answer]: A - Empty list

---

### 2. Should the tool validate that the employee_id exists in employees.csv before returning claims?
**A.** Yes, check employees.csv first  
**B.** No, just filter expense_claims.csv by employee_id  
**C.** Check only if claims are found  
**D.** Other (please describe)

**Recommended:** B - Just filter the claims file.

**Why:** The test shows E999 should get an empty list, not an error. This means we don't need to validate against employees.csv; we just return whatever claims match the asker's ID in expense_claims.csv.

[Answer]: B - Just filter expense_claims.csv

---

### 3. What format should the amount field use?
**A.** Integer rupees (650, 900, 1840)  
**B.** Float with two decimals (650.00, 900.00)  
**C.** String with currency symbol ("₹650")  
**D.** Other (please describe)

**Recommended:** A - Integer rupees as they appear in the CSV.

**Why:** The CSV has integer amounts (650, 900, 1840, etc.), and the requirements say "amounts in rupees" without specifying decimals. Keeping the CSV format is simplest.

[Answer]: A - Integer rupees

---

### 4. Should decided_by be included in the returned claim data?
**A.** Yes, include all fields from the CSV  
**B.** No, only the fields listed in the test  
**C.** Include it only for approved claims  
**D.** Other (please describe)

**Recommended:** A - Include all fields.

**Why:** The test checks for eight specific fields but doesn't forbid others. Including all CSV fields gives complete information and is simpler than filtering.

[Answer]: A - Include all fields

---

### 5. How should the tool handle CSV reading errors (file not found, corrupt data)?
**A.** Return an empty list  
**B.** Raise an error that explains the problem  
**C.** Log the error and return empty list  
**D.** Other (please describe)

**Recommended:** B - Raise an error.

**Why:** A missing or corrupt data file is a system problem, not an empty result. The desk should know the tool is broken, not think there are no claims.

[Answer]: B - Raise an error

---

### 6. Should the CSV file path be hardcoded or read from an environment variable?
**A.** Hardcoded as `data/expense_claims.csv` relative to project root  
**B.** Environment variable for flexibility  
**C.** Configuration file  
**D.** Other (please describe)

**Recommended:** A - Hardcoded relative path.

**Why:** The existing `handbook_search` module hardcodes its data path. The tests expect the tool to work without extra configuration, and this is a classroom project, not production.

[Answer]: A - Hardcoded relative path

---

## Student Answers Provided

The student provided direct answers to the key design questions:

### 7. Tool inputs
**Answer:** The tool takes no inputs at all. It reads who is asking from `_meta`.

**Why:** The AI model writes a tool's inputs. If the tool took an employee ID, a cleverly worded message could make the model pass someone else's ID. This is the core security requirement.

[Answer]: No inputs - read asker from _meta only

---

### 8. Error message for missing asker
**Answer:** The error for a missing asker uses the word "asker".

**Why:** The test `test_a_call_with_no_asker_is_refused` checks that the error message contains "asker" (case-insensitive).

[Answer]: Error must contain the word "asker"

---

### 9. Sort order for returned claims
**Answer:** Claims come newest first, by expense_date.

**Why:** The test `test_claims_come_newest_first` verifies that E012's claims are ordered [EXP-0031, EXP-0027], which are dated 2026-12-02 and 2026-11-20 respectively.

[Answer]: Sort by expense_date descending (newest first)

---

### 10. Which CSV columns to return
**Answer:** Every column of data/expense_claims.csv is returned.

**Why:** Complete information is simpler than filtering. The test checks for specific fields but doesn't forbid others.

[Answer]: Return all columns from the CSV

---

### 11. Date format in returned data
**Answer:** Dates stay as YYYY-MM-DD.

**Why:** The CSV already uses this format, and the test checks that expense_date matches "2026-12-07" exactly.

[Answer]: YYYY-MM-DD (as in CSV)

---

### 12. Empty values in CSV
**Answer:** An empty "decided_by" stays as an empty value.

**Why:** Some claims (like EXP-0033) have blank decided_by in the CSV. These should be returned as-is, not converted to null or omitted.

[Answer]: Empty CSV values stay empty (empty string)

---

## Assumptions

1. **CSV structure is stable:** The expense_claims.csv columns won't change during this module.

2. **Claims are small:** We can load the entire CSV into memory. This is realistic for a laptop help desk with synthetic test data.

3. **No concurrent writes:** The CSV isn't being written while we read it. This matches the read-only nature of the tool.

4. **Standard CSV format:** The file uses standard CSV with comma separators and a header row.

5. **MCP server location:** The server runs from the project root directory, so relative paths work.

6. **CSV file path:** Hardcoded as `data/expense_claims.csv` relative to project root, following the pattern of existing tools.

# Module 3a: Code Generation Plan

## Steps to implement get_my_expense_claims

### Step 1: Create the empty input model
- [x] Add a Pydantic `BaseModel` class named `GetMyExpenseClaimsInput` with no fields
- [x] This enforces that the tool accepts no arguments from the AI model

**Why:** An empty model validates that the input is `{}`, preventing the model from passing any parameters.

---

### Step 2: Add the tool function signature
- [x] Add `@mcp.tool()` decorator
- [x] Define function `get_my_expense_claims(ctx: Context) -> str`
- [x] No other parameters - the tool takes no inputs

**Why:** FastMCP registers functions decorated with `@mcp.tool()`. The `Context` parameter gives access to `request_context.meta`.

---

### Step 3: Write the tool's docstring
- [x] Describe what the tool returns: a JSON list of the employee's expense claims
- [x] List all fields: claim_id, employee_id, expense_date (YYYY-MM-DD), vendor, category, amount (rupees), status, decided_by, submitted_on (YYYY-MM-DD)
- [x] State that it takes no input
- [x] State that claims are newest first by expense_date

**Why:** The AI model reads the docstring to decide when to call the tool and what to expect.

---

### Step 4: Read and validate the asker ID
- [x] Use `asker_id = getattr(ctx.request_context.meta, "asker_id", None)`
- [x] Check if `asker_id is None`
- [x] If None, raise `ValueError("No asker ID provided")`
- [x] Log the call to stderr: `logger.info("get_my_expense_claims called by %s", asker_id)`

**Why:** The asker must come from `_meta`, never from arguments. The error must contain "asker" for the test.

---

### Step 5: Read the CSV file
- [x] Import `csv` module at the top
- [x] Open `data/expense_claims.csv` relative to the project root
- [x] Use `csv.DictReader` to parse it
- [x] Read all rows into a list of dictionaries

**Why:** DictReader gives us each row as a dictionary with column names as keys, matching the JSON format we need.

---

### Step 6: Filter claims by employee ID
- [x] Filter the list to keep only rows where `claim["employee_id"] == asker_id`
- [x] Store the filtered list

**Why:** This enforces that an employee sees only their own claims. Unknown employees get an empty list automatically.

---

### Step 7: Sort claims by expense_date descending
- [x] Sort the filtered list by the `expense_date` field in reverse order
- [x] Use `sorted(claims, key=lambda c: c["expense_date"], reverse=True)`

**Why:** The requirement is newest first. Sorting by the date string works because YYYY-MM-DD sorts correctly as text.

---

### Step 8: Convert integer fields
- [x] For each claim in the sorted list, convert `amount` from string to int
- [x] Keep all other fields as strings from the CSV

**Why:** The CSV has "650" as text, but the test expects 650 as a number for the amount field.

---

### Step 9: Return as JSON
- [x] Use `json.dumps(sorted_claims, ensure_ascii=False)` to convert to JSON string
- [x] Return the JSON string

**Why:** MCP tools return strings. The desk parses the JSON to get Python data.

---

### Step 10: Run all tests
- [x] Run `uv run pytest tests/test_module3a.py`
- [x] Run `uv run tools_check.py --as E017`
- [x] Run `uv run tools_check.py --as E012`
- [x] Run `uv run check.py`
- [x] Verify all pass and quote the real output

**Why:** The success criteria require all four to pass with real output shown.

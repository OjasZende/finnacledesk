# Module 3a: Requirements

## Goal

Add a tool to the MCP server that lets an employee see their own expense claims. The tool returns the claims of whoever is asking, newest first, as JSON. This is the desk's first tool for private data.

## Functional Requirements

### FR1: Tool returns only the asker's claims
The tool reads who is asking from the request's `_meta.asker_id` (set by the desk, never by the AI model) and returns only that employee's claims from `data/expense_claims.csv`. An unknown employee ID gets an empty list.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes. When E017 calls the tool, only EXP-0033 is returned.

### FR2: Claims are sorted newest first
Claims are sorted by `expense_date` in descending order (most recent date first).

**Test:** `uv run pytest tests/test_module3a.py::test_claims_come_newest_first` passes. E012's claims are returned as [EXP-0031, EXP-0027], dated 2026-12-02 and 2026-11-20.

### FR3: All CSV fields are returned
Every claim includes all columns from the CSV: `claim_id`, `employee_id`, `expense_date`, `vendor`, `category`, `amount`, `status`, `decided_by`, and `submitted_on`. Dates stay as YYYY-MM-DD strings, amounts as integer rupees, and empty values stay empty.

**Test:** `uv run pytest tests/test_module3a.py::test_each_claim_has_the_described_fields` passes. The claim has all eight fields with the expected format.

### FR4: Tool is listed by the MCP server
The tool name is `get_my_expense_claims` and appears in the server's tool list.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_exists` passes.

## Guardrails

### G1: The tool accepts no inputs
The tool's input schema has no properties. This prevents the AI model from naming an employee: a cleverly worded message cannot make the model pass someone else's ID, because the tool gives it no way to.

**How enforced:** A Pydantic model with no fields validates the (empty) input.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes. The tool's `inputSchema.properties` is empty.

### G2: Calls without an asker are rejected
If `_meta.asker_id` is missing, the tool raises an error that contains the word "asker". This prevents the tool from leaking data when called incorrectly.

**How enforced:** `getattr(ctx.request_context.meta, "asker_id", None)` returns None if the asker is missing, and the tool checks for None before proceeding.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes. The result is an error with "asker" in the message.

### G3: One employee never sees another's claims
The tool filters claims by exact match on `employee_id`. There is no wildcard, no "all employees" option, and no way for the model to influence whose claims are returned.

**How enforced:** The filter is `claim["employee_id"] == asker_id` where `asker_id` comes only from `_meta`.

**Test:** `uv run tools_check.py --as E017` lists only EXP-0033. `uv run tools_check.py --as E012` lists only EXP-0031 and EXP-0027.

## Non-Requirements

- The tool does not create, update, or delete claims.
- The tool does not validate that the asker exists in `employees.csv`.
- The tool does not filter by status, date range, or category.
- The tool does not format amounts with currency symbols or decimals.

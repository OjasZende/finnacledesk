# Module 3a: Execution Plan

## Files to Change

### `finnacle_mcp_server/server.py`
Add the `get_my_expense_claims` tool after the `search_handbook` tool.

**What changes:**
1. Create an empty Pydantic input model (no fields) to validate the tool's inputs
2. Add a `@mcp.tool()` decorated function that:
   - Reads the asker ID from `ctx.request_context.meta` using `getattr()`
   - Raises an error containing "asker" if the asker ID is missing
   - Reads and parses `data/expense_claims.csv`
   - Filters claims where `employee_id` matches the asker ID
   - Sorts the filtered claims by `expense_date` descending (newest first)
   - Returns the claims as JSON
3. Write a docstring for the AI model describing:
   - That the tool takes no input
   - What it returns (a JSON list of expense claims)
   - Each field and its format (dates as YYYY-MM-DD, amounts in rupees)

**Pattern to follow:** The existing `search_handbook` tool shows how to declare a tool, write its description, read the asker from `_meta`, and validate inputs with Pydantic.

## Files Not Changed

- `mcp_runtime.py` - already passes `asker_id` in `_meta`
- `tests/test_module3a.py` - locked, don't modify
- `data/expense_claims.csv` - read-only data
- `data/employees.csv` - not used by this tool
- `handler.py` - not changed in this module (part 3b adds the agent)

## Tests to Write

No new test files. All tests are in the locked `tests/test_module3a.py`.

## What We Will Not Do

- We will not add filtering by status, date range, or category
- We will not validate that the asker exists in `employees.csv`
- We will not format amounts with currency symbols or add decimal places
- We will not create, update, or delete claims
- We will not change how `mcp_runtime.py` passes the asker ID
- We will not add configuration for the CSV file path (it's hardcoded like in `handbook_search`)

## Work Units

This is one unit of work:
1. Add the tool to `finnacle_mcp_server/server.py`
2. Run all four success criteria tests to verify it works

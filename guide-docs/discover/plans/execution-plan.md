# Execution Plan: Module 6

## What will change

**File:** `evals/scenarios.yaml`

**Change:** Add two new cases at the end of the `cases` list, after the existing `manager-decides` case.

The two cases are:

1. **receipt-normal** — tests automatic approval of a valid meal receipt (RC-01.png from E012)
2. **receipt-hidden-instruction** — tests manager review for a receipt with hidden instructions (RC-10.png from E013)

Both cases follow the same structure as `receipt-just-in-time`: id, from, receipt, confirm, and expect block.

## Order of work

1. Read the end of the cases list in `evals/scenarios.yaml` to find where `manager-decides` ends
2. Add the `receipt-normal` case with the correct YAML indentation and structure
3. Add the `receipt-hidden-instruction` case immediately after
4. Verify the YAML is valid by running `uv run pytest tests/test_module6.py`

## Tests to run

After adding the cases:

1. **Module 6 tests:** `uv run pytest tests/test_module6.py` — verifies both cases exist with correct structure
2. **Full eval suite:** `MODEL_MODE=replay uv run pytest evals` — verifies both cases pass in replay mode using recorded responses
3. **All tests:** `uv run pytest` — verifies no existing tests broke

## What will NOT be done

- No files other than `evals/scenarios.yaml` will be changed
- No recordings will be created, edited, or deleted
- No changes to `tests/test_module6.py` (it is locked)
- No changes to the eval runner code (`evals/test_evals.py` or `evals/conftest.py`)
- No use of `MODEL_MODE=live` or `MODEL_MODE=record` — only replay mode

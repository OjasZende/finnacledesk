# Execution Plan - Module 1

## Files to Change

### 1. `gemini_client.py`
**What changes:** Fill the body of `call_gemini(message_text, system_instruction)` function (currently raises `NotImplementedError`).

**Why:** This is the only deliverable for Module 1. The function signature, imports, `@traceable` decorator, and error class are already given and correct.

**What stays the same:** Everything else in the file - imports, `MODEL_NAME`, `GeminiAPIError` class definition, `@traceable` decorator line, function signature and docstring.

## Implementation Order

1. **Add retry decorator to `call_gemini()`:** Apply tenacity's `@retry` with `stop_after_attempt(3)` and `wait_exponential(multiplier=1, min=1, max=4)` above the `@traceable` line.

2. **Implement the function body:**
   - Start timing with `time.time()`
   - Create Gemini client with `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
   - Call `client.models.generate_content()` with model, contents, and config
   - Extract text from response (or "" if none)
   - Read token counts from `response.usage_metadata`
   - Calculate duration
   - Return dict with reply, usage_metadata, and duration

3. **Wrap with error handling:** After all retry attempts fail, catch the exception and raise `GeminiAPIError` with a brief message.

## Tests to Run

1. **Unit tests:** `uv run pytest tests/test_module1.py` - All 6 tests in the locked test file must pass (the 7th test marked `@pytest.mark.live` will be skipped without `RUN_LIVE=1`).

2. **CLI test:** `uv run ask.py "What is FinnacleDesk?" --as E012` - Must print a JSON response with a reply and usage showing real token counts > 0.

3. **Full system check:** `uv run check.py` - All 7 checks must pass, including "Gemini API" and "Handler Function" checks that exercise the new code.

4. **Chat page route test:** Test POST to `http://127.0.0.1:8000/api/chat` with a test message to verify end-to-end flow through the handler.

## What We Will Not Do

- **No changes to other files:** `handler.py`, `main.py`, `ask.py`, `check.py`, `ui/` files, and `tests/test_module1.py` are given and must remain unchanged.

- **No new test files yet:** While we could add extra tests, we'll only do that if needed during development. The locked tests define the contract.

- **No library updates:** `pyproject.toml` dependencies stay as-is per the rules.

- **No configuration files:** The `.env` file exists and contains the keys. We won't modify it.

- **No logging additions:** The module already has logging configured. We won't add logs that might expose the API key.

- **No conversation history handling:** Module 1 is single-turn only. History support comes in Module 3.

- **No image support:** Only text messages are handled in Module 1.

## Work Estimation

This is one small unit of work: filling one function body in one file. Expected time: implement in one turn, test in the same turn, fix any issues immediately.

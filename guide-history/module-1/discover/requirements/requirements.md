# Requirements - Module 1: The Gemini Call

## Goal
Implement `call_gemini(message_text, system_instruction)` in `gemini_client.py` to send employee questions to Google's Gemini API and return the answer with accurate token counts for cost tracking in LangSmith.

## Functional Requirements

### FR1: Send question to Gemini and return answer
The function must call Gemini's API using `genai.Client(api_key=os.getenv("GEMINI_API_KEY"))` and `client.models.generate_content()` with the specified model, message text as contents, and system instruction in a `GenerateContentConfig`. It must return a dict containing the reply text (or "" if none), usage metadata with token counts, and the call duration in seconds.

**How tested:** `test_it_returns_the_answer()` verifies the reply is returned; `test_it_sends_the_question_and_the_instruction()` verifies the correct API parameters are used.

### FR2: Read and report real token counts
The function must read token counts from the response's `usage_metadata` fields (`prompt_token_count`, `candidates_token_count`, `total_token_count`) and map them to `input_tokens`, `output_tokens`, and `total_tokens` in the returned dict. Never estimate or invent these numbers: LangSmith's cost calculation depends on them.

**How tested:** `test_it_returns_the_real_token_counts()` verifies the exact token values match the response; `uv run ask.py` will show non-zero token counts in the usage output.

### FR3: Retry on failure with exponential backoff
If a call fails for any reason (network error, 503 overloaded, timeout), retry up to 3 attempts total with exponential backoff (`wait_exponential(multiplier=1, min=1, max=4)`). This gives wait times of: attempt 1 immediate, attempt 2 after ~1s, attempt 3 after ~2s. After 3 failures, raise `GeminiAPIError` with a short message.

**How tested:** `test_a_failure_is_retried()` verifies a single failure triggers a retry; `test_it_gives_up_after_three_attempts()` verifies exactly 3 attempts are made before raising the error.

### FR4: Measure total duration including retries
The `duration` field must report the total wall-clock time for the entire operation, including all retry attempts and wait times. This reflects the actual time the employee waited.

**How tested:** `test_it_reports_how_long_the_call_took()` verifies duration is a non-negative number; manual testing with `uv run ask.py` will show realistic durations.

## Guardrails

### GR1: API key security
The API key must only be read from the environment variable `GEMINI_API_KEY` loaded from `.env`. The key must never be printed to logs, written to any file, or included in error messages.

**How enforced:** Code uses `os.getenv("GEMINI_API_KEY")` only. No print, log, or write statements involve the key. The finish checklist includes a key check on staged files: `git diff --cached --name-only | xargs grep -lsE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_"` must find nothing.

### GR2: Preserve given code structure
The imports, `MODEL_NAME`, `GeminiAPIError` class, and `@traceable` decorator line above `call_gemini()` must remain unchanged. Library versions in `pyproject.toml` must not change. Only the function body is modified.

**How enforced:** Code review during execution plan and code generation will verify no changes to given elements. The test file `tests/test_module1.py` is locked and unchanged.

### GR3: Handle all errors gracefully
All exceptions during API calls must be caught by the retry logic. After 3 failed attempts, a `GeminiAPIError` is raised with a user-friendly message (no stack traces or technical details), which `handler.py` converts to a polite reply for employees.

**How enforced:** Tenacity's retry decorator wraps all exception types. The final `GeminiAPIError` message is brief. Manual testing with `uv run check.py` will verify error handling through the full stack.

## Success Criteria

1. **All tests pass:** `uv run pytest tests/test_module1.py` shows all 6 tests passed (live test skipped).
2. **CLI works with real API:** `uv run ask.py "What is FinnacleDesk?" --as E012` returns a reply with real token counts > 0 in the usage section.
3. **Full system check passes:** `uv run check.py` shows PASS for all 7 checks, including the Gemini API check and handler function check.

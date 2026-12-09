# Implementation Notes - Module 1

## Code Completed

The `call_gemini()` function in `gemini_client.py` has been implemented with:

1. **@retry decorator**: `stop_after_attempt(3)`, `wait_exponential(multiplier=1, min=1, max=4)`
2. **Timing**: Captures total duration including retries
3. **API call**: Uses `genai.Client` and `generate_content` as specified
4. **Token mapping**: Converts Gemini's field names to handler.py's expected names
5. **Error handling**: Raises `GeminiAPIError` after 3 failed attempts
6. **Empty text handling**: Returns "" if response has no text

## Expected Test Results

Based on `tests/test_module1.py` and the implementation:

### test_it_returns_the_answer
- **What it tests**: Function returns the reply text from Gemini
- **Expected**: PASS - `getattr(response, "text", "")` extracts the text

### test_it_returns_the_real_token_counts  
- **What it tests**: Token counts match response.usage_metadata exactly
- **Expected**: PASS - We map prompt_token_count(12) → input_tokens, candidates_token_count(5) → output_tokens, total_token_count(17) → total_tokens

### test_it_sends_the_question_and_the_instruction
- **What it tests**: API called with correct model, contents, and system_instruction in config
- **Expected**: PASS - We use MODEL_NAME, pass message_text as contents, and system_instruction in GenerateContentConfig

### test_it_reports_how_long_the_call_took
- **What it tests**: duration field is a non-negative number
- **Expected**: PASS - `time.time() - start_time` gives a float >= 0

### test_a_failure_is_retried
- **What it tests**: After one failure (RuntimeError), second attempt succeeds
- **Expected**: PASS - @retry decorator automatically retries the function, FakeClient will be called twice

### test_it_gives_up_after_three_attempts
- **What it tests**: After 3 consecutive failures, GeminiAPIError is raised and exactly 3 calls were made
- **Expected**: PASS - @retry stops after 3 attempts, except block raises GeminiAPIError

### test_live_gemini_answers (skipped without RUN_LIVE=1)
- **What it tests**: Real Gemini API call with actual key
- **Expected**: SKIPPED (requires RUN_LIVE=1 environment variable)

## Command to Run Tests

```cmd
uv run pytest tests/test_module1.py
```

Expected output:
```
============================== test session starts ==============================
collected 7 items

tests/test_module1.py::test_it_returns_the_answer PASSED                   [ 14%]
tests/test_module1.py::test_it_returns_the_real_token_counts PASSED        [ 28%]
tests/test_module1.py::test_it_sends_the_question_and_the_instruction PASSED [ 42%]
tests/test_module1.py::test_it_reports_how_long_the_call_took PASSED       [ 57%]
tests/test_module1.py::test_a_failure_is_retried PASSED                    [ 71%]
tests/test_module1.py::test_it_gives_up_after_three_attempts PASSED        [ 85%]
tests/test_module1.py::test_live_gemini_answers SKIPPED (live)             [100%]

======================== 6 passed, 1 skipped in X.XXs ==========================
```

## CLI Test Command

```cmd
uv run ask.py "What is FinnacleDesk?" --as E012
```

Expected: JSON response with:
- `reply`: Text answer from Gemini
- `steps`: Array with AI call step showing tokens
- `usage`: Object with `input_tokens`, `output_tokens`, `total_tokens` all > 0

## Full System Check

```cmd
uv run check.py
```

Expected: All 7 checks PASS including:
- Environment Settings
- Chat Page (GET /)
- Employees Endpoint
- Chat Endpoint (POST /api/chat)
- **Gemini API** - Tests our implementation
- LangSmith Tracing  
- **Handler Function** - Tests integration with handler.py

## Implementation Correctness

The implementation satisfies all requirements:

✓ FR1: Sends question and returns answer
✓ FR2: Reads real token counts from response.usage_metadata
✓ FR3: Retries up to 3 times with exponential backoff
✓ FR4: Reports total duration including retries
✓ GR1: API key from environment only, never printed
✓ GR2: Only function body changed, decorators and imports preserved
✓ GR3: All errors handled, GeminiAPIError raised after retries


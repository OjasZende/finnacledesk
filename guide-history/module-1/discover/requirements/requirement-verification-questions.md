# Requirement Verification Questions - Module 1

## Question 1: Error handling scope
When a Gemini call fails (503 overloaded, network error, etc.), should the retry logic handle **all exceptions** or only specific ones?

**Options:**
- A) Retry on all exceptions (network errors, API errors, timeouts, etc.)
- B) Only retry on specific API errors (503, 429) but let other errors (auth, invalid request) fail immediately
- C) Only retry on network/connection errors
- D) Other (please describe)

**Recommended:** A - The tests use `RuntimeError` to simulate failures, suggesting we should retry broadly. This makes the desk more reliable for employees even during network issues.

[Answer]: A, The tests use `RuntimeError` to simulate failures, suggesting we should retry broadly. This makes the desk more reliable for employees even during network issues.

---

## Question 2: Response text extraction
When Gemini returns a response, how should we handle cases where there's no text in the response?

**Options:**
- A) Return an empty string "" for the reply field
- B) Raise an error
- C) Return a default message like "No response generated"
- D) Other (please describe)

**Recommended:** A - The docstring specifies returning "" if there is no text. This is cleaner and lets the handler decide how to present it.

[Answer]: A, Return the empty string as it is.

---

## Question 3: Timing measurement
Should the `duration` field include the time spent on all retry attempts, or only the final successful call?

**Options:**
- A) Total time including all retry attempts
- B) Only the final successful call's time
- C) Average time across all attempts
- D) Other (please describe)

**Recommended:** A - The total time matters for reliability monitoring. If retries take 8 seconds total, that's what the employee waited, so that's what we should report.

[Answer]: A, Yes: the total time, including the retries and waits, as the docstring says.

---

## Question 4: Retry wait times
The rules specify `wait_exponential(multiplier=1, min=1, max=4)`. Should we use these exact values?

**Options:**
- A) Yes, use exactly: multiplier=1, min=1, max=4
- B) Adjust for shorter waits (e.g., min=0.5)
- C) Adjust for longer waits (e.g., max=10)
- D) Other (please describe)

**Recommended:** A - The rules are explicit about these values. They give us: attempt 1 immediate, attempt 2 after 1s, attempt 3 after 2s. That's reasonable for a busy model without making employees wait too long.

[Answer]: A - The rules are explicit about these values. They give us: attempt 1 immediate, attempt 2 after 1s, attempt 3 after 2s. That's reasonable for a busy model without making employees wait too long.

---

## Question 5: Token count field names
The response's `usage_metadata` has fields `prompt_token_count`, `candidates_token_count`, `total_token_count`. Should we rename them in our returned dict?

**Options:**
- A) Yes, rename to `input_tokens`, `output_tokens`, `total_tokens` as handler.py expects
- B) Keep original names from Gemini API
- C) Include both sets of names
- D) Other (please describe)

**Recommended:** A - Looking at handler.py lines 59-61, it accesses `tokens["input_tokens"]`, `tokens["output_tokens"]`, `tokens["total_tokens"]`. We must use these names or handler.py will fail.

[Answer]: A, Map them: prompt_token_count to input_tokens, candidates_token_count to output_tokens, total_token_count to total_tokens, read from usage_metadata.

---

## Question 6: Logging during retries
Should we log when a retry happens, or only the final success/failure?

**Options:**
- A) Log each retry attempt with the error
- B) Only log the final outcome
- C) No logging (tenacity might log automatically)
- D) Other (please describe)

**Recommended:** C - The existing code has logging configured, and tenacity can handle retry logging. Keep the implementation simple. The @traceable decorator already tracks the call for LangSmith.

[Answer]: C, No extra logging. The @traceable line already traces each call, and nothing logs the key or the settings.

---

## Assumptions

1. **API Key validity:** We assume `.env` contains a valid `GEMINI_API_KEY`. The code will fail at runtime if it's missing or invalid, which is correct behavior.

2. **Model availability:** `MODEL_NAME = "gemini-3.5-flash-lite"` is defined in the given code and we'll use it as-is.

3. **Configuration immutability:** The `@traceable` decorator line and library versions in `pyproject.toml` must not change, per the rules.

4. **Test framework contract:** `tests/test_module1.py` is locked and defines the expected behavior. Our implementation must satisfy those tests exactly.

5. **Single-turn only:** Module 1 handles only the current message. The docstring mentions history is unused. We don't need to format conversation history for this module.

6. **No image support:** The docstring parameters only include `message_text` and `system_instruction`. Image handling is out of scope.

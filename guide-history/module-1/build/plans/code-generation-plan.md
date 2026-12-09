# Code Generation Plan - Module 1

## Implementation Steps

### Step 1: Add the retry decorator
- [ ] Add `@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))` above the existing `@traceable` line
- [ ] The decorator order will be: `@retry` (outermost), then `@traceable`, then the function definition
- [ ] This handles retries automatically for any exception raised during the function execution

### Step 2: Implement timing measurement
- [ ] At the start of the function body, capture start time with `start_time = time.time()`
- [ ] At the end, before returning, calculate `duration = time.time() - start_time`
- [ ] This captures the total wall-clock time including all retries and waits

### Step 3: Create Gemini client and call API
- [ ] Create the client: `client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))`
- [ ] Create the config: `config = types.GenerateContentConfig(system_instruction=system_instruction)`
- [ ] Call the API: `response = client.models.generate_content(model=MODEL_NAME, contents=message_text, config=config)`
- [ ] Store this in a try-except block to handle the final retry failure

### Step 4: Extract reply text from response
- [ ] Check if response has text: use `getattr(response, "text", "")` to safely get the text or empty string
- [ ] This handles cases where Gemini returns no text content

### Step 5: Extract and map token counts
- [ ] Get usage metadata from response: `usage = response.usage_metadata`
- [ ] Read the three token counts: `usage.prompt_token_count`, `usage.candidates_token_count`, `usage.total_token_count`
- [ ] Map them to the names handler.py expects: `{"input_tokens": prompt_token_count, "output_tokens": candidates_token_count, "total_tokens": total_token_count}`

### Step 6: Build and return the result dict
- [ ] Create the return dictionary with three keys: `reply`, `usage_metadata`, and `duration`
- [ ] The `usage_metadata` value is the dict from step 5
- [ ] Return this dict

### Step 7: Handle final retry failure
- [ ] Wrap the main logic in a try-except at the function level
- [ ] If tenacity exhausts all 3 retries, it will raise the last exception
- [ ] Catch any exception after retries and raise `GeminiAPIError("Unable to reach Gemini after 3 attempts")`
- [ ] Actually, tenacity handles this automatically, so the exception will bubble up and be caught by tenacity's retry logic
- [ ] On reflection: Put the whole implementation in the function body, and if an exception escapes after all retries, tenacity will raise it. We then need to catch that and convert to GeminiAPIError. Let me revise: wrap the core logic and let tenacity handle retries, but catch at the outer level to convert to GeminiAPIError.

**Revised Step 7:**
- [ ] The `@retry` decorator will automatically retry any exception up to 3 times
- [ ] If all retries fail, the original exception will be raised
- [ ] We don't need explicit exception handling because the test shows that after 3 attempts, the function should raise GeminiAPIError
- [ ] Actually, looking at the test again: it expects `GeminiAPIError` to be raised after 3 attempts. So we need to catch exceptions after retries fail and convert them to GeminiAPIError
- [ ] Wrap the entire implementation in try-except that catches any exception and raises `GeminiAPIError` with a brief message

**Final Step 7 approach:**
- [ ] Since `@retry` is the outermost decorator, when all retries are exhausted, tenacity will raise the last exception
- [ ] We need to catch this inside the function and convert it to `GeminiAPIError`
- [ ] Actually, we can use tenacity's `retry_error_callback` or just let the decorator handle it, then wrap the decorated function... No, simpler: wrap the main logic in try-except inside the function, and if anything fails even after retries, raise GeminiAPIError

**Clearest approach for Step 7:**
- [ ] Inside the function body, wrap the Gemini client creation and API call in a try-except
- [ ] In the except block, raise `GeminiAPIError("Unable to connect to Gemini after retries")`
- [ ] The @retry decorator will retry the entire function (including the try-except), so each attempt will try the API call
- [ ] After 3 failed attempts, the except block will execute on the final attempt and raise GeminiAPIError, which won't be retried because it's what we explicitly raise

## Code Structure

```python
@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=1, max=4))
@traceable(run_type="llm", name="gemini_call",
           metadata={"ls_provider": "google_genai", "ls_model_name": MODEL_NAME})
def call_gemini(message_text: str, system_instruction: str) -> dict:
    """...[existing docstring]..."""
    
    start_time = time.time()
    
    try:
        # Create client and call API
        client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
        config = types.GenerateContentConfig(system_instruction=system_instruction)
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=message_text,
            config=config
        )
        
        # Extract reply text
        reply_text = getattr(response, "text", "")
        
        # Extract and map token counts
        usage = response.usage_metadata
        usage_metadata = {
            "input_tokens": usage.prompt_token_count,
            "output_tokens": usage.candidates_token_count,
            "total_tokens": usage.total_token_count
        }
        
        # Calculate duration
        duration = time.time() - start_time
        
        # Return result
        return {
            "reply": reply_text,
            "usage_metadata": usage_metadata,
            "duration": duration
        }
        
    except Exception as e:
        # After all retries fail, raise GeminiAPIError
        raise GeminiAPIError(f"Failed to call Gemini: {str(e)}")
```

## Verification After Implementation

1. Run `uv run pytest tests/test_module1.py` - expect all 6 tests to pass
2. Run `uv run ask.py "What is FinnacleDesk?" --as E012` - expect JSON with reply and usage tokens > 0
3. Run `uv run check.py` - expect all 7 checks to pass
4. Test the chat endpoint with TestClient to verify end-to-end flow

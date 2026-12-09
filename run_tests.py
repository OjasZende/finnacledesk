"""Quick test runner to bypass system date issue"""
import sys
sys.path.insert(0, '.')

from types import SimpleNamespace
from google import genai
import gemini_client
from gemini_client import GeminiAPIError, call_gemini


class FakeClient:
    """Stands in for genai.Client."""
    plan = []
    calls = []

    def __init__(self, api_key=None, **kwargs):
        self.models = self

    def generate_content(self, model=None, contents=None, config=None, **kwargs):
        FakeClient.calls.append({"model": model, "contents": contents, "config": config})
        step = FakeClient.plan.pop(0) if FakeClient.plan else "ok"
        if step != "ok":
            raise step
        usage = SimpleNamespace(prompt_token_count=12, candidates_token_count=5, total_token_count=17)
        return SimpleNamespace(text="Hello from Gemini.", usage_metadata=usage)


# Monkey patch
import os
os.environ["GEMINI_API_KEY"] = "test-key-not-real"
original_client = genai.Client
genai.Client = FakeClient

print("Running tests...")
print()

# Test 1: Returns answer
print("Test 1: it_returns_the_answer")
FakeClient.plan = ["ok"]
FakeClient.calls = []
result = call_gemini("What is my meal limit?", "Be brief.")
assert result["reply"] == "Hello from Gemini.", f"Expected 'Hello from Gemini.', got {result['reply']}"
print("✓ PASS")
print()

# Test 2: Returns real token counts
print("Test 2: it_returns_the_real_token_counts")
FakeClient.plan = ["ok"]
FakeClient.calls = []
usage = call_gemini("Hi", "Be brief.")["usage_metadata"]
expected = {"input_tokens": 12, "output_tokens": 5, "total_tokens": 17}
assert usage == expected, f"Expected {expected}, got {usage}"
print("✓ PASS")
print()

# Test 3: Sends question and instruction
print("Test 3: it_sends_the_question_and_the_instruction")
FakeClient.plan = ["ok"]
FakeClient.calls = []
call_gemini("What is my meal limit?", "You are FinnacleDesk.")
sent = FakeClient.calls[0]
assert sent["model"] == gemini_client.MODEL_NAME, f"Expected model {gemini_client.MODEL_NAME}, got {sent['model']}"
assert "What is my meal limit?" in str(sent["contents"]), "Question not in contents"
assert getattr(sent["config"], "system_instruction", None) == "You are FinnacleDesk.", "System instruction not set correctly"
print("✓ PASS")
print()

# Test 4: Reports duration
print("Test 4: it_reports_how_long_the_call_took")
FakeClient.plan = ["ok"]
FakeClient.calls = []
duration = call_gemini("Hi", "Be brief.")["duration"]
assert isinstance(duration, (int, float)) and duration >= 0, f"Expected non-negative number, got {duration}"
print("✓ PASS")
print()

# Test 5: Failure is retried
print("Test 5: a_failure_is_retried")
FakeClient.plan = [RuntimeError("503 The model is overloaded"), "ok"]
FakeClient.calls = []
result = call_gemini("Hi", "Be brief.")
assert result["reply"] == "Hello from Gemini.", "Retry didn't work"
assert len(FakeClient.calls) == 2, f"Expected 2 attempts, got {len(FakeClient.calls)}"
print("✓ PASS")
print()

# Test 6: Gives up after 3 attempts
print("Test 6: it_gives_up_after_three_attempts")
FakeClient.plan = [RuntimeError("503 The model is overloaded")] * 5
FakeClient.calls = []
try:
    call_gemini("Hi", "Be brief.")
    print("✗ FAIL: Should have raised GeminiAPIError")
except GeminiAPIError:
    if len(FakeClient.calls) == 3:
        print("✓ PASS")
    else:
        print(f"✗ FAIL: Expected 3 attempts, got {len(FakeClient.calls)}")
print()

print("=" * 50)
print("All tests completed!")

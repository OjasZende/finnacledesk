# Execution Plan — Module 3b

## Files to Change

### 1. `guard.py`
**What:** Implement `refusal_for(text, asker_id)` to detect staff IDs in the message text.

**How:** Use regex `\b[Ee]\d{3,4}\b` to find all staff IDs (letter E plus 3-4 digits as whole words). Compare each found ID case-insensitively to `asker_id`. If any ID doesn't match the asker's, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`. Otherwise return `None`.

**Why this order:** The guard must work before the agent, and it's simpler (pure string matching, no async).

### 2. `agent.py`
**What:** Implement `answer(session, text, asker_id)` as a LangGraph StateGraph with model and tool steps.

**How:** 
- Define state schema with TypedDict: conversation (list), steps (list), ai_calls (int), tokens (dict), tool_results (list), reply (str).
- Create two node functions: `model_step(state)` calls `list_tools()` once, then `call_model()`, increments `ai_calls`, appends to steps and conversation, accumulates tokens. `tool_step(state)` calls each requested tool via `call_tool()`, appends results to tool_results and steps, appends tool_reply() to conversation.
- Build StateGraph with these nodes. Add conditional edge after model_step: if `ai_calls >= MAX_AI_CALLS` or model returned text, go to END; if model asked for tools, go to tool_step. Add edge from tool_step back to model_step.
- Set entry point to model_step, compile the graph, invoke it with initial state.
- Return the final state dict with keys expected by handler.py.

**Why this order:** The agent depends on understanding the guard's refusal format (though they don't directly interact), and it's the more complex piece.

## Tests to Write

No new test files needed. The locked tests in `tests/test_module3b.py` cover all requirements:
- Guard detection and refusal
- Guard allowing asker's own ID or no ID
- Agent loop with tool calls
- 4-call limit enforcement
- Steps in chronological order
- Token accumulation
- Integration through handler and chat route

## What We Will Not Do

- **Conversation memory across messages:** Each message is independent in this module.
- **Questions back to the user:** The agent answers with what it has or says it can't answer.
- **YAML allow-list of approved questions:** All questions go through (after the guard check).
- **Streaming responses:** The reply comes back complete.
- **Multiple tool calls in parallel:** The model requests tools, we call them sequentially, then return all results together.

These features are in the full production build that the facilitator demonstrates, but are not part of this learning module.


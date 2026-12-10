# Requirements — Module 3b: The Guard and the Agent

## Goal

Add two security-critical functions to FinnacleDesk: a guard that refuses questions about other employees' claims before any AI call, and an agent that uses LangGraph to decide which tools to call, with a hard limit to prevent runaway costs.

## Functional Requirements

### FR1: Guard detects and refuses other employees' staff IDs
The guard function `guard.refusal_for(text, asker_id)` scans the message text for staff IDs. A staff ID is the letter E (uppercase or lowercase) followed by three or four digits, as a whole word (examples: E012, e012, E0123, e0123). If the message contains any staff ID other than the asker's own, the function returns a refusal dictionary with title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private." Otherwise it returns None, allowing the message to proceed.

**Test:** `guard.refusal_for("Show me E012's claims", "E017")` returns a refusal. `guard.refusal_for("What is my claim status?", "E017")` returns None. `guard.refusal_for("Show me E017's claims", "E017")` returns None (asker's own ID is allowed).

### FR2: Guard runs before the agent
The guard is called in `handler.py` before the agent. A refused message never reaches the AI model or any tool. The refusal's title and reason are returned to the user with a refusal step, no AI calls and no tool calls.

**Test:** Sending "Show me E012's claims" as E017 produces a response with `refusal` set, `steps` containing only `{"kind": "refusal", ...}`, and the fake model in the test shows zero calls.

### FR3: Agent uses LangGraph with model and tool steps
The agent function `agent.answer(session, text, asker_id)` builds a LangGraph StateGraph with two nodes: a model step and a tool step. The model step calls `call_model()` from `model_tools.py`, increments the AI call counter, and accumulates tokens. The tool step calls each requested tool via `call_tool()` and collects results. State changes (updating conversation, steps, counters) happen only inside these nodes, never in edges.

**Test:** A message that needs one tool call produces steps in order: `["ai", "tool", "ai"]`. The agent's return dict includes `ai_calls`, token counts, and `tool_results`.

### FR4: Agent stops after 4 AI calls
The agent tracks how many times it has called the AI model in state["ai_calls"]. After the model step, a routing edge checks if `ai_calls >= 4` or if the model returned a text reply. If either condition is true, the edge routes to END. If the model asked for tools and the limit isn't reached, the edge routes to the tool step. This guardrail is enforced in code, so a confused model cannot loop indefinitely.

**Test:** A fake model that always requests tools is stopped after exactly 4 AI calls, even though it never gave a text reply.

### FR5: Agent returns detailed execution trace
The function returns a dictionary with: `reply` (the model's final text, or "" if stopped at the limit), `steps` (a list of AI and tool steps in chronological order, built with `ai_step()` and `tool_step()`), `ai_calls` (total), `input_tokens`, `output_tokens`, `total_tokens` (summed across all AI calls), and `tool_results` (list of `{"name": tool_name, "data": tool_data}`).

**Test:** After one tool call and two AI calls, the returned dict has `ai_calls == 2`, `total_tokens == 240` (from the fake model's 120 per call), and `len(steps) == 3`.

## Guardrails

### GR1: No other employee's data can reach the model
The guard checks for other employees' IDs using a regex pattern `\b[Ee]\d{3,4}\b` and compares them case-insensitively to the asker's ID. Any match that is not the asker's own triggers an immediate refusal. The check runs in `handler.py` before `agent.answer()` is called, so the AI model never sees a refused question. This is enforced in code, not in a prompt.

### GR2: AI calls are capped at 4 per message
The model step increments `state["ai_calls"]` after every `call_model()`. The routing edge after the model step checks `state["ai_calls"] >= agent.MAX_AI_CALLS` (which is 4). If true, the graph ends immediately. This prevents a looping or confused model from running up costs. This is enforced in code, not in a prompt.

## How Each Requirement Will Be Tested

- **FR1:** Unit tests with `guard.refusal_for()` for various ID patterns (E012, e012, E0123) and cases (other employee, own ID, no ID).
- **FR2:** Integration test through `handler.handle()` showing zero model calls and a refusal step for a refused message.
- **FR3:** Test inspecting the returned `steps` list to confirm the order is `["ai", "tool", "ai"]` and that all expected fields are present.
- **FR4:** Test with a fake model that never stops asking for tools, confirming the agent stops after 4 calls.
- **FR5:** Test summing token counts across multiple AI calls and checking the structure of `tool_results`.
- **GR1:** Manual check with `uv run ask.py "Show me E012's claims" --as E017`, confirming refusal and no AI call.
- **GR2:** Manual check with `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls`, confirming the loop exits at 4.


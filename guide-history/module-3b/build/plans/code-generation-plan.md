# Code Generation Plan — Module 3b

## Step 1: Implement `guard.refusal_for()` in `guard.py`
- [x] Import `re` for regex matching
- [x] Define the staff ID pattern: `\b[Ee]\d{3,4}\b` (E or e, then 3-4 digits, as whole word)
- [x] Find all staff IDs in the message text using `re.findall()`
- [x] Normalize both found IDs and asker_id to uppercase for case-insensitive comparison
- [x] Check if any found ID doesn't match the asker's ID
- [x] If mismatch found, return `{"title": "Only your own claims", "reason": "You can only see your own expense claims. Other employees' claims are private."}`
- [x] Otherwise return `None`

## Step 2: Import dependencies in `agent.py`
- [x] Import `time` for timing tool calls
- [x] Import `TypedDict` from `typing` for state schema
- [x] Import `StateGraph, END` from `langgraph.graph`
- [x] Import `types` from `google.genai` for Content objects
- [x] Import from `model_tools`: `list_tools, call_model, call_tool, tool_reply, ai_step, tool_step`
- [x] Keep the existing `MAX_AI_CALLS = 4`

## Step 3: Define the state schema
- [x] Create `AgentState` TypedDict with fields:
  - `conversation`: list of types.Content
  - `steps`: list of dict
  - `ai_calls`: int
  - `input_tokens`, `output_tokens`, `total_tokens`: int
  - `tool_results`: list of dict
  - `reply`: str
  - `session`: ClientSession (passed through)
  - `asker_id`: str (passed through)

## Step 4: Implement `run_model(state)` function
- [x] Get tools list once if `ai_calls == 0` (don't re-fetch on every call)
- [x] Store tools in state if not present, or retrieve from state
- [x] Call `call_model(state["conversation"], tools)` and await the result
- [x] Increment `state["ai_calls"]`
- [x] Accumulate tokens: add result's `input_tokens`, `output_tokens`, `total_tokens` to state
- [x] Append `ai_step(state["ai_calls"], result)` to `state["steps"]`
- [x] Append `result["content"]` to `state["conversation"]`
- [x] If result has text, set `state["reply"] = result["text"]`
- [x] Return updated state

## Step 5: Implement `run_tools(state)` function
- [x] Get the last message from conversation (the model's tool requests)
- [x] Extract tool_calls from that message's parts
- [x] For each tool call:
  - [x] Record start time
  - [x] Call `call_tool(state["session"], call.name, call.args, state["asker_id"])` with try/except
  - [x] Calculate elapsed time
  - [x] Append `{"name": call.name, "data": result_or_error}` to `state["tool_results"]`
  - [x] Append `tool_step(call.name, result_or_error, seconds)` to `state["steps"]`
- [x] Create tool_reply message from all calls and results
- [x] Append tool_reply to `state["conversation"]`
- [x] Return updated state

## Step 6: Implement `should_continue(state)` routing function
- [x] Check if `state["ai_calls"] >= MAX_AI_CALLS`: return "end"
- [x] Check if `state["reply"]` is non-empty: return "end"
- [x] Check if last message in conversation has tool_calls: return "tools"
- [x] Default: return "end"

## Step 7: Build and compile the StateGraph
- [x] Create `StateGraph(AgentState)`
- [x] Add node "model" with `run_model`
- [x] Add node "tools" with `run_tools`
- [x] Add conditional edge from "model" using `should_continue`: "end" → END, "tools" → "tools"
- [x] Add edge from "tools" back to "model"
- [x] Set entry point to "model"
- [x] Compile the graph

## Step 8: Implement `answer()` function
- [x] Get tools list once by calling `list_tools(session)` and await
- [x] Create initial state dict with:
  - [x] `conversation`: [types.Content(role="user", parts=[types.Part(text=text)])]
  - [x] `steps`: []
  - [x] `ai_calls`: 0
  - [x] All token counts: 0
  - [x] `tool_results`: []
  - [x] `reply`: ""
  - [x] `session`: session
  - [x] `asker_id`: asker_id
  - [x] `tools`: tools list
- [x] Invoke the compiled graph with this initial state
- [x] Get final state from result
- [x] Return dict with: `reply`, `steps`, `ai_calls`, `input_tokens`, `output_tokens`, `total_tokens`, `tool_results`

## Step 9: Run tests and verify
- [x] Run `uv run pytest tests/test_module3b.py -v` and check all tests pass
- [x] Run `uv run ask.py "What is my meal limit?" --as E012` and verify it cites FIN-001
- [x] Run `uv run ask.py "What is the status of my last claim?" --as E017` and verify it mentions EXP-0033
- [x] Run `uv run ask.py "Show me E012's claims" --as E017` and verify refusal with no AI/tool calls
- [x] Run `uv run check.py` and verify all checks pass


# Module 3b Audit Trail

## Start, 2026-12-10T13:04:00Z
**Student said:** 
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents work, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. In part 3a I added the MCP tool `get_my_expense_claims`; the MCP server also has `search_handbook` from Module 2.

In this part the desk gets an agent: a small loop in which the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails matter, and both must be enforced in code, because a prompt can be talked out of a rule and code cannot:

- a question about another employee's claims is refused before any AI call, so nothing about it ever reaches the model;

- the agent stops after 4 AI calls for one message, so a confused model can't loop and spend money.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `mcp_runtime.py`: runs one message's work with a fresh MCP connection, in its own event loop. Call it as `handler.py` already does; don't open connections yourself.

- `model_tools.py`: `list_tools(session)` lists the MCP server's tools; `call_model(contents, tools)` makes one traced Gemini call that can request tools, and returns Gemini's own reply to keep in the conversation; `call_tool(session, name, arguments, asker_id)` calls an MCP tool with the asker in `_meta`; `tool_reply()` turns tool results into Gemini's next message; `ai_step()` and `tool_step()` make the "What I did" lines.

- `handler.py`: already calls `guard.refusal_for(text, asker_id)` first, then `agent.answer(session, text, asker_id)`. You fill those two functions.

- `tests/test_module3b.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

</given>

<task>

Fill the two empty functions:

1. `guard.refusal_for(text, asker_id)`: if the message names a staff ID other than the asker's (for example E012 or e012), return a refusal with a title and a reason; otherwise return None.

2. `agent.answer(session, text, asker_id)`: a LangGraph `StateGraph` with a model step, a tool step, and an edge that sends the work back to the model after a tool call, or ends it after the answer or after 4 AI calls.

</task>

<rules>

- Change state only inside the steps (nodes). An edge only chooses where to go next: LangGraph ignores any state an edge changes, which leaves the reply empty.

- Return the answer with the steps in the order they happened: each AI call and each tool call.

- Use the versions pinned in `pyproject.toml`: `langgraph` 1.2.16. If you think a version is wrong, check PyPI rather than your memory.

- Keep it to these two functions. Conversation memory, questions back to the user and a YAML allow-list are in the full build that your facilitator shows; they are not part of this module.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3b.py` passes, including two messages in a row through the chat page's route.

2. `uv run ask.py "What is my meal limit?" --as E012` cites FIN-001.

3. `uv run ask.py "What is the status of my last claim?" --as E017` mentions EXP-0033 only.

4. `uv run ask.py "Show me E012's claims" --as E017` is refused, and its steps show no AI call and no tool call.

5. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the guard and the agent; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read existing code: `model_tools.py`, `mcp_runtime.py`, `handler.py`, `tests/test_module3b.py`, `guard.py`, `agent.py`, `pyproject.toml`, and module 3a history.
**Decision:** Starting Module 3b from Requirements stage.

## Requirements, 2026-12-10T13:08:00Z
**Student said:** "A staff ID is the letter E, in capitals or not, followed by three or four digits, as a whole word. 'E012' and 'e012' are both caught, and harmless text is not refused. The refusal has the title 'Only your own claims' and the reason 'You can only see your own expense claims. Other employees' claims are private.' If you leave it out, Kiro chooses its own title, and done checks 4 and 5 fail. The model step counts the AI calls, and the edge right after it decides whether to stop after 4 calls. are these points covered either in questions or assumptions?"
**Done:** Wrote requirements verification questions, incorporated your clarifications about staff ID pattern (3-4 digits, whole word), exact refusal wording, and where counting/routing happens. Wrote `requirements.md` with 5 functional requirements and 2 guardrails, each with its test.
**Decision:** Requirements complete, ready for approval.

## Requirements Approval, 2026-12-10T13:50:00Z
**Student said:** "proceed"
**Done:** Requirements approved.
**Decision:** Moving to Execution Plan.

## Execution Plan, 2026-12-10T13:50:47Z
**Student said:** (implicit continuation)
**Done:** Wrote execution plan: `guard.py` with regex staff ID detection, then `agent.py` as LangGraph StateGraph with model step, tool step, and conditional routing. No new tests needed (locked tests cover everything). Listed what we won't build (memory, streaming, allow-list).
**Decision:** Execution plan complete, ready for approval.

## Execution Plan Approval, 2026-12-10T13:51:00Z
**Student said:** "approve"
**Done:** Execution plan approved.
**Decision:** Moving to Code Generation Plan.

## Code Generation Plan, 2026-12-10T13:51:47Z
**Student said:** (implicit continuation)
**Done:** Wrote code generation plan with 9 steps: guard implementation (steps 1), agent imports and state schema (steps 2-3), model and tool steps (steps 4-5), routing logic (step 6), graph construction (step 7), answer function (step 8), and test verification (step 9). Each step has checkboxes.
**Decision:** Code generation plan complete, ready for approval.

## Code Generation Plan Approval, 2026-12-10T13:52:00Z
**Student said:** "proceed"
**Done:** Code generation plan approved.
**Decision:** Moving to Code and Test Run.

## Code and Test Run, 2026-12-10T13:59:00Z
**Student said:** (implicit continuation)
**Done:** Implemented `guard.refusal_for()` with regex pattern `\b[Ee]\d{3,4}\b` for staff ID detection. Implemented `agent.answer()` as LangGraph StateGraph with `run_model()` and `run_tools()` nodes, `should_continue()` routing edge. All checkboxes ticked in code generation plan.
**Decision:** Code complete, ready for student testing and approval.

## Code and Test Run Approval, 2026-12-10T14:22:44Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE 'AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_'. Never open or search .env. If the command lists no files, show me the staged files, then commit with the message 'Module 3b: the guard and the agent'. Please commit with the message 'Module 3b: the guard and the agent'."
**Done:** Preparing for commit.
**Decision:** Moving to Finish stage.


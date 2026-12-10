# Requirements Verification Questions — Module 3b

Before writing the requirements document, I need clarity on a few design choices:

## Question 1: Staff ID detection pattern
When detecting another employee's staff ID in the guard, should we:

A. **Only match the exact format E### or e### where ### is any three digits** (e.g., E012, e017)  
B. Match E followed by any number of digits (e.g., E1, E12345)  
C. Match more flexible patterns like "employee 012" or "staff E012"  
D. Other (please describe)

**Recommended:** A — The existing data uses three-digit IDs, and a precise pattern reduces false positives.

[Answer]: Modified A — The letter E (capitals or not) followed by three OR four digits, as a whole word (e.g., E012, e012, E0123, e0123).A, The existing data uses three-digit IDs, and a precise pattern reduces false positives.

## Question 2: Case sensitivity in staff ID comparison
When checking if a mentioned ID matches the asker's own ID, should we:

A. **Treat E012 and e012 as the same (case-insensitive comparison)**  
B. Treat them as different (case-sensitive)  
C. Normalize to uppercase before comparison  
D. Other (please describe)

**Recommended:** A — People naturally type in different cases, and both should refer to the same employee.

[Answer]: A — Case-insensitive comparison.A, People naturally type in different cases, and both should refer to the same employee.

## Question 3: LangGraph state structure
For the agent's state dictionary, which fields should we track:

A. **conversation, steps, ai_calls, tokens (input/output/total), tool_results, reply**  
B. Only conversation and reply, computing the rest at the end  
C. Add a "turn" counter separate from ai_calls  
D. Other (please describe)

**Recommended:** A — The tests expect detailed tracking, and the state needs all these for the return value.

[Answer]: A — Track conversation, steps, ai_calls, tokens, tool_results, reply. The model step increments ai_calls.A, The conversation, the counters, the steps, the tool results and the reply. Everything answer() must return is built up step by step, so nothing is lost or out of order.

## Question 4: When to stop the agent
The agent should stop when:

A. **Either the model gives a text reply OR ai_calls reaches 4 (whichever comes first)**  
B. Only when the model gives a text reply, ignoring the limit  
C. After exactly 4 AI calls, even if the model hasn't answered  
D. Other (please describe)

**Recommended:** A — This protects against runaway costs while allowing normal conversations to end naturally.

[Answer]: A — Stop when the model gives a text reply OR ai_calls reaches 4. The edge after the model step checks this.A, Either the model gives a text reply OR ai_calls reaches 4 (whichever comes first)

## Question 5: Multiple staff IDs in one message
If a message mentions multiple other employees' IDs (e.g., "Compare E012 and E015"), should we:

A. **Refuse if any mentioned ID is not the asker's**  
B. Refuse only if all mentioned IDs are not the asker's  
C. Allow it and let the tool's security handle it  
D. Other (please describe)

**Recommended:** A — The guardrail is "refuse if another employee is named," so even one is enough.

[Answer]: A — Refuse if any mentioned ID is not the asker's.A, Refuse it if any staff ID in the message is not the asker's own.

## Question 6: Routing edge logic
After a tool step, the routing edge should:

A. **Always return to the model step (the model decides when to stop)**  
B. Check if we have an answer and end immediately  
C. Count steps and end if the limit is reached  
D. Other (please describe)

**Recommended:** A — The model step is where we check limits and decide to end, keeping edge logic simple.

[Answer]: Modified A — After tool step, always go back to model. After model step, the edge checks ai_calls and whether we have a reply to decide END or continue. A, The model step counts the AI calls in the state. The edge runs right after the model step and only reads that count: go to the tool step if the model asked for tools and fewer than 4 calls have been made, otherwise end. After the tool step, always go back to the model.

## Assumptions

I'm assuming:

1. The asker_id passed to `guard.refusal_for()` is always uppercase (e.g., E017) based on the test data.
2. The `session` passed to `agent.answer()` is an already-initialized MCP ClientSession.
3. Tool errors should be passed back to the model as error responses, not raise exceptions that break the loop.
4. The "steps" list should append in chronological order: AI call 1, tool calls from that, AI call 2, etc.
5. A refused message returns immediately with no agent invocation (this is already handled in `handler.py`).
6. The refusal has exact wording: title "Only your own claims" and reason "You can only see your own expense claims. Other employees' claims are private."


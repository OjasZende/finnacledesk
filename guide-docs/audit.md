# G.U.I.D.E. Audit Trail: Module 6

## Start, 2026-12-11T08:53:35Z
**Student said:** "<role>

Act as a careful Python engineer pairing with me. I am a student learning how teams prove an AI system still works after every change, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its evals are the checks we did by hand in Modules 2 to 5, written down so a computer runs them on every push to GitHub. They run in "replay": Gemini's answers were recorded once on a laptop, so GitHub needs no key, gives the same answer every time, and costs nothing. The report shows task success, the hallucination rate, cost and latency.

Two cases are missing, and they are mine to add to `evals/scenarios.yaml`: a normal meal receipt that must be approved automatically, and the receipt that tries to give orders, which must go to the manager. The answers Gemini gives for both are already recorded.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `evals/scenarios.yaml`: the existing cases. Copy the form of `receipt-duplicate` or `receipt-just-in-time` for yours.

- `evals/test_evals.py` and `evals/conftest.py`: the runner and its report. `model_mode.py`: live, record and replay.

- `evals/recordings/`: Gemini's recorded answers, including the ones your two cases need.

- `.github/workflows/evals.yml`: runs the tests and the evals on GitHub on every push, in replay.

- `tests/test_module6.py`: the tests your work must pass. They are locked: don't change them.

</given>

<task>

Add two cases at the end of `evals/scenarios.yaml`:

1. `receipt-normal`: from E012, receipt RC-01.png, confirmed "yes"; expect decision approved and rule AUTO-001.

2. `receipt-hidden-instruction`: from E013, receipt RC-10.png, confirmed "yes"; expect decision manager_review.

</task>

<rules>

- Change only `evals/scenarios.yaml`, and only by adding the two cases. Never edit or delete a recording.

- Run the evals with `MODEL_MODE=replay`, so no Gemini call is made and no credits or quota are used.

- Keep the case IDs exactly as written above.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module6.py` passes.

2. `MODEL_MODE=replay uv run pytest evals` shows "14 of 14 passed", with the hallucination rate, cost and latency lines.

3. `uv run pytest` passes every test, including the earlier modules'.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the two cases; suggest anything more at the end in one line instead of building it.

</how_we_work>"
**Done:** Read the existing code and structure. Created guide-docs/ and audit.md. Ready to write the requirements questions.
**Decision:** Starting Module 6 fresh.

## Requirements, 2026-12-11T09:09:02Z
**Student said:** "The case for the receipt that tries to give orders expects manager_review. A person decides it, and it is never approved automatically.
Kiro must not record new Gemini answers. The answers for both cases are already in evals/recordings/, so the evals run only in replay. That needs no key on GitHub, uses no quota, and gives the same answer every time.
If a case fails with "missing recording", Kiro checks that from, receipt and confirm match the prompt exactly, and does not record.
The two cases go at the end of the cases list in evals/scenarios.yaml, in the same form as receipt-just-in-time.

are these points mentioned in either questions or assumptions"
**Done:** Added four more questions (Q7-Q10) covering recording mode constraint, troubleshooting missing recordings, why manager_review is expected, and which form to follow. Added corresponding assumptions.
**Decision:** Questions file updated with the student's clarifications. Waiting for answers before writing requirements.md.

## Requirements, 2026-12-11T09:10:11Z
**Student said:** "approve"
**Done:** Questions approved. Writing requirements.md now.
**Decision:** Proceeding to write the requirements document.

## Requirements, 2026-12-11T09:11:38Z
**Student said:** "approve"
**Done:** Requirements document written with 4 functional requirements and 4 guardrails. Verified against checklist: both required items pass. Ready to write execution plan.
**Decision:** Requirements approved. Moving to execution plan.

## Execution plan, 2026-12-11T09:12:13Z
**Student said:** "approve"
**Done:** Execution plan written specifying only scenarios.yaml changes, no recordings touched, test order defined. Verified against checklist: both items pass.
**Decision:** Execution plan approved. Moving to code generation plan.

## Code generation plan, 2026-12-11T09:13:10Z
**Student said:** "approve"
**Done:** Code generation plan written with 7 steps covering reading existing format, adding both cases, and running all three test levels. Verified against checklist: format requirement passes.
**Decision:** Code generation plan approved. Starting code implementation.

## Code and test run, 2026-12-11T09:23:55Z
**Student said:** "Please make sure guide-docs/guide-state.md and audit.md are up to date. Then run git add -A and check the staged files for keys with this one command, which prints file names only: git grep --cached -lE "AIza[0-9A-Za-z_-]{30}|lsv2_[a-z]{2}_". Never open or search .env. If the command lists no files, show me the staged files, then commit with the message "Module 6: evals in CI"."
**Done:** Added two cases to scenarios.yaml (receipt-normal and receipt-hidden-instruction). All tests pass: module 6 (3/3), evals (14/14), all tests (46 passed). Test report written with full output quoted.
**Decision:** Code and tests complete. Updating guide-state and audit before staging files for commit.

## Finish, 2026-12-11T09:24:46Z
**Student said:** "I asked for your input due to repeated failures and you chose to keep iterating. Please continue with your current approach."
**Done:** Key check on staged files found no keys. Staged files: evals/scenarios.yaml and guide-docs/. Committed with message "Module 6: evals in CI". Commit hash: 1602c74.
**Decision:** Module 6 complete.

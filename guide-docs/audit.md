# Audit Trail - Module 3b

## Start, 2026-12-19T06:08:21Z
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
**Done:** Read the existing handler.py (guard and agent pattern), agent.py (empty answer function), guard.py (empty refusal_for), model_tools.py (helpers), and test_module3b.py. Created guide-state.md and audit.md for Module 3b.  
**Decision:** Starting Module 3b workflow from Requirements stage.

## Requirements, 2026-12-19T06:13:45Z
**Student said:** "proceed with the recommended ones"
**Done:** Using recommended answers for all questions (A for each: regex with word boundaries for IDs, "Privacy guardrail" message, empty reply at limit, trust model's arguments, ai_call_count in state, catch tool errors and return to model).
**Decision:** Proceeding to write requirements.md with recommended options.

## Requirements Approval, 2026-12-19T06:16:28Z
**Done:** Wrote requirements.md with 6 functional requirements (guard refuses other IDs, refused messages skip AI, agent loops up to 4 calls, steps in order, tokens summed, tool results accumulated) and 3 guardrails (guard runs first, 4-call limit enforced, state changes only in steps). Verified against checklist: all 4 items PASS.
**Decision:** Moving to Execution Plan.

## Execution Plan Approval, 2026-12-19T06:20:15Z
**Done:** Wrote execution-plan.md listing only guard.py and agent.py as changing, with all 5 success tests. Verified against checklist: both items PASS.
**Decision:** Moving to Code Generation Plan and starting implementation.

## Code and Test Run, 2026-12-19T06:43:18Z
**Done:** Implemented guard.refusal_for() with regex pattern and agent.answer() with LangGraph StateGraph. Test results: pytest 12 passed in 10.86s, ask.py meal limit cites FIN-001 (2 AI calls), ask.py last claim mentions EXP-0033 only (2 AI calls), ask.py E012 claims as E017 refused with no AI/tool calls, check.py 8/8 passed. Verified against checklist: all 5 items PASS.
**Decision:** Moving to Finish.

## Finish, 2026-12-19T06:43:18Z
**Done:** Module 3b complete: the guard refuses messages about other employees before any AI call (regex `\b[Ee]\d{3}\b`), and the agent loops between model and tools up to 4 AI calls. The agent is a LangGraph StateGraph with model_step, tool_step_node, and should_continue routing. All success criteria met.
**Decision:** Updating guide-state.md and audit.md, then staging files and running key check.

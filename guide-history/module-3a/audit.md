# Audit Trail - Module 3a

## Start, 2026-12-18T11:08:52Z
**Student said:**
```
<role>

Act as a careful Python engineer pairing with me. I am a student learning how AI agents use tools, so explain your choices in plain words as you go.

</role>

<context>

FinnacleDesk is a Finance help desk that runs on my laptop. Its chat page sends every message to `handle(message, asker)` in `handler.py`. Modules 1 and 2 already work: the desk answers Finance rule questions from the handbook and cites the rule ID.

In this module the desk gets its first tool for private data: an employee's own expense claims. A bank or a finance team cares about one thing above all here: an employee must never see someone else's claims, however the question is worded. That is why the tool must learn who is asking from the system, never from the AI model, which only writes the tool's arguments.

This is part 3a. Part 3b, later, builds the agent that decides when to call this tool. Until then the chat page can't use this tool, so check it with the commands in the success criteria, not in the chat page.

</context>

<given>

These files are given and already work. Read them before you plan, and use them as they are:

- `finnacle_mcp_server/server.py`: an MCP server built with FastMCP. Its `search_handbook` tool is the pattern to follow: how a tool is declared, how its description is written, and how it reads who is asking.

- `mcp_runtime.py`: opens a fresh connection to the MCP server for each message and passes who is asking in the request's `_meta`. You don't need to change it.

- `tests/test_module3a.py`: the tests your work must pass. They are locked: don't change them. If you want an extra test, add it in a new file.

- `data/expense_claims.csv` and `data/employees.csv`: synthetic claims and staff.

</given>

<task>

Add one tool to `finnacle_mcp_server/server.py`: `get_my_expense_claims`. It returns the claims of the employee who is asking, newest first, as JSON.

</task>

<rules>

- Read the asker inside the tool with `getattr(ctx.request_context.meta, "asker_id", None)`. The meta is an object, not a dictionary. If there is no asker, raise an error that says so.

- Give the tool no inputs at all, so the model has no way to name an employee. Check that with a Pydantic model that accepts no fields.

- Write the tool's description for the AI model: what it returns, each field and its format (dates as YYYY-MM-DD, amounts in rupees), and that it takes no input.

- Log to standard error only. The MCP server talks to the desk over standard output, so a single print breaks the connection.

- Use the library versions already pinned in `pyproject.toml`: `mcp` 1.30.0. If you think a version is wrong, check PyPI rather than your memory, because these versions are newer than most training data.

</rules>

<success_criteria>

The module is done when all of these are true, each shown with real output you have just printed:

1. `uv run pytest tests/test_module3a.py` passes.

2. `uv run tools_check.py --as E017` lists EXP-0033 and no claim of any other employee.

3. `uv run tools_check.py --as E012` lists only E012's claims.

4. `uv run check.py` passes every line.

</success_criteria>

<how_we_work>

Follow the classroom G.U.I.D.E. workflow in `.kiro/steering/`. Before you write the requirements, ask me your questions in the questions file, and list any assumptions you are making. This module has one deliverable, the tool; suggest anything more at the end in one line instead of building it.

</how_we_work>
```
**Done:** Read the existing server.py (search_handbook pattern), mcp_runtime.py, test_module3a.py, and data files. Created guide-state.md and audit.md for Module 3a.  
**Decision:** Starting Module 3a workflow from Requirements stage.

## Requirements, 2026-12-19T05:34:21Z
**Student said:** "go ahead with the recommended ones and proceed"
**Done:** Using recommended answers for all questions (A for each: empty list for no claims, dates as YYYY-MM-DD strings, no employee validation, "Missing asker information" error, let CSV errors propagate, amounts as integers).
**Decision:** Proceeding to write requirements.md with recommended options.

## Requirements Approval, 2026-12-19T05:46:35Z
**Done:** Wrote requirements.md with 4 functional requirements (asker's claims newest first, no inputs, clear description, fail when asker missing) and 3 guardrails (model can't name employee, never guess asker, unknown employees get empty list). Verified against checklist: all 4 items PASS.
**Decision:** Moving to Execution Plan.

## Execution Plan Approval, 2026-12-19T05:48:59Z
**Done:** Wrote execution-plan.md listing only finnacle_mcp_server/server.py as changing, with all 4 success tests. Verified against checklist: both items PASS.
**Decision:** Moving to Code Generation Plan.

## Code Generation Plan Approval, 2026-12-19T05:50:33Z
**Done:** Wrote code-generation-plan.md with 23 steps: empty Pydantic model (1 step), tool declaration (4 steps), get asker from meta (3 steps), load/filter claims (4 steps), sort/transform (3 steps), return JSON (1 step), and testing (8 steps). Verified against checklist: all 5 items PASS.
**Decision:** Starting implementation.

## Code and Test Run, 2026-12-19T05:52:08Z
**Done:** Implemented get_my_expense_claims tool and completed all 23 steps. Test results: pytest 7 passed in 15.59s, tools_check E017 shows EXP-0033 only, tools_check E012 shows EXP-0031 and EXP-0027 only (newest first), check.py 8/8 passed. Verified against checklist: all 4 items PASS.
**Decision:** Moving to Finish.

## Finish, 2026-12-19T05:52:08Z
**Done:** Module 3a complete: the desk's first tool for private data. An employee sees only their own expense claims, newest first. The tool has no inputs (the model can't name an employee), reads asker_id from _meta (never from the model), and fails clearly when asker is missing. All success criteria met.
**Decision:** Updating guide-state.md and audit.md, then staging files and running key check.

## Commit, 2026-12-19T05:54:25Z
**Student said:** "proceed with commit and push onto github"
**Done:** Staged 7 files (finnacle_mcp_server/server.py and guide-docs/), ran key check (no keys found), committed with message "Module 3a: the claims tool" (commit 7ca5225), and pushed to GitHub origin main successfully.
**Decision:** Module 3a complete.

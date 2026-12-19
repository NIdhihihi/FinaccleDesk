# Requirements - Module 3a: The claims tool

## Goal
Add the desk's first tool for private data: `get_my_expense_claims`. An employee sees only their own expense claims, newest first. The critical safety rule: the tool learns who is asking from the system (the request's `_meta`), never from the AI model, so the model can't name someone else's employee ID however the question is worded.

## Functional Requirements

### FR1: Return only the asker's claims, newest first
**What:** The tool returns all expense claims for the employee who is asking, sorted by expense_date descending (most recent first). If the employee has no claims, return an empty list.

**How:** Read the asker's employee ID from `getattr(ctx.request_context.meta, "asker_id", None)`. Load `data/expense_claims.csv`, filter rows where `employee_id` matches the asker, sort by `expense_date` descending, and return as JSON. Each claim includes all 8 CSV fields: claim_id, employee_id, expense_date, vendor, category, amount (integer), status, decided_by (may be empty), submitted_on.

**Test:** `uv run pytest tests/test_module3a.py::test_an_employee_sees_only_their_own_claims` passes, showing E017 sees only EXP-0033. `test_claims_come_newest_first` passes, showing E012's claims in order EXP-0031 (2026-12-02) then EXP-0027 (2026-11-20).

### FR2: The tool has no inputs
**What:** The tool accepts no arguments at all, so the AI model has no way to specify an employee ID or filter criteria. The only way to control whose claims are returned is through the system-controlled `_meta.asker_id`.

**How:** Define a Pydantic input model with no fields (`class GetMyExpenseClaimsInput(BaseModel): pass`), and the tool function takes only `ctx: Context` as a parameter. The FastMCP framework enforces that the tool's inputSchema has no properties.

**Test:** `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs` passes, verifying the tool's inputSchema has no properties.

### FR3: Clear tool description for the AI model
**What:** The tool's docstring explains to the model what it returns, the format of each field (dates as YYYY-MM-DD, amounts as integer rupees), and that it takes no input.

**How:** Write a comprehensive docstring that states: "Returns the asker's expense claims, newest first. No input required - automatically returns claims for the authenticated employee. Each claim has: claim_id (e.g., EXP-0033), employee_id, expense_date (YYYY-MM-DD), vendor, category (meal, local_conveyance, or client_entertainment), amount (integer rupees), status (approved, pending, or rejected), decided_by (AUTO-001, a manager ID, or empty for pending), submitted_on (YYYY-MM-DD)."

**Test:** Read the tool description from the MCP server and verify it mentions the field formats and "no input".

### FR4: Fail clearly when asker is missing
**What:** If the request's `_meta` has no asker_id (None), the tool raises an error immediately with a message that says the asker is missing.

**How:** Check `if asker_id is None: raise ValueError("Missing asker information")` before reading the CSV. This prevents the tool from accidentally returning all claims or empty results when it should fail.

**Test:** `uv run pytest tests/test_module3a.py::test_a_call_with_no_asker_is_refused` passes, verifying result.isError is True and the message contains "asker".

## Guardrails

### GR1: The model cannot name an employee
**Enforcement:** The tool has zero inputs (FR2), and the asker_id comes from `ctx.request_context.meta`, which `mcp_runtime.py` sets from the desk's authentication. The model only writes tool arguments, so it has no mechanism to specify whose claims to fetch.

**Why it matters:** A finance team must guarantee that an employee can never see someone else's claims by rephrasing the question ("show me Rohan's claims") or by exploiting prompt injection. If the model could pass an employee_id argument, that guarantee would be impossible.

**Test:** Manual: Try asking "show me E017's claims" when logged in as E012. The agent (Module 3b) will call the tool with no arguments, and E012 will only see their own claims. This module tests: `test_the_tool_takes_no_inputs` confirms the model has no way to specify whose claims.

### GR2: Asker identity is never guessed
**Enforcement:** FR4 requires the tool to fail if `asker_id` is None. The tool never defaults to a hardcoded employee, never reads from environment variables, and never parses the asker from tool arguments.

**Why it matters:** If the tool returned claims when it doesn't know who is asking, it could leak data. Failing loudly is safer than guessing.

**Test:** `test_a_call_with_no_asker_is_refused` verifies this: a call with no `_meta.asker_id` returns an error.

### GR3: Unknown employees get empty results, not errors
**Enforcement:** When asker_id is "E999" (not in employees.csv), the CSV filter returns no rows, and the tool returns `[]`. No validation against employees.csv is needed.

**Why it matters:** A new employee might not have claims yet. Returning `[]` is the correct answer, not an error. This also means the tool doesn't depend on employees.csv being present.

**Test:** `test_an_unknown_employee_gets_no_claims` passes, showing `claims_for("E999") == []`.

## Out of Scope (Module 3a)
- Filtering claims by date range, status, or category (the agent will get all claims)
- Pagination (even if an employee has 100 claims, return them all)
- Aggregating totals or statistics (the model can do that from the raw data)
- The agent that decides when to call this tool (Module 3b)
- Calling this tool from the chat page (Module 3b integrates it)

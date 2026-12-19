# Execution Plan - Module 3a

## Files to Change

### 1. `finnacle_mcp_server/server.py`
**Addition:** Add the `get_my_expense_claims` tool function below the existing `search_handbook` tool.
- Define `GetMyExpenseClaimsInput(BaseModel)` with no fields (empty Pydantic model for input validation)
- Add `@mcp.tool()` decorator
- Implement function that:
  - Reads asker_id from `getattr(ctx.request_context.meta, "asker_id", None)`
  - Raises ValueError if asker_id is None
  - Loads data/expense_claims.csv with csv.DictReader
  - Filters claims where employee_id matches asker_id
  - Sorts by expense_date descending (newest first)
  - Converts amount to int
  - Returns JSON string with json.dumps()
- Write comprehensive docstring for the AI model describing return format

## Files NOT Changed
- `mcp_runtime.py` - already passes asker_id in _meta
- `handler.py` - Module 3b will integrate the tool
- `tests/test_module3a.py` - locked test file
- `data/expense_claims.csv` - synthetic data stays as-is
- `data/employees.csv` - not used by this tool
- `pyproject.toml` - mcp already pinned at 1.30.0
- `.env` - no new keys needed

## Tests to Run

### During development
1. `uv run pytest tests/test_module3a.py -v` - run all module 3a tests
2. `uv run pytest tests/test_module3a.py::test_the_tool_exists -v` - verify tool is registered
3. `uv run pytest tests/test_module3a.py::test_the_tool_takes_no_inputs -v` - verify no input schema

### Final verification (all 4 success criteria)
1. `uv run pytest tests/test_module3a.py` - all tests pass
2. `uv run tools_check.py --as E017` - shows EXP-0033 only
3. `uv run tools_check.py --as E012` - shows EXP-0031 and EXP-0027 only (E012's claims)
4. `uv run check.py` - all lines PASS

## What We Will NOT Do
- Add filtering, pagination, or aggregation (agent gets raw claims)
- Validate asker_id against employees.csv (unknown employees get empty list)
- Build the agent that calls this tool (Module 3b)
- Integrate with the chat page UI (Module 3b)
- Add extra test files (the locked tests are sufficient)

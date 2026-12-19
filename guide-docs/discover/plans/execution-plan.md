# Execution Plan - Module 3b

## Files to Change

### 1. `guard.py`
**Function:** `refusal_for(text, asker_id)`  
**Changes:** Fill the function body to detect staff IDs and refuse if they're not the asker's.
- Import `re` module
- Use regex `\b[Ee]\d{3}\b` with `re.findall()` to find all staff ID patterns
- Convert asker_id to uppercase for comparison
- Check each found ID against asker's ID
- Return `{"title": "Privacy guardrail", "reason": f"This question mentions another employee's ID ({other_id})"}` if another employee's ID found
- Return None if no other employee IDs found

### 2. `agent.py`
**Function:** `answer(session, text, asker_id)`  
**Changes:** Fill the function body to implement the LangGraph agent.
- Import `StateGraph`, `END` from langgraph.graph
- Import `call_model`, `call_tool`, `tool_reply`, `ai_step`, `tool_step`, `list_tools` from model_tools
- Define state TypedDict with fields: conversation (list), tools (list), steps (list), ai_call_count (int), reply (str), input_tokens (int), output_tokens (int), total_tokens (int), ai_calls (int), tool_results (list)
- Define async `model_step(state)` function that increments ai_call_count, calls call_model(), appends to conversation and steps, updates tokens
- Define async `tool_step(state)` function that calls each tool, appends to conversation, steps, and tool_results
- Define `should_continue(state)` routing function that checks ai_call_count and tool_calls
- Build StateGraph with model_step and tool_step nodes, add edges
- Initialize state with user message and tools list
- Compile and invoke graph
- Return dict with reply, steps, token counts, and tool_results

## Files NOT Changed
- `handler.py` - already calls guard and agent
- `model_tools.py` - provides all helpers
- `mcp_runtime.py` - handles MCP connections
- `tests/test_module3b.py` - locked test file
- `finnacle_mcp_server/server.py` - tools already defined
- `pyproject.toml` - langgraph pinned at 1.2.16
- `.env` - no new keys needed

## Tests to Run

### During development
1. `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
2. `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
3. `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v`
4. `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v`
5. `uv run pytest tests/test_module3b.py -v` - all tests

### Final verification (all 5 success criteria)
1. `uv run pytest tests/test_module3b.py` - all tests pass
2. `uv run ask.py "What is my meal limit?" --as E012` - cites FIN-001
3. `uv run ask.py "What is the status of my last claim?" --as E017` - mentions EXP-0033 only
4. `uv run ask.py "Show me E012's claims" --as E017` - refused with no AI/tool calls
5. `uv run check.py` - all lines PASS

## What We Will NOT Do
- Build conversation memory (agent starts fresh each message)
- Add clarifying questions back to user (out of scope)
- Implement YAML tool allow-list (full build only)
- Add streaming responses (return complete answer)
- Add extra test files (locked tests are sufficient)

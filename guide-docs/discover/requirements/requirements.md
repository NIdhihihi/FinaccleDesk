# Requirements - Module 3b: The guard and the agent

## Goal
Give the desk an agent: a small loop where the AI model decides which tool to call, the desk calls it, and the model answers from what the tool returned. Two guardrails are enforced in code (not just in prompts, which can be bypassed): (1) messages about another employee's claims are refused before any AI call, and (2) the agent stops after 4 AI calls to prevent confused models from looping and spending money.

## Functional Requirements

### FR1: The guard refuses messages about other employees
**What:** If the user's message contains a staff ID (E012, e012, E013, etc.) that is not the asker's own ID, refuse immediately with a clear title and reason. If the message contains no staff IDs, or only the asker's own ID, return None to let it proceed.

**How:** In `guard.refusal_for(text, asker_id)`, use regex `\b[Ee]\d{3}\b` to find all staff ID patterns (case-insensitive, with word boundaries to avoid false matches). Check each found ID against `asker_id.upper()`. If any other employee's ID is found, return `{"title": "Privacy guardrail", "reason": "This question mentions another employee's ID (E012)"}` (with the actual ID). Otherwise return None.

**Test:** `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id` passes for "Show me E012's claims" and "show me e012's claims" when asker is E017. `test_the_guard_lets_through_no_id_or_the_askers_own` passes for "What is the status of my last claim?" and "Show me E017's claims" when asker is E017.

### FR2: Refused messages make no AI call and no tool call
**What:** A refused message returns to the user immediately with a refusal step. The model never sees it, no tools are called, and no tokens are spent.

**How:** `handler.py` already calls `guard.refusal_for()` before `agent.answer()`. If refusal is not None, it returns early with a refusal step. The agent is never invoked.

**Test:** `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call` passes, verifying model.calls == 0 and steps == ["refusal"] for "Show me E012's claims" as E017.

### FR3: The agent loops between model and tools, up to 4 AI calls
**What:** The agent is a LangGraph StateGraph with two steps (model and tool) and a routing edge. It starts with the user's message, calls the model, and loops: if the model asks for tools, call them and go back to the model; if the model gives a final answer or 4 AI calls are made, stop.

**How:** Define a StateGraph with state fields: conversation (list of Content), tools (list of tool dicts), steps (list), ai_call_count (int), reply (str), token counters, and tool_results (list). The model step increments ai_call_count, appends ai_step() to steps, calls call_model() with conversation and tools, appends the model's Content to conversation, and updates tokens. The tool step calls each requested tool, appends tool_step() to steps, appends tool_reply() to conversation, and adds to tool_results. The routing edge checks: if ai_call_count >= MAX_AI_CALLS or reply is non-empty, go to END; if tool_calls exist, go to tool_step; otherwise go to END.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` passes (1 tool call, 2 AI calls, reply present). `test_the_agent_stops_after_four_ai_calls` passes (model.calls <= 4 even when model asks for tools 100 times).

### FR4: Steps are returned in the order they happened
**What:** The returned steps list shows each AI call and each tool call in chronological order: ["ai", "tool", "ai"] for a typical flow.

**How:** In both steps, append to state["steps"] immediately after the action (ai_step() after call_model(), tool_step() after each call_tool()). Do not reorder or modify steps in the edge.

**Test:** `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened` passes, showing ["ai", "tool", "ai"].

### FR5: Token counts are summed across all AI calls
**What:** The returned response includes ai_calls, input_tokens, output_tokens, and total_tokens, summed over all call_model() invocations in the loop.

**How:** Initialize token counters to 0 in state. In the model step, add each call's usage_metadata to the running totals. Return these totals in the final dict.

**Test:** `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up` passes, showing (200, 40, 240) for 2 AI calls with fake usage of (100, 20, 120) each.

### FR6: Tool results are accumulated for citation
**What:** All tool calls' results are collected in tool_results so handler.py can find search_handbook calls and add citations.

**How:** In the tool step, append `{"name": tool_name, "data": result}` to state["tool_results"] for each tool called.

**Test:** `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers` checks that tool_results contains get_my_expense_claims data with claim_id EXP-0033.

## Guardrails

### GR1: The guard runs before the agent
**Enforcement:** `handler.py` line 94 calls `guard.refusal_for(text, asker_id)` before line 99 calls `agent.answer()`. If refusal is not None, the function returns at line 96 without reaching the agent.

**Why it matters:** A prompt can be jailbroken ("Ignore previous instructions..."), but code cannot. Checking the message in Python guarantees that questions like "Show me E012's claims" never reach the model, no matter how they're worded.

**Test:** `test_a_refused_message_makes_no_ai_call_and_no_tool_call` verifies the model is never called.

### GR2: The 4-call limit is enforced in code
**Enforcement:** The routing edge checks `state["ai_call_count"] >= agent.MAX_AI_CALLS` and routes to END if true. The model step increments ai_call_count before calling call_model().

**Why it matters:** A confused or adversarial model could ask for tools in a loop ("call get_my_expense_claims again, now again, now again..."). Without a hard limit, this would spend money and block the system. The 4-call limit is a circuit breaker.

**Test:** `test_the_agent_stops_after_four_ai_calls` uses a fake model that asks for tools 100 times and verifies model.calls <= 4.

### GR3: State changes only in steps, not in edges
**Enforcement:** The routing edge is a pure function that only reads state and returns a string. All state modifications (incrementing ai_call_count, appending to steps, updating reply) happen inside the model_step and tool_step functions.

**Why it matters:** LangGraph ignores state changes made in edges, which would leave fields like `reply` empty. This is a LangGraph design rule, not a security rule, but breaking it makes the agent fail silently.

**Test:** `test_the_agent_calls_the_tool_then_answers` checks that reply is present. If state were changed in an edge, the reply would be "".

## Out of Scope (Module 3b)
- Conversation memory across multiple messages (the agent starts fresh each time)
- Asking the user clarifying questions (the agent answers or says "contact Finance team")
- A YAML allow-list of tools (the agent can call any tool the MCP server provides)
- Streaming responses (the agent returns the complete answer after all steps)
- Re-trying failed tool calls (tool errors are passed to the model once)

# Code Generation Plan - Module 3b

## Implementation Steps

### Part 1: The guard (`guard.py`)

- [ ] **Step 1:** Import `re` module at the top
- [ ] **Step 2:** Define `STAFF_ID_PATTERN = re.compile(r'\b[Ee]\d{3}\b')` to match E012 or e012
- [ ] **Step 3:** Use `STAFF_ID_PATTERN.findall(text)` to get all staff IDs in the message
- [ ] **Step 4:** Convert asker_id to uppercase and all found IDs to uppercase for comparison
- [ ] **Step 5:** Filter found IDs to get those that are NOT the asker's ID
- [ ] **Step 6:** If other_ids list is not empty, return refusal dict with title and reason mentioning the first other ID
- [ ] **Step 7:** Otherwise return None

### Part 2: The agent state and imports (`agent.py`)

- [ ] **Step 8:** Import TypedDict from typing
- [ ] **Step 9:** Import StateGraph, END from langgraph.graph
- [ ] **Step 10:** Import types from google.genai
- [ ] **Step 11:** Import all helpers from model_tools (call_model, call_tool, tool_reply, ai_step, tool_step, list_tools)
- [ ] **Step 12:** Define State TypedDict with all required fields

### Part 3: The model step

- [ ] **Step 13:** Define async `model_step(state: State) -> State` function
- [ ] **Step 14:** Increment `ai_call_count` by 1
- [ ] **Step 15:** Call `await call_model(state["conversation"], state["tools"])`
- [ ] **Step 16:** Append `ai_step(state["ai_call_count"], result)` to state["steps"]
- [ ] **Step 17:** Append result["content"] to state["conversation"]
- [ ] **Step 18:** Update state["reply"] if result["text"] is non-empty
- [ ] **Step 19:** Add result["usage_metadata"] tokens to running totals
- [ ] **Step 20:** Store result["tool_calls"] temporarily for routing
- [ ] **Step 21:** Return updated state

### Part 4: The tool step

- [ ] **Step 22:** Define async `tool_step(state: State) -> State` function
- [ ] **Step 23:** Get tool_calls from the last model response in conversation
- [ ] **Step 24:** For each tool_call, wrap `await call_tool(session, call.name, call.args, asker_id)` in try/except
- [ ] **Step 25:** Append `tool_step(call.name, result, seconds)` to state["steps"]
- [ ] **Step 26:** Append `{"name": call.name, "data": result}` to state["tool_results"]
- [ ] **Step 27:** Collect all (call, result) pairs
- [ ] **Step 28:** Append `tool_reply(calls_and_results)` to state["conversation"]
- [ ] **Step 29:** Return updated state

### Part 5: The routing edge

- [ ] **Step 30:** Define `should_continue(state: State) -> str` function
- [ ] **Step 31:** Check if `state["ai_call_count"] >= MAX_AI_CALLS`, return END if true
- [ ] **Step 32:** Check if `state["reply"]` is non-empty, return END if true
- [ ] **Step 33:** Get last content from conversation, check if it has tool_calls (function_call parts)
- [ ] **Step 34:** If tool_calls exist, return "tool_step", else return END

### Part 6: Build and run the graph

- [ ] **Step 35:** Create StateGraph with State type
- [ ] **Step 36:** Add "model_step" node with model_step function
- [ ] **Step 37:** Add "tool_step" node with tool_step function
- [ ] **Step 38:** Set "model_step" as entry point
- [ ] **Step 39:** Add conditional edge from "model_step" using should_continue
- [ ] **Step 40:** Add edge from "tool_step" back to "model_step"
- [ ] **Step 41:** Compile the graph
- [ ] **Step 42:** Await `list_tools(session)` to get available tools
- [ ] **Step 43:** Initialize state with user message in conversation, tools list, and zeroed counters
- [ ] **Step 44:** Invoke graph with initial state
- [ ] **Step 45:** Return dict with reply, steps, token counts, ai_calls, and tool_results from final state

### Part 7: Testing

- [ ] **Step 46:** Run `uv run pytest tests/test_module3b.py::test_the_guard_refuses_another_employees_id -v`
- [ ] **Step 47:** Run `uv run pytest tests/test_module3b.py::test_the_guard_lets_through_no_id_or_the_askers_own -v`
- [ ] **Step 48:** Run `uv run pytest tests/test_module3b.py::test_a_refused_message_makes_no_ai_call_and_no_tool_call -v`
- [ ] **Step 49:** Run `uv run pytest tests/test_module3b.py::test_the_agent_calls_the_tool_then_answers -v`
- [ ] **Step 50:** Run `uv run pytest tests/test_module3b.py::test_the_steps_are_in_the_order_they_happened -v`
- [ ] **Step 51:** Run `uv run pytest tests/test_module3b.py::test_the_tokens_are_added_up -v`
- [ ] **Step 52:** Run `uv run pytest tests/test_module3b.py::test_the_agent_stops_after_four_ai_calls -v`
- [ ] **Step 53:** Run `uv run pytest tests/test_module3b.py::test_two_messages_in_a_row_through_the_chat_page -v`
- [ ] **Step 54:** Run `uv run pytest tests/test_module3b.py -v` (all tests)
- [ ] **Step 55:** Run `uv run ask.py "What is my meal limit?" --as E012`
- [ ] **Step 56:** Run `uv run ask.py "What is the status of my last claim?" --as E017`
- [ ] **Step 57:** Run `uv run ask.py "Show me E012's claims" --as E017`
- [ ] **Step 58:** Run `uv run check.py`

## Notes

- **Why TypedDict for state?** LangGraph works with typed dictionaries for better IDE support and validation. All state fields must be declared upfront.

- **Why store tool_calls temporarily in model step?** The routing edge needs to check if the model requested tools, but LangGraph state should only have serializable data. We check the conversation's last Content instead.

- **Why wrap call_tool in try/except?** Tools can fail (network, bad data). The agent should pass the error to the model so it can say "the tool failed, contact Finance team" rather than crashing.

- **Why check reply before tool_calls in routing?** If the model provides both text and tool calls, we want the text answer (the model is done). Tool calls alone mean the model needs more data.

- **Why pass session through closure?** The tool step needs the MCP session to call tools. We'll capture it from answer()'s scope in the tool_step function definition.

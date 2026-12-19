# Requirements Verification Questions - Module 3b

## Questions

### Q1: How should the guard match staff IDs?
When checking if the message names another employee's ID:

**A.** Use regex `\b[Ee]\d{3}\b` to find E012 or e012 patterns, case-insensitive  
**B.** Use regex `\bE\d{3}\b` (capital E only) and check with `.lower()` on text  
**C.** Check if "E012" or "e012" appears anywhere in the text with simple string search  
**D.** Other (please describe)

**[Recommended: A]** - Staff IDs are E + 3 digits, case-insensitive. Regex with word boundaries avoids false matches in "SE012" or "E0123".

[Answer]:

---

### Q2: What should the guard's refusal message say?
When refusing a message that names E012 and the asker is E017:

**A.** Title: "Cannot access another employee's data", Reason: "You asked about E012. I can only show your own information."  
**B.** Title: "Access denied", Reason: "Unauthorized request"  
**C.** Title: "Privacy guardrail", Reason: "This question mentions another employee's ID (E012)"  
**D.** Other (please describe)

**[Recommended: C]** - Clear and specific, tells the employee what triggered it without being accusatory.

[Answer]:

---

### Q3: What should happen when the agent reaches MAX_AI_CALLS without a final answer?
If the model keeps asking for tools and hits the 4-call limit:

**A.** Return with reply="" and the steps that did happen  
**B.** Return "Sorry, I couldn't complete that request" as the reply  
**C.** Raise an exception  
**D.** Other (please describe)

**[Recommended: A]** - Handler.py replaces empty reply with FINANCE_TEAM_REPLY. The steps show what was tried.

[Answer]:

---

### Q4: Should the agent validate tool arguments before calling them?
When the model asks for a tool with arguments:

**A.** Trust the model's arguments and pass them directly to call_tool()  
**B.** Validate arguments against the tool's input schema first  
**C.** Check for empty or missing required fields  
**D.** Other (please describe)

**[Recommended: A]** - MCP and the tool's Pydantic model validate. The agent shouldn't duplicate that logic.

[Answer]:

---

###Q5: How should the LangGraph state track AI call count?
To enforce MAX_AI_CALLS:

**A.** Add `ai_call_count` to state, increment in model step, check in routing edge  
**B.** Count items in steps list where kind=="ai"  
**C.** Use a module-level counter  
**D.** Other (please describe)

**[Recommended: A]** - Explicit state field is clearest. The edge checks it to decide whether to allow another model call.

[Answer]:

---

### Q6: Should the agent handle tool call failures?
If call_tool() raises an exception:

**A.** Catch it, return error to model in tool_reply(), let model try to answer anyway  
**B.** Let the exception propagate up to handler.py  
**C.** Return empty tool_results and stop  
**D.** Other (please describe)

**[Recommended: A]** - The model can say "the tool failed, please contact Finance team". model_tools.tool_reply() already handles exceptions in the response format Gemini expects.

[Answer]:

---

## Assumptions

1. **Staff ID format is stable**: All employee IDs follow the pattern E + 3 digits (E012, E017, etc.). The guard uses `\b[Ee]\d{3}\b` to match them.

2. **Case-insensitive matching**: Employees might type "e012" or "E012". The guard treats both as the same ID.

3. **The asker's own ID is allowed**: If E012 asks "Show me E012's claims", that's fine - they're asking about themselves. Only other employees' IDs trigger refusal.

4. **LangGraph state is a dict**: State fields include conversation (list of Content), tools (list of tool dicts), steps (list), ai_call_count (int), reply (str), input_tokens, output_tokens, total_tokens, ai_calls, and tool_results (list).

5. **The model step appends its Content to conversation**: After each call_model(), the state's conversation list grows with the user message, model reply, tool results, etc.

6. **The routing edge is a function that returns a string**: "model_step", "tool_step", or END node name.

7. **Tool results accumulate**: tool_results is a list that grows with each tool call, so handler.py can find all search_handbook calls for citations.

8. **The agent is async**: answer() is async, StateGraph runs async steps, and call_model/call_tool are async.

9. **No conversation history yet**: The agent starts fresh with just the user's current message. Module 3b doesn't use message.get("history").

10. **All tool calls in one turn are executed**: If the model asks for 2 tools in one response, the tool step calls both before going back to the model.

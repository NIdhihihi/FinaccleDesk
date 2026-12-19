"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import call_model, call_tool, tool_reply, ai_step, tool_step as make_tool_step, list_tools

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


# Step 12: Define the state structure
class State(TypedDict):
    conversation: list[types.Content]
    tools: list[dict]
    steps: list[dict]
    ai_call_count: int
    reply: str
    input_tokens: int
    output_tokens: int
    total_tokens: int
    ai_calls: int
    tool_results: list[dict]
    session: ClientSession  # needed for tool calls
    asker_id: str  # needed for tool calls


async def answer(session: ClientSession, text: str, asker_id: str) -> dict:
    """Answer one message with a LangGraph StateGraph: a model step, a tool step, and a routing edge.

    Start the conversation with the employee's message:
        [types.Content(role="user", parts=[types.Part(text=text)])]
    After the model step, the edge goes to the tool step if the model asked for tools (and fewer
    than MAX_AI_CALLS calls have been made), otherwise it ends. After the tool step, go back to the
    model. Change state only inside the steps; LangGraph ignores state changed in an edge.

    Return a dict with:
    - reply: the model's final text ("" if it stopped at the limit without one);
    - steps: the "What I did" lines in the order they happened (use ai_step() and tool_step());
    - ai_calls, input_tokens, output_tokens, total_tokens: summed over the AI calls;
    - tool_results: a list of {"name": tool name, "data": what the tool returned}.
    """
    
    # Step 13-21: Define the model step
    async def model_step(state: State) -> State:
        # Step 14: Increment AI call count
        state["ai_call_count"] += 1
        
        # Step 15: Call the model
        result = await call_model(state["conversation"], state["tools"])
        
        # Step 16: Add AI step to steps
        state["steps"].append(ai_step(state["ai_call_count"], result))
        
        # Step 17: Append model's content to conversation
        state["conversation"].append(result["content"])
        
        # Step 18: Update reply if model gave text
        if result["text"]:
            state["reply"] = result["text"]
        
        # Step 19: Update token counts
        usage = result["usage_metadata"]
        state["input_tokens"] += usage["input_tokens"]
        state["output_tokens"] += usage["output_tokens"]
        state["total_tokens"] += usage["total_tokens"]
        state["ai_calls"] += 1
        
        return state
    
    # Step 22-29: Define the tool step
    async def tool_step_node(state: State) -> State:
        # Step 23: Get tool calls from the last model response
        last_content = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_content.parts if part.function_call]
        
        calls_and_results = []
        
        # Step 24-27: Call each tool
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(state["session"], call.name, call.args, state["asker_id"])
            except Exception as e:
                result = e
            seconds = round(time.time() - start, 2)
            
            # Step 25: Add tool step
            state["steps"].append(make_tool_step(call.name, result, seconds))
            
            # Step 26: Add to tool_results
            if not isinstance(result, Exception):
                state["tool_results"].append({"name": call.name, "data": result})
            
            calls_and_results.append((call, result))
        
        # Step 28: Append tool reply to conversation
        state["conversation"].append(tool_reply(calls_and_results))
        
        return state
    
    # Step 30-34: Define the routing edge
    def should_continue(state: State) -> str:
        # Step 31: Check if we've hit the limit
        if state["ai_call_count"] >= MAX_AI_CALLS:
            return END
        
        # Step 32: Check if we have a final reply
        if state["reply"]:
            return END
        
        # Step 33-34: Check if model asked for tools
        last_content = state["conversation"][-1] if state["conversation"] else None
        if last_content and last_content.parts:
            has_tool_calls = any(part.function_call for part in last_content.parts)
            if has_tool_calls:
                return "tool_step"
        
        return END
    
    # Step 35-41: Build the graph
    graph = StateGraph(State)
    
    # Step 36-37: Add nodes
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    
    # Step 38: Set entry point
    graph.set_entry_point("model_step")
    
    # Step 39: Add conditional edge from model step
    graph.add_conditional_edges("model_step", should_continue, {"tool_step": "tool_step", END: END})
    
    # Step 40: Add edge from tool step back to model
    graph.add_edge("tool_step", "model_step")
    
    # Step 41: Compile
    app = graph.compile()
    
    # Step 42-43: Initialize state
    tools_list = await list_tools(session)
    initial_state: State = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "tools": tools_list,
        "steps": [],
        "ai_call_count": 0,
        "reply": "",
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "ai_calls": 0,
        "tool_results": [],
        "session": session,
        "asker_id": asker_id,
    }
    
    # Step 44: Invoke the graph
    final_state = await app.ainvoke(initial_state)
    
    # Step 45: Return the result
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

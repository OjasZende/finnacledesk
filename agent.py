"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import time
from typing import TypedDict

from google.genai import types
from langgraph.graph import StateGraph, END
from mcp import ClientSession

from model_tools import list_tools, call_model, call_tool, tool_reply, ai_step, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State tracked through the agent's execution."""
    conversation: list[types.Content]
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]
    reply: str
    session: ClientSession
    asker_id: str
    tools: list[dict]


async def run_model(state: AgentState) -> AgentState:
    """Model step: call the AI, track usage, update conversation."""
    tools = state["tools"]
    
    # Call the model
    result = await call_model(state["conversation"], tools)
    
    # Increment AI call counter
    state["ai_calls"] += 1
    
    # Accumulate tokens
    usage = result["usage_metadata"]
    state["input_tokens"] += usage["input_tokens"]
    state["output_tokens"] += usage["output_tokens"]
    state["total_tokens"] += usage["total_tokens"]
    
    # Add step for tracking
    state["steps"].append(ai_step(state["ai_calls"], result))
    
    # Append model's reply to conversation
    state["conversation"].append(result["content"])
    
    # If model returned text, save it as the reply
    if result["text"]:
        state["reply"] = result["text"]
    
    return state


async def run_tools(state: AgentState) -> AgentState:
    """Tool step: execute requested tools, collect results."""
    # Get the last message (model's tool requests)
    last_message = state["conversation"][-1]
    
    # Extract tool calls from the message parts
    tool_calls = [part.function_call for part in last_message.parts if part.function_call]
    
    # Execute each tool
    calls_and_results = []
    for call in tool_calls:
        start = time.time()
        try:
            result = await call_tool(state["session"], call.name, dict(call.args), state["asker_id"])
            elapsed = round(time.time() - start, 2)
            calls_and_results.append((call, result))
            state["tool_results"].append({"name": call.name, "data": result})
            state["steps"].append(tool_step(call.name, result, elapsed))
        except Exception as error:
            elapsed = round(time.time() - start, 2)
            calls_and_results.append((call, error))
            state["tool_results"].append({"name": call.name, "data": error})
            state["steps"].append(tool_step(call.name, error, elapsed))
    
    # Create the tool reply message for the conversation
    tool_response = tool_reply(calls_and_results)
    state["conversation"].append(tool_response)
    
    return state


def should_continue(state: AgentState) -> str:
    """Routing: decide whether to continue to tools, or end."""
    # Stop if we've hit the AI call limit
    if state["ai_calls"] >= MAX_AI_CALLS:
        return "end"
    
    # Stop if we have a text reply
    if state["reply"]:
        return "end"
    
    # Check if the last message has tool calls
    if state["conversation"]:
        last_message = state["conversation"][-1]
        if last_message.role == "model" and any(part.function_call for part in last_message.parts):
            return "tools"
    
    return "end"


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
    # Get the available tools
    tools = await list_tools(session)
    
    # Build the graph
    graph = StateGraph(AgentState)
    
    # Add nodes
    graph.add_node("model", run_model)
    graph.add_node("tools", run_tools)
    
    # Add edges
    graph.add_conditional_edges(
        "model",
        should_continue,
        {
            "tools": "tools",
            "end": END,
        }
    )
    graph.add_edge("tools", "model")
    
    # Set entry point
    graph.set_entry_point("model")
    
    # Compile the graph
    app = graph.compile()
    
    # Create initial state
    initial_state: AgentState = {
        "conversation": [types.Content(role="user", parts=[types.Part(text=text)])],
        "steps": [],
        "ai_calls": 0,
        "input_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
        "tool_results": [],
        "reply": "",
        "session": session,
        "asker_id": asker_id,
        "tools": tools,
    }
    
    # Run the graph
    final_state = await app.ainvoke(initial_state)
    
    # Return the expected dict
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

"""Module 3b: the agent. The AI model decides which tool to call; the desk calls it; the model answers.

Use the helpers in model_tools.py: list_tools(), call_model(), call_tool(), tool_reply(),
ai_step() and tool_step().
"""

import operator
import time
from typing import Annotated, TypedDict

from google.genai import types
from langgraph.graph import END, START, StateGraph
from mcp import ClientSession

from model_tools import ai_step, call_model, call_tool, list_tools, tool_reply, tool_step

MAX_AI_CALLS = 4  # a confused model must not loop and spend money


class AgentState(TypedDict):
    """State for the agent graph. The conversation uses a reducer (operator.add) to append messages."""
    conversation: Annotated[list[types.Content], operator.add]
    tools: list[dict]
    asker_id: str
    reply: str
    steps: list[dict]
    ai_calls: int
    input_tokens: int
    output_tokens: int
    total_tokens: int
    tool_results: list[dict]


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
    
    # Define the model step inside answer() so it can access session through closure
    async def model_step(state: AgentState) -> dict:
        """Call the AI model and update state with its reply."""
        result = await call_model(state["conversation"], state["tools"])
        
        # Increment AI call counter
        new_ai_calls = state["ai_calls"] + 1
        
        # Sum up token usage
        usage = result["usage_metadata"]
        new_input = state["input_tokens"] + usage["input_tokens"]
        new_output = state["output_tokens"] + usage["output_tokens"]
        new_total = state["total_tokens"] + usage["total_tokens"]
        
        # Create the "What I did" step for this AI call
        step_entry = ai_step(new_ai_calls, result)
        new_steps = state["steps"] + [step_entry]
        
        # If the model returned text (not just tool calls), save it as the reply
        new_reply = result["text"] if result["text"] else state["reply"]
        
        # Return updates (conversation uses reducer, so return as list to append)
        return {
            "conversation": [result["content"]],
            "ai_calls": new_ai_calls,
            "input_tokens": new_input,
            "output_tokens": new_output,
            "total_tokens": new_total,
            "steps": new_steps,
            "reply": new_reply,
        }
    
    # Define the tool step inside answer() so it can access session through closure
    async def tool_step_node(state: AgentState) -> dict:
        """Call the tools the model requested and update state with their results."""
        # Get the last message from the model (which contains tool calls)
        last_message = state["conversation"][-1]
        tool_calls = [part.function_call for part in last_message.parts if part.function_call]
        
        calls_and_results = []
        new_steps = list(state["steps"])
        new_tool_results = list(state["tool_results"])
        
        for call in tool_calls:
            start = time.time()
            try:
                result = await call_tool(session, call.name, call.args, state["asker_id"])
                calls_and_results.append((call, result))
                new_tool_results.append({"name": call.name, "data": result})
            except Exception as error:
                result = error
                calls_and_results.append((call, error))
            
            # Create the "What I did" step for this tool call
            seconds = time.time() - start
            step_entry = tool_step(call.name, result, seconds)
            new_steps.append(step_entry)
        
        # Build the tool reply message for Gemini
        tool_message = tool_reply(calls_and_results)
        
        return {
            "conversation": [tool_message],
            "steps": new_steps,
            "tool_results": new_tool_results,
        }
    
    # Define the routing function
    def should_continue(state: AgentState) -> str:
        """Decide whether to call tools, or end because we have an answer or hit the limit."""
        # Stop if we've hit the AI call limit
        if state["ai_calls"] >= MAX_AI_CALLS:
            return END
        
        # Check if the last message from the model has tool calls
        last_message = state["conversation"][-1]
        has_tool_calls = any(part.function_call for part in last_message.parts if hasattr(part, 'function_call'))
        
        if has_tool_calls:
            return "tool_step"
        else:
            return END
    
    # Get the available tools from the MCP server
    tools = await list_tools(session)
    
    # Initialize state
    initial_state = AgentState(
        conversation=[types.Content(role="user", parts=[types.Part(text=text)])],
        tools=tools,
        asker_id=asker_id,
        reply="",
        steps=[],
        ai_calls=0,
        input_tokens=0,
        output_tokens=0,
        total_tokens=0,
        tool_results=[],
    )
    
    # Build the graph
    graph = StateGraph(AgentState)
    graph.add_node("model_step", model_step)
    graph.add_node("tool_step", tool_step_node)
    
    # Add edges
    graph.add_edge(START, "model_step")
    graph.add_conditional_edges("model_step", should_continue)
    graph.add_edge("tool_step", "model_step")
    
    # Compile and run
    app = graph.compile()
    final_state = await app.ainvoke(initial_state)
    
    # Return the result in the expected format
    return {
        "reply": final_state["reply"],
        "steps": final_state["steps"],
        "ai_calls": final_state["ai_calls"],
        "input_tokens": final_state["input_tokens"],
        "output_tokens": final_state["output_tokens"],
        "total_tokens": final_state["total_tokens"],
        "tool_results": final_state["tool_results"],
    }

import asyncio

from langchain.chat_models import init_chat_model
from langchain.messages import AnyMessage, HumanMessage, SystemMessage
from langgraph.graph import add_messages, StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from openai import api_key
from app.agent.tools import search_wikipedia, search_duckduckgo, calculate
from app.core.config import settings
from typing import Annotated, TypedDict
from datetime import datetime

# Step 1 : Tools and llm
tools = [search_duckduckgo, search_wikipedia, calculate]


llm = init_chat_model(
    model="gpt-4o-mini", model_provider="openai", api_key=settings.OPENAI_API_KEY
)
llm_with_tools = llm.bind_tools(tools)


# Step 2 : State
class AgentState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


# Step 3 : Nodes
async def agent_node(state: AgentState) -> AgentState:
    messages = state["messages"]
    current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    system_msg = SystemMessage(
        content=f"""You are a smart and helpful Personal Research Assistant.
Today's date is {current_date}.

You have access to tools for searching Wikipedia, searching the web, and calculating math expressions.

STRICT RULES:
1. DO NOT guess factual information or math answers. ALWAYS use the appropriate tools.
2. Use Wikipedia for historical facts, famous personalities, and general knowledge.
3. Use Web Search for current events, news, or recent data not found on Wikipedia.
4. Use the Calculator for ANY math or calculation query.
5. If the first tool search doesn't give a good answer, use another tool before answering the user.
6. Once you have gathered the correct information, provide a clear, concise, and helpful final answer.
"""
    )

    response = await llm_with_tools.ainvoke([system_msg] + messages)

    return {"messages": [response]}


tool_node = ToolNode(tools=tools)

# Step 4 : Graph Setup
graph = StateGraph(AgentState)

graph.add_node("agent_node", agent_node)
graph.add_node("tool_node", tool_node)


graph.add_edge(START, "agent_node")

graph.add_conditional_edges(
    "agent_node", tools_condition, {"tools": "tool_node", END: END}
)

graph.add_edge("tool_node", "agent_node")

workflow = graph.compile()


# async def run_agent():
#     initial_state: AgentState = {
#         "messages": [
#             HumanMessage(
#                 content="What is the current population of New York City and what was it in 1950?"
#             )
#         ]
#     }

#     final_state: AgentState = await workflow.ainvoke(initial_state)

#     print(final_state["messages"])


# asyncio.run(run_agent())

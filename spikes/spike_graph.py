import asyncio
import os
import sys

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_ollama import ChatOllama
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()


async def main():
    client = MultiServerMCPClient(
        {
            "spike": {
                "command": sys.executable,
                "args": ["spikes/mcp_server.py"],
                "transport": "stdio",
            }
        }
    )
    tools = await client.get_tools()
    llm = ChatOllama(model=os.getenv("OLLAMA_MODEL", "llama3.1"), temperature=0)
    llm_with_tools = llm.bind_tools(tools)

    async def agent(state: MessagesState):
        return {"messages": [await llm_with_tools.ainvoke(state["messages"])]}

    graph = StateGraph(MessagesState)
    graph.add_node("agent", agent)
    graph.add_node("tools", ToolNode(tools))
    graph.add_edge(START, "agent")
    graph.add_conditional_edges("agent", tools_condition)
    graph.add_edge("tools", "agent")
    app = graph.compile()

    result = await app.ainvoke(
        {"messages": [("user", "What is the account status of user ahmed?")]}
    )
    for m in result["messages"]:
        m.pretty_print()


if __name__ == "__main__":
    asyncio.run(main())

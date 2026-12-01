"""Demo: what the model is sent back when a wrapped tool gets bad arguments inside an agent."""

from langchain_core.messages import AIMessage
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode

from lc_1_wrap_tools import Tool, open_file, to_langchain_tool

ours = Tool.from_function(open_file)
graph = StateGraph(MessagesState)  # a one-node graph: the agent's tools node on its own
graph.add_node("tools", ToolNode([to_langchain_tool(ours, {ours.name: ours})]))
graph.add_edge(START, "tools")
graph.add_edge("tools", END)
app = graph.compile()
for args in ({"path": 5}, {"path": "shoplite/services/pricing.py"}):
    call = AIMessage(content="", tool_calls=[{"name": "open_file", "args": args, "id": "1"}])
    reply = app.invoke({"messages": [call]})["messages"][-1]
    print(args, "→", reply.status, "·", reply.content)

from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.graph import StateGraph, MessagesState, START, END
from langchain_core.messages import AIMessage
from research_radar.tools import search_papers, get_paper_by_id
from typing import TypedDict, Annotated
from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages


class PaperState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]


direct_msg = AIMessage(content="你好，我是科研论文助手")


tools = [search_papers, get_paper_by_id]
tool_node = ToolNode(tools)
ai_msg = AIMessage(content="", tool_calls=[{"name":search_papers.name,"args":{"keywords": ["卫星", "能源"], "limit": 2},"id":"call_001"},
                                           {"name":get_paper_by_id.name,"args":{"paper_id":"mbse-001"},"id":"call_002"}])
builder = StateGraph(PaperState)
builder.add_node("tools", tool_node)

builder.add_conditional_edges(START, tools_condition)
builder.add_edge("tools", END)



graph=builder.compile()

# result = graph.invoke({"messages":[ai_msg]})
for msg in [direct_msg, ai_msg]:
    for mode,event in graph.stream({"messages": [msg]},stream_mode=["updates", "values"]):
        if mode == "updates":
            messages = event["tools"]["messages"]
        else:
            messages = event["messages"]
        print(mode, len(messages), [type(msg).__name__ for msg in messages])
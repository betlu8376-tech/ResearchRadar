import os
from typing import TypedDict, Annotated

import httpx
from langchain_core.messages import AnyMessage
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import add_messages

from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import HumanMessage,AIMessage,ToolMessage


from research_radar.tools import search_papers, get_paper_by_id,search_online_papers,list_online_sources
from langgraph.errors import GraphRecursionError

class PaperState(TypedDict):
    messages: Annotated[list[AnyMessage], add_messages]



model=ChatDeepSeek(model="deepseek-flash",
                   api_key=os.getenv("DEEPSEEK_API_KEY"),
                   extra_body = {"thinking":{"type":"disabled"}}
                   )
tools = [search_papers, get_paper_by_id,search_online_papers,list_online_sources]
model_with_tools=model.bind_tools(tools)


def call_model(state: PaperState) -> dict:
    ai_msg=model_with_tools.invoke(state["messages"])
    return {"messages": [ai_msg]}

builder = StateGraph(PaperState)
# tool_node=ToolNode(tools)
tool_node = ToolNode(
    tools,
    handle_tool_errors=(ValueError, httpx.HTTPError)
)

builder.add_node("model",call_model)
builder.add_node("tools",tool_node)

builder.add_edge(START,"model")
builder.add_conditional_edges("model",tools_condition)
builder.add_edge("tools","model")

graph = builder.compile()






def main() -> None:
    question=input("输入问题：").strip()
    if not question:
        return

    state = {"messages":HumanMessage(content=question)}

    config = {"recursion_limit": 6}
    try:
        result = graph.invoke(state,config=config)
    except GraphRecursionError as e:
        print(f"{e}:超过最大执行步数")
        return
    for msg in result["messages"]:
        msg.pretty_print()



if __name__ == "__main__":
    main()

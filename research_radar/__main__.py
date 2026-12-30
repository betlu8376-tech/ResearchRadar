"""离线自检，显示当前环境和样本目录。"""

import json
from importlib.metadata import version
from pathlib import Path

from langchain_core.tools import tool
from langgraph.graph import MessagesState
from langgraph.prebuilt import ToolNode


def main() -> None:
    print(f"ResearchRadar | langchain-core {version('langchain-core')} | langgraph {version('langgraph')}")
    print("可用组件", ", ".join(obj.__name__ for obj in (tool, MessagesState, ToolNode)))
    sample = Path(__file__).resolve().parent.parent / "examples" / "papers.json"
    papers = json.loads(sample.read_text(encoding="utf-8"))
    print(f"本地样本共 {len(papers)} 篇，按首次提交日期排列")
    for paper in papers:
        print(f"{paper['submitted']}  {paper['arxiv_id']}v{paper['version']}  {paper['title']}")


if __name__ == "__main__":
    main()

from langchain_core.tools import tool
import json
from pathlib import Path
from research_radar.search_client import search_online_papers as search_online
from research_radar.sources import get_enabled_sources


@tool
def search_papers(keywords: list[str], limit: int = 3) -> list[dict]:
    """根据多个中英文关键词检索本地科研论文，优先返回标题匹配关键词数量更多的论文，匹配数量相同时按发表年份降序排列。"""
    clean_keywords = {
        keyword.strip().lower()
        for keyword in keywords
        if keyword.strip()
    }
    if not clean_keywords:
        raise ValueError("keywords is empty")
    if limit <= 0:
        raise ValueError("limit must be positive")

    papers_json=load_papers()
    matched_papers=[]
    for paper in papers_json:
        paper_title=paper["title"].lower()
        match_count = sum(
            keyword in paper_title for keyword in clean_keywords
        )
        if match_count:
            matched_papers.append(paper.copy())
            matched_papers[-1]["match_count"] = match_count
    matched_papers = sorted(matched_papers, key=lambda p: (p["match_count"], p["year"]),reverse=True)
    return matched_papers[:limit]


def load_papers() -> list[dict]:
    file_path = Path(__file__).parent.parent / "data" / "papers.json"
    text = file_path.read_text(encoding="utf-8")
    papers_json = json.loads(text)
    return papers_json

@tool
def get_paper_by_id(paper_id: str) -> dict | None:
    """找到与论文标号paper_id匹配的论文"""
    paper_id = paper_id.strip().lower()
    if not paper_id:
        raise ValueError("id is empty")
    paper_json=load_papers()
    for paper in paper_json:
        if paper["paper_id"] == paper_id:
            return paper
    return None


@tool
def search_online_papers(source_id: str,query: str,limit: int = 5) -> list[dict]:
    """用于在线检索学术论文。source_id 表示数据源编号。query 表示检索内容。limit 表示返回论文数量。返回论文标题、年份、DOI、网址和来源。
    当用户没有明确指定数据源时，先使用 list_online_sources 查询可用数据源，再选择合适的数据源进行检索。"""
    papers = search_online(source_id, query, limit)
    return papers


@tool
def list_online_sources() -> list[dict]:
    """查询当前可用于在线论文检索的数据源，
    当用户未指定数据源时，优先调用此工具。
    返回数据源编号、名称和类型。
    """
    enabled_sources = get_enabled_sources()
    source_list=[]
    for source in enabled_sources:
        if source["type"] != "api" or not source["field_mapping"]:
            continue
        source_dict={}
        source_dict["source_id"]=source["source_id"]
        source_dict["name"]=source["name"]
        source_dict["type"]=source["type"]
        source_list.append(source_dict)
    return source_list


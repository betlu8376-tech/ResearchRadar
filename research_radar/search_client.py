import httpx

from research_radar.sources import get_source_by_id


def build_params(source: dict, query: str, limit: int) -> dict:
    query = query.strip()
    if not query:
        raise ValueError("query is required")
    if limit <= 0:
        raise ValueError("limit must be positive")
    params = source["fixed_params"].copy()
    params[source["query_param"]] = query
    params[source["limit_param"]] = limit
    return params

def request_papers(source: dict, query: str, limit: int) -> httpx.Response:
    if source["type"] != "api":
        raise ValueError("only api supported")
    if not source["enabled"]:
        raise ValueError("source must be enabled")
    url = source["url"]
    params = build_params(source, query, limit)
    response = httpx.get(url, params=params,timeout=10)
    response.raise_for_status()
    return response

# response (httpx.Response)
# │
# ├── status_code     状态码
# │   └── 200
# │
# ├── headers         响应头
# │   ├── content-type: application/json
# │   └── ...
# │
# ├── url             请求网址
# │
# ├── request         原始请求对象
# │
# ├── content         响应正文（bytes）
# │
# ├── text            响应正文（str）
# │
# ├── json()          将响应正文解析为 Python 对象
# │
# └── raise_for_status()   检查 HTTP 状态码


def get_by_path(data: dict|list, path: list[str|int]):
    current=data
    for key in path:
        try:
            current = current[key]
        except (KeyError, IndexError, TypeError):
            return None
    return current

def parse_papers(source: dict, data: dict | list) -> list[dict]:
    papers = []
    items = get_by_path(data, source["results_path"])
    if not isinstance(items, list):
        raise ValueError("items must be a list")
    for item in items:
        if not isinstance(item, dict) or not item:
            continue
        paper ={}
        for field, path in source["field_mapping"].items():
            paper[field] = get_by_path(item, path)
        paper["source"] = source["source_id"]
        papers.append(paper)
    return papers

def search_online_papers(source_id: str,query: str,limit: int = 10) -> list[dict]:
    source = get_source_by_id(source_id)
    if source is None:
        raise ValueError("source id not found")
    response = request_papers(source, query, limit)
    data = response.json()
    papers = parse_papers(source, data)
    return papers


def deduplicate_papers(papers: list[dict]) -> list[dict]:
    """优先按 DOI 去重，无 DOI 时按标题和年份去重。保留首次出现及信息不足的记录。"""
    seen_ids = set()
    unique_papers = []
    prefixes = ("doi:", "https://doi.org/", "http://doi.org/")

    for paper in papers:
        doi = (paper.get("doi") or "").strip().lower()
        for prefix in prefixes:
            doi = doi.removeprefix(prefix).strip()

        if doi:
            key = ("doi", doi)
        else:
            title = " ".join((paper.get("title") or "").lower().split())
            year = str(paper.get("year") or "").strip()
            if not title or not year:
                unique_papers.append(paper)
                continue
            key = ("title_year", title, year)

        if key in seen_ids:
            continue
        seen_ids.add(key)
        unique_papers.append(paper)

    return unique_papers






if __name__ == "__main__":
    source = get_source_by_id("crossref")
    try:

        papers =search_online_papers(source_id="crossref", query="MBSE satellite", limit=10)
    except httpx.ReadTimeout:
        print("读取超时，请稍后重试")
    else:
        for paper in papers:
            print(paper)

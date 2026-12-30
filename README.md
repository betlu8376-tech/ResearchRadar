# ResearchRadar · 科研论文追踪助手

目标是回答一个会反复出现的问题。**从上次阅读到现在，关注的研究方向出现了哪些新论文和修订稿？哪些值得优先阅读，证据在哪里？**

首个专题选用大语言模型与 Agent 的记忆机制。当前可离线查看 6 篇真实论文的样本目录。自动追踪、模型分析和周报均为后续开发目标。

## 启动

在项目根目录打开 PowerShell。已有依赖时运行 `python -m research_radar`。本地启动不需要密钥、旧项目或网络。

新环境可用 Python 3.13 安装第一阶段依赖。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m research_radar
```

## 第一课 · 从检索工具到 ToolNode

在 [research_radar/tools.py](research_radar/tools.py) 中用 `@tool` 定义 `search_papers(keyword: str, limit: int = 3) -> list[dict]`。先实现一个可独立调用的工具，后续用它学习 LangGraph 如何把多条工具请求转换成带调用 ID 的结果。

1. 写清工具说明。用 `Path(__file__).resolve().parent.parent` 定位根目录，读取 [examples/papers.json](examples/papers.json)。文件是 UTF-8 编码的 JSON 数组。可以参考 [启动入口](research_radar/__main__.py)。
2. 只对英文标题做子串匹配，忽略大小写和关键词两端的空白。空白关键词或非正的 limit 抛出 `ValueError`。无匹配时返回空列表。
3. 按 `submitted` 从新到旧排列，最后截取前 limit 篇，返回完整记录。样本有意按从旧到新保存。
4. 用 `search_papers.invoke({"keyword": "memory", "limit": 2})` 检查结果，先不调用模型。

| 关键词 | limit | 预期结果（按顺序） |
| --- | --- | --- |
| `memory` | 2 | A-MEM、LongMemEval |
| ` MEMORY ` | 3 | A-MEM、LongMemEval、MemoryBank |
| `MemGPT` | 3 | MemGPT |
| `robotics` | 3 | 空列表 |

思考题　MemGPT 研究记忆管理，为什么第一条查询找不到它？这将成为后续比较关键词检索和语义检索的例子。

## 开发路线

| 阶段 | 动手成果 | 验收方式 |
| --- | --- | --- |
| 1. 本地检索 | 用 LangChain Tools 封装标题检索和按编号查询，接入 ToolNode 与 MessagesState | 同一轮两次请求的结果能按各自的调用 ID 对应 |
| 2. 增量追踪 | 从 [arXiv API](https://info.arxiv.org/help/api/user-manual.html) 获取指定主题的元数据，用 SQLite 保存查询和论文版本 | 重复同步不会重复收录，旧编号的新版本归为修订稿 |
| 3. 阅读与比较 | LangGraph 控制检索与回答，Pydantic 约束输出，RAG 提供原文证据 | 把作者结论、助手推断和证据不足分开，链接能追溯到论文版本 |
| 4. 个人周报 | 按主题保存已读与收藏状态，生成人工确认的 Markdown 阅读清单 | 再次运行时能区分新论文、已读论文和新修订 |
| 5. 工程交付 | 补充检索评测、FastAPI、MCP 和 Docker | 能复现检索结果并核对引用、重复率和成本 |

## 样本来源

这是一组固定的教学样本，不代表近期论文榜单。表中链接指向样本采用的 arXiv 版本。`submitted` 是首次提交日期，`version` 是本次收录的版本号。`note_zh` 是根据论文摘要整理的中文学习笔记，仅供筛选参考。正式报告应回到论文核对结论。

- [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366v4)
- [Generative Agents: Interactive Simulacra of Human Behavior](https://arxiv.org/abs/2304.03442v2)
- [MemoryBank: Enhancing Large Language Models with Long-Term Memory](https://arxiv.org/abs/2305.10250v3)
- [MemGPT: Towards LLMs as Operating Systems](https://arxiv.org/abs/2310.08560v2)
- [LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory](https://arxiv.org/abs/2410.10813v2)
- [A-MEM: Agentic Memory for LLM Agents](https://arxiv.org/abs/2502.12110v11)

本地数据库、下载的文档和生成的报告可分别放在已忽略的 `data/` 和 `reports/` 目录中。不要提交 API 密钥。

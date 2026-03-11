# 知识图谱爬虫（灵长类动物）

本目录提供一个轻量级 Python 爬虫，用于从公开网站（默认使用维基百科页面作为种子）抓取关于灵长类动物的结构化信息，并生成知识图谱（三元组）。

主要功能
- 根据种子 URL 列表抓取页面
- 从页面抽取：学名、属/科/目、分布/栖息地、食性、行为、保护状况等信息
- 生成三元组（subject, predicate, object）并导出为 CSV、JSON 和 GraphML（可导入 Neo4j/NetworkX）
- 遵守 robots.txt、添加 User-Agent、支持限速（延迟）与最大页面数设置

注意事项
- 请遵守目标网站的 robots.txt 与使用条款；本脚本仅作研究/学习用途。对于商业或大规模抓取，请先取得网站授权。
- 由于网页结构差异，抽取基于经验规则，不能保证对所有页面都完美提取。建议先针对少量页面测试并根据目标网站微调解析规则。

依赖
- Python 3.8+
- 在 `knowledge-graph/requirements.txt` 中列出依赖：`requests`, `beautifulsoup4`, `networkx`, `tqdm`, `python-dateutil`。

快速运行
1. 创建虚拟环境并安装依赖：

```bash
cd knowledge-graph
python -m venv .venv
# Windows
.\.venv\Scripts\activate
# macOS / Linux
# source .venv/bin/activate
pip install -r requirements.txt
```

2. 运行爬虫（示例）：

```bash
python scrape_primates.py --seeds https://en.wikipedia.org/wiki/Primate --max-pages 30 --delay 1.5
```

输出
- `triples.csv`：三元组 CSV (subject,predicate,object,source_url)
- `triples.json`：JSON 格式的三元组
- `graph.graphml`：NetworkX 导出的 GraphML，适合在 Gephi/Neo4j 导入

扩展建议
- 使用更强的 NLP（spaCy / transformers）做实体识别与关系抽取
- 增加对特定数据库（IUCN、GBIF、Encyclopedia of Life）的结构化 API 抓取，以拓展知识面

如需我把脚本改为抓取指定站点或直接生成 Neo4j 导入 CSV，请回复说明目标站点与需求。
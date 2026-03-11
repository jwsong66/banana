# Primate Ontology

本文件夹包含灵长类动物本体草案，用于统一本项目中物种、栖息地、行为和饮食等概念。

核心文件：

- `ontology.json`：机器可读的本体描述（classes / properties / examples）。
- `ontology.ttl`：Turtle 格式的简化 OWL 草案，便于在 RDF 工具中加载。
- `backend/ontology_loader.py`：加载 `ontology.json` 的 Python 辅助模块。
- `backend/app_ontology.py`：提供一个最小 Flask 服务示例，暴露 `/api/ontology` 接口以返回本体 JSON。

使用说明：

1. 安装依赖（推荐在虚拟环境中）：

```bash
python -m pip install -r backend/requirements.txt
```

2. 运行 Flask 本体服务（快速查看）：

```bash
python backend/app_ontology.py
```

3. 在前端或后端的 KG 导入脚本中引用 `knowledge-graph/ontology.json` 来进行字段映射与验证。

下一步可以：
- 将本体扩展为 OWL/SHACL 验证规则；
- 添加导入脚本把现有 triples 导入 Neo4j；
- 增加 QA / 推荐时的本体驱动提示。

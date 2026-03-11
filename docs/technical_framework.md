**技术框架图 — 香蕉大冒险（知识图谱 + 游戏化学习）**

本文件包含两种可渲染格式：Mermaid（便于在 mermaid.live 或 VSCode 插件查看）和 PlantUML（便于生成 PNG/SVG）。可根据需要渲染或导出为图像文件。

---

## Mermaid 图（系统架构概览）

```mermaid
flowchart TD
  subgraph Frontend
    A1[Vue.js SPA]
    A2[Phaser 游戏画布]
    A3[G6 图谱可视化]
  end

  subgraph Edge
    B1[Nginx / API Gateway]
  end

  subgraph Backend
    C1[Flask API / FastAPI]
    C2[Auth / Rate Limit]
    C3[Worker: Celery]
  end

  subgraph Services
    D1[Neo4j (Knowledge Graph)]
    D2[RDFlib 本地验证服务]
    D3[MySQL / 用户数据]
    D4[Redis (Session, Cache)]
    D5[Search / NLP (jieba / BERT)]
    D6[Object Storage (media, assets)]
  end

  subgraph Infra
    E1[Docker / docker-compose]
    E2[GitHub Actions CI]
    E3[CDN]
  end

  A1 -->|REST / WebSocket| B1
  A2 -->|Game events| B1
  A3 -->|Graph queries| B1

  B1 --> C1
  C1 --> C2
  C1 --> C3

  C1 -->|Cypher / Bolt| D1
  C1 -->|SPARQL / RDF| D2
  C1 -->|SQL| D3
  C1 -->|Cache| D4
  C1 -->|NLP API| D5
  C1 -->|Upload| D6

  C3 --> D4
  C3 --> D1
  C3 --> D6

  E1 --> C1
  E2 --> E1
  E3 --> A1

  classDef infra fill:#f9f,stroke:#333,stroke-width:1px;
  class E1,E2,E3 infra;
```

---

## PlantUML（组件图，便于导出高质量图片）

```plantuml
@startuml
package "Frontend" {
  [Vue.js SPA]
  [Phaser Game]
  [G6 Visualiser]
}

package "Edge" {
  [Nginx / API Gateway]
}

package "Backend" {
  [Flask API]
  [Auth Service]
  [Celery Workers]
}

package "Services" {
  [Neo4j]
  [RDFlib Service]
  [MySQL]
  [Redis]
  [NLP: BERT/jieba]
  [Object Storage]
}

package "Infra" {
  [Docker]
  [GitHub Actions]
  [CDN]
}

[Vue.js SPA] --> [Nginx / API Gateway]
[Phaser Game] --> [Nginx / API Gateway]
[G6 Visualiser] --> [Nginx / API Gateway]

[Nginx / API Gateway] --> [Flask API]
[Flask API] --> [Neo4j]
[Flask API] --> [RDFlib Service]
[Flask API] --> [MySQL]
[Flask API] --> [Redis]
[Flask API] --> [NLP: BERT/jieba]
[Flask API] --> [Object Storage]

[Flask API] --> [Celery Workers]
[Celery Workers] --> [Neo4j]
[Celery Workers] --> [Object Storage]

[Docker] --> [Flask API]
[GitHub Actions] --> [Docker]
[CDN] --> [Vue.js SPA]

@enduml
```

---

## 说明与渲染建议
- **渲染 Mermaid**: 复制 Mermaid 部分到 https://mermaid.live/ 在线渲染，或在 VSCode 安装 `Markdown Preview Mermaid` / `Mermaid Preview` 插件直接预览。
- **渲染 PlantUML**: 在 VSCode 安装 `PlantUML` 插件，或使用 https://plantuml.com/zh/ 生成 PNG/SVG；也可用 GitHub Actions 自动导出。
- **自定义建议**: 如果需要更细的分层（如拆分“推荐服务”、“问答服务”、“采集流水线”），我可以在该文件中补充扩展视图或导出高分辨率 PNG。

文件位置：docs/technical_framework.md

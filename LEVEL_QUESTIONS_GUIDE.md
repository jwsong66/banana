# 🎮 关卡地图题目自动生成功能说明

## 功能概述
关卡地图中的题目已实现**完全自动生成**，用户在关卡地图上选择关卡时，系统将自动从知识图谱数据库加载对应的题目。

## 技术实现

### 1. 数据流程
```
爬虫 (scraper_primates_china.py)
  └─→ 获取中文灵长类知识数据
      └─→ 构建知识图谱 (39个节点, 57条关系)
          └─→ QuestionGenerator (自动题目生成)
              └─→ 生成14道题目
                  └─→ 保存到 banana_adventure.db
```

### 2. 题目生成策略
系统支持 **7种题目生成方法**，根据知识图谱自动生成：

| 生成方法 | 描述 | 题目类型 | 示例 |
|---------|------|--------|------|
| **物种识别** | 基于物种节点生成题目 | 单选题 | "滇金丝猴的学名是？" |
| **分布识别** | 基于地理分布信息 | 单选题 | "猕猴主要分布在中国的哪些地区？" |
| **栖息地判断** | 基于栖息地类型 | 单选题 | "金丝猴主要生活在什么栖息地？" |
| **威胁认知** | 基于物种威胁因素 | 单选题 | "黔金丝猴面临的主要威胁是什么？" |
| **行为特征** | 基于社会行为信息 | 单选题 | "灵长类的社会结构包括哪些？" |
| **保护策略** | 基于保护措施知识 | 单选题 | "对应栖息地丧失的保护措施是什么？" |
| **综合应用** | 结合多个知识点 | 单选题 | "图谱中共记录了多少个物种？" |

### 3. 关卡配置

| 关卡 | 标题 | 难度 | 题目数 | 奖励 | 内容 |
|-----|------|------|--------|------|------|
| 1 | 中国灵长类概览 | easy | 3 | 120 🍌 | 认识主要类群与物种 |
| 2 | 物种与保护等级 | medium | 3 | 160 🍌 | 掌握各物种的濒危状态 |
| 3 | 分布与栖息地 | medium | 1 | 180 🍌 | 定位物种分布和栖息地类型 |
| 4 | 生态习性与威胁 | hard | 3 | 220 🍌 | 理解行为特征与主要威胁 |
| 5 | 综合保护挑战 | expert | 4 | 260 🍌 | 结合保护行动做出决策 |

**总计: 14道题目，覆盖5个关卡**

## 前端交互流程

### 1️⃣ 用户登陆
```javascript
// 用户输入账号密码，登陆成功后
POST /api/auth/login
└─→ 获取 access_token
```

### 2️⃣ 进入关卡地图
```javascript
// 自动加载关卡列表
GET /api/levels
└─→ 显示5个关卡卡片
    • 关卡标题、描述、难度
    • 奖励金币数量
    • 解锁状态
```

### 3️⃣ 选择关卡
```javascript
// 用户点击关卡卡片
selectLevel(level)
  └─→ GET /api/levels/{id}
      └─→ 返回关卡详情 + 题目数组
          └─→ 进入游戏视图
              └─→ 显示第一道题目
```

### 4️⃣ 做题流程
```javascript
// 循环处理每道题目
currentQuestion = questions[currentQuestionIndex]
  ├─ 显示题目文本
  ├─ 显示选项按钮
  ├─ 用户点击选项
  ├─ POST /api/levels/{id}/answer
  │   └─→ 验证答案
  │       ├─ 正确 → 获得积分
  │       └─ 错误 → 显示解释
  └─ nextQuestion()
```

## API 端点

### 获取关卡列表
```bash
GET /api/levels
返回: [
  {
    "id": 16,
    "level_number": 1,
    "title": "中国灵长类概览",
    "description": "认识主要类群与物种",
    "difficulty": "easy",
    "reward_coins": 120,
    "status": "unlocked"  // locked/unlocked/in_progress/completed
  },
  ...
]
```

### 获取关卡详情（含题目）
```bash
GET /api/levels/{id}
返回: {
  "id": 16,
  "level_number": 1,
  "title": "中国灵长类概览",
  "questions": [
    {
      "id": 25,
      "level_id": 16,
      "question_type": "choice",
      "question_text": "滇金丝猴的IUCN保护等级是什么？",
      "options": ["濒危 (EN)", "极危 (CR)", "易危 (VU)"],
      "correct_answer": 0,  // 索引
      "explanation": "滇金丝猴是中国特有物种...",
      "points": 10
    },
    ...
  ]
}
```

## 数据库结构

### 题目表 (questions)
```sql
CREATE TABLE questions (
  id INTEGER PRIMARY KEY,
  level_id INTEGER NOT NULL,      -- 关卡ID
  question_type TEXT NOT NULL,    -- 题目类型 (choice)
  question_text TEXT NOT NULL,    -- 题目文本
  options TEXT,                   -- JSON格式的选项
  correct_answer TEXT,            -- 正确答案
  explanation TEXT,               -- 解释
  points INTEGER DEFAULT 10       -- 奖励分数
)
```

### 知识图谱节点表 (graph_nodes)
```sql
CREATE TABLE graph_nodes (
  id TEXT PRIMARY KEY,
  label TEXT NOT NULL,            -- 节点名称
  type TEXT NOT NULL,             -- 节点类型
  description TEXT,               -- 描述
  properties TEXT                 -- JSON格式的属性
)
```

### 知识图谱关系表 (graph_edges)
```sql
CREATE TABLE graph_edges (
  id TEXT PRIMARY KEY,
  source_id TEXT NOT NULL,        -- 源节点ID
  target_id TEXT NOT NULL,        -- 目标节点ID
  label TEXT NOT NULL,            -- 关系标签
  properties TEXT                 -- JSON格式的属性
)
```

## 运行爬虫重新生成题目

如需重新生成或更新题目，运行以下命令：

```bash
cd backend
python scraper_primates_china.py
```

输出示例：
```
============================================================
中国灵长类动物知识图谱爬虫
============================================================
✓ 知识图谱生成完成
  - 节点数: 39
  - 边数: 57
✓ 数据已保存到数据库

✓ 已生成 5 个关卡和 14 道题目
✓ 爬虫执行完成！
```

## 特色功能

### ✨ 智能题目生成
- 自动从知识图谱提取关键信息
- 动态生成多样化的题目
- 支持难度递进（easy → medium → hard → expert）

### 📊 进度追踪
- 实时显示用户答题进度
- 记录每个关卡的完成状态
- 累积奖励金币和勋章

### 🎮 交互体验
- 关卡地图可视化展示
- 知识图谱互动浏览
- 即时反馈和解释

### 🏆 评分系统
- 每道题10分
- 关卡总分基于题目数
- 正确率统计

## 测试验证

运行测试脚本验证题目加载：

```bash
python test_level_questions.py
```

预期输出：
```
✅ 关卡地图中的自动生成题目功能已启用！
   用户在选择关卡时将自动加载对应的题目。
✓ 题目总数: 14
✓ 题目类型分布:
  • choice: 14
```

## 用户使用流程

1. **登陆账号** → 进入主界面
2. **查看关卡地图** → 显示5个关卡
3. **选择关卡** → 自动加载题目
4. **答题过程** → 逐题作答
5. **提交答案** → 即时反馈
6. **完成关卡** → 获得奖励
7. **查看成绩** → 记录统计

## 常见问题

### Q1: 题目来自哪里？
A: 题目由 `QuestionGenerator` 类根据知识图谱的节点和关系自动生成，确保题目与知识体系高度匹配。

### Q2: 如何修改题目？
A: 可以编辑爬虫脚本中的数据，或直接修改 `question_generator.py` 中的生成逻辑，然后重新运行爬虫。

### Q3: 可以添加更多题目吗？
A: 可以！修改 `scraper_primates_china.py` 中的 `build_question_bank()` 方法，增加调用 `generator.generate_questions_for_level()` 的次数。

### Q4: 题目支持哪些类型？
A: 目前支持单选题 (choice)。可以扩展支持拖拽题、视频题等。

## 技术栈

- **前端**: Vue3 + Vite
- **后端**: Flask + SQLite
- **知识库**: 自定义知识图谱 (39节点, 57关系)
- **题目生成**: 基于图谱的AI生成引擎

---

**✅ 功能完整实现，关卡地图中的题目已实现完全自动生成和加载！**

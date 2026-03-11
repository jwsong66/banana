# 🍌 香蕉大冒险 - 完整游戏化学习系统使用指南

## 📋 系统概述

**香蕉大冒险**是一个完整的游戏化学习平台，用户扮演小猿猴，通过闯过五个精心设计的关卡，成为"灵长类知识守护者"。

### ✨ 核心功能

#### 1. 用户账户与管理 ✅
- ✓ 邮箱/用户名密码注册
- ✓ 用户登录验证
- ✓ 查看/修改个人信息（头像、昵称）
- ✓ 等级与经验值系统

#### 2. 知识图谱探索 🚧
- ⏳ Neo4j 知识图谱集成（计划中）
- ⏳ 全局视图浏览、缩放、拖拽
- ⏳ 节点详情查看与关系展示
- ⏳ 搜索与路径查询功能

#### 3. 游戏化学习 ✅
- ✓ 五大主题关卡系统
- ✓ 星球地图可视化
- ✓ 多种题型支持（选择题、拖拽排序题、视频题、音频题）
- ✓ 即时判题与知识反馈
- ✓ 自动解锁下一关卡
- ✓ 进度追踪与统计

#### 4. 成长与激励系统 ✅
- ✓ 香蕉币积分系统
- ✓ 电子勋章收集
- ✓ 个人成就展示
- ✓ 头像商店兑换系统
- ✓ 闯关进度可视化

#### 5. 后台管理 ⏳
- ⏳ 管理员系统（计划中）
- ⏳ 知识图谱管理
- ⏳ 题目与关卡配置

#### 6. 个性化推荐 ⏳
- ⏳ 行为数据分析（计划中）
- ⏳ 学习路径推荐
- ⏳ 薄弱点识别

---

## 🚀 快速开始

### 1. 启动后端服务

```powershell
cd backend
python app_game.py
```

**后端信息:**
- 地址: http://localhost:5000
- 数据库: `banana_adventure_game.db`
- 默认账号: `admin` / `admin123`

### 2. 启动前端（待更新）

```powershell
cd frontend
npm run dev
```

**注意:** 前端代码需要使用新的 `AppGame.vue` 替换现有的 `App.vue`

### 3. 访问系统

打开浏览器访问: http://localhost:3000

---

## 🎮 游戏玩法

### 第一步：注册/登录

1. 点击"注册"按钮
2. 填写用户名（至少3个字符）、邮箱、密码（至少6个字符）
3. 或使用测试账号登录: `admin` / `admin123`

### 第二步：探索星球地图

登录后进入星球地图，查看五大关卡：

| 关卡 | 名称 | 主题 | 难度 | 奖励 |
|------|------|------|------|------|
| 1 | 🌟 灵长类起源 | 探索灵长类起源与演化 | 简单 | 🍌100 |
| 2 | 🐵 猴类王国 | 了解各种猴类特征习性 | 中等 | 🍌150 |
| 3 | 🦍 猿类家族 | 认识大猿和小猿区别 | 中等 | 🍌200 |
| 4 | 🧬 人类演化 | 追溯人类演化历史 | 困难 | 🍌300 |
| 5 | 🏆 知识守护者 | 综合挑战最终考验 | 专家 | 🍌500 |

### 第三步：挑战关卡

1. 点击已解锁的关卡（第一关默认解锁）
2. 阅读题目，选择/拖拽/观看媒体
3. 提交答案，查看反馈与知识解释
4. 答对获得香蕉币，答错也能学到知识
5. 完成所有题目，通过关卡（正确率≥60%）

### 第四步：收集奖励

- **香蕉币**: 每道题根据难度获得 5-20 个香蕉币
- **勋章**: 每通过一关获得一枚勋章
- **解锁**: 通过当前关卡后自动解锁下一关

### 第五步：个性化装扮

访问头像商店，使用香蕉币购买喜欢的头像：

| 头像 | 价格 | 稀有度 |
|------|------|--------|
| 小猴子 | 🍌0 | 普通 |
| 黑猩猩 | 🍌50 | 普通 |
| 大猩猩 | 🍌100 | 罕见 |
| 长臂猿 | 🍌150 | 稀有 |
| 金丝猴 | 🍌200 | 史诗 |
| 知识守护者 | 🍌1000 | 传说 |

---

## 📊 数据库结构

### 核心表结构

#### 1. users - 用户表
```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    nickname TEXT,
    avatar TEXT DEFAULT 'default_monkey.png',
    banana_coins INTEGER DEFAULT 0,
    level INTEGER DEFAULT 1,
    exp INTEGER DEFAULT 0,
    unlocked_levels TEXT DEFAULT '[]',
    badges TEXT DEFAULT '[]',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
```

#### 2. levels - 关卡表
```sql
CREATE TABLE levels (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level_number INTEGER UNIQUE NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    theme TEXT,
    difficulty TEXT DEFAULT 'easy',
    unlock_requirement TEXT,
    reward_coins INTEGER DEFAULT 100,
    badge_id INTEGER,
    is_active BOOLEAN DEFAULT 1,
    created_at TEXT NOT NULL
);
```

#### 3. questions - 题目表
```sql
CREATE TABLE questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level_id INTEGER NOT NULL,
    question_type TEXT NOT NULL,  -- choice, drag, video, audio
    question_text TEXT NOT NULL,
    options TEXT,  -- JSON 数组
    correct_answer TEXT NOT NULL,
    explanation TEXT,
    media_url TEXT,
    media_type TEXT,
    points INTEGER DEFAULT 10,
    difficulty TEXT DEFAULT 'medium',
    order_index INTEGER DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    created_at TEXT NOT NULL,
    FOREIGN KEY (level_id) REFERENCES levels (id)
);
```

#### 4. user_answers - 答题记录表
```sql
CREATE TABLE user_answers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    question_id INTEGER NOT NULL,
    level_id INTEGER NOT NULL,
    user_answer TEXT NOT NULL,
    is_correct BOOLEAN NOT NULL,
    points_earned INTEGER DEFAULT 0,
    time_spent INTEGER,
    answered_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id),
    FOREIGN KEY (question_id) REFERENCES questions (id),
    FOREIGN KEY (level_id) REFERENCES levels (id)
);
```

#### 5. badges - 勋章表
```sql
CREATE TABLE badges (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    icon_url TEXT,
    requirement TEXT,
    rarity TEXT DEFAULT 'common',  -- bronze, silver, gold, diamond
    created_at TEXT NOT NULL
);
```

#### 6. avatars - 头像商店表
```sql
CREATE TABLE avatars (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    image_url TEXT NOT NULL,
    price INTEGER DEFAULT 0,
    rarity TEXT DEFAULT 'common',  -- common, uncommon, rare, epic, legendary
    is_available BOOLEAN DEFAULT 1,
    created_at TEXT NOT NULL
);
```

---

## 🔌 API 接口文档

### 认证接口

#### POST /api/auth/register
注册新用户

**请求体:**
```json
{
  "username": "player01",
  "email": "player@example.com",
  "password": "password123",
  "nickname": "冒险猴"
}
```

**响应:**
```json
{
  "message": "注册成功",
  "token": "xxxxx",
  "user_info": {
    "id": "user_id",
    "username": "player01",
    "nickname": "冒险猴",
    "banana_coins": 0
  }
}
```

#### POST /api/auth/login
用户登录

**请求体:**
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**响应:**
```json
{
  "message": "登录成功",
  "token": "xxxxx",
  "user_info": {
    "id": "user_id",
    "username": "admin",
    "banana_coins": 1000,
    "unlocked_levels": [1, 2, 3]
  }
}
```

### 关卡接口

#### GET /api/levels
获取所有关卡列表

**响应:**
```json
[
  {
    "id": 1,
    "level_number": 1,
    "title": "🌟 灵长类起源",
    "description": "探索灵长类动物的起源与演化",
    "theme": "evolution",
    "difficulty": "easy",
    "reward_coins": 100,
    "status": "unlocked",
    "progress": {
      "correct": 3,
      "total": 5
    }
  }
]
```

#### GET /api/levels/{id}
获取关卡详情（包含题目列表）

**响应:**
```json
{
  "id": 1,
  "title": "🌟 灵长类起源",
  "questions": [
    {
      "id": 1,
      "type": "choice",
      "text": "灵长类动物最早出现在什么时代？",
      "options": ["白垩纪晚期", "侏罗纪中期", "三叠纪早期", "新生代早期"],
      "points": 10
    }
  ],
  "user_progress": {
    "status": "in_progress",
    "score": 30,
    "correct_answers": 3,
    "total_questions": 5
  }
}
```

#### POST /api/levels/{id}/start
开始关卡

**响应:**
```json
{
  "message": "关卡已开始",
  "status": "in_progress"
}
```

#### POST /api/levels/{id}/complete
完成关卡

**响应:**
```json
{
  "passed": true,
  "message": "恭喜通过本关！",
  "reward_coins": 100,
  "badge_earned": true,
  "next_level_unlocked": true,
  "pass_rate": 80.0
}
```

### 答题接口

#### POST /api/questions/{id}/answer
提交答案

**请求体:**
```json
{
  "answer": "白垩纪晚期",
  "time_spent": 30
}
```

**响应:**
```json
{
  "is_correct": true,
  "points_earned": 10,
  "explanation": "灵长类动物最早出现在白垩纪晚期，距今约6500万年前。"
}
```

### 用户接口

#### GET /api/users/profile
获取用户信息（需要认证）

**请求头:**
```
Authorization: Bearer {token}
```

**响应:**
```json
{
  "id": "user_id",
  "username": "admin",
  "nickname": "管理猴",
  "avatar": "default_monkey.png",
  "banana_coins": 1000,
  "level": 5,
  "exp": 2500,
  "unlocked_levels": [1, 2, 3, 4, 5],
  "badges": [1, 2, 3, 4, 5]
}
```

#### PUT /api/users/profile
更新用户信息

**请求体:**
```json
{
  "nickname": "新昵称",
  "avatar": "gorilla.png"
}
```

#### GET /api/users/stats
获取用户统计数据

**响应:**
```json
{
  "banana_coins": 1250,
  "levels_completed": 3,
  "total_answers": 45,
  "correct_answers": 38,
  "accuracy_rate": 84.4,
  "badges_earned": 3,
  "unlocked_levels": [1, 2, 3, 4]
}
```

### 激励系统接口

#### GET /api/badges
获取所有勋章列表

**响应:**
```json
[
  {
    "id": 1,
    "name": "起源探索者",
    "description": "完成第一关：灵长类起源",
    "icon_url": "badge_origin.png",
    "rarity": "bronze"
  }
]
```

#### GET /api/users/badges
获取用户已获得的勋章

**响应:**
```json
[
  {
    "id": 1,
    "name": "起源探索者",
    "earned_at": "2026-01-13T10:30:00"
  }
]
```

#### GET /api/shop/avatars
获取头像商店列表

**响应:**
```json
[
  {
    "id": 1,
    "name": "小猴子",
    "image_url": "default_monkey.png",
    "price": 0,
    "rarity": "common"
  },
  {
    "id": 2,
    "name": "黑猩猩",
    "image_url": "chimp.png",
    "price": 50,
    "rarity": "common"
  }
]
```

#### POST /api/shop/avatars/{id}/purchase
购买头像

**响应:**
```json
{
  "message": "购买成功",
  "avatar": "chimp.png",
  "remaining_coins": 950
}
```

---

## 🧪 测试指南

### 1. 测试用户注册与登录

```powershell
# 注册新用户
$body = @{
    username = "test_player"
    email = "test@example.com"
    password = "test123"
    nickname = "测试猴"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/auth/register" `
    -Method POST -ContentType "application/json" -Body $body

# 登录
$body = @{
    username = "admin"
    password = "admin123"
} | ConvertTo-Json

$response = Invoke-RestMethod -Uri "http://localhost:5000/api/auth/login" `
    -Method POST -ContentType "application/json" -Body $body

$token = $response.token
Write-Host "Token: $token"
```

### 2. 测试关卡系统

```powershell
# 获取关卡列表
$headers = @{ Authorization = "Bearer $token" }
Invoke-RestMethod -Uri "http://localhost:5000/api/levels" -Headers $headers

# 获取第一关详情
Invoke-RestMethod -Uri "http://localhost:5000/api/levels/1" -Headers $headers

# 开始第一关
Invoke-RestMethod -Uri "http://localhost:5000/api/levels/1/start" `
    -Method POST -Headers $headers
```

### 3. 测试答题流程

```powershell
# 提交第一题答案
$answer = @{
    answer = "白垩纪晚期"
    time_spent = 30
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:5000/api/questions/1/answer" `
    -Method POST -ContentType "application/json" -Body $answer -Headers $headers
```

### 4. 测试个人中心

```powershell
# 获取用户统计
Invoke-RestMethod -Uri "http://localhost:5000/api/users/stats" -Headers $headers

# 获取已获得勋章
Invoke-RestMethod -Uri "http://localhost:5000/api/users/badges" -Headers $headers
```

### 5. 测试头像商店

```powershell
# 获取商店列表
Invoke-RestMethod -Uri "http://localhost:5000/api/shop/avatars" -Headers $headers

# 购买头像
Invoke-RestMethod -Uri "http://localhost:5000/api/shop/avatars/2/purchase" `
    -Method POST -Headers $headers
```

---

## 📝 下一步开发计划

### 阶段一：完善前端（优先）
- [ ] 将 `AppGame.vue` 集成到主应用
- [ ] 安装 `vuedraggable` 实现拖拽排序题
- [ ] 添加加载动画和过渡效果
- [ ] 优化移动端响应式设计

### 阶段二：Neo4j 知识图谱
- [ ] 配置 Neo4j 数据库
- [ ] 导入灵长类知识数据（物种、演化关系）
- [ ] 实现图谱查询 API
- [ ] 使用 D3.js/Cytoscape.js 实现可视化

### 阶段三：后台管理系统
- [ ] 管理员登录与权限控制
- [ ] 关卡与题目管理界面
- [ ] 知识图谱节点编辑
- [ ] 用户数据管理

### 阶段四：个性化推荐
- [ ] 收集用户行为数据
- [ ] 实现推荐算法
- [ ] 生成个性化学习路径

---

## 🐛 常见问题

### Q1: 数据库文件在哪里？
A: `backend/banana_adventure_game.db`

### Q2: 如何重置数据库？
A: 删除 `.db` 文件后重启后端，会自动重新初始化

### Q3: 如何添加新关卡或题目？
A: 目前需要直接操作数据库，后台管理功能开发中

### Q4: 前端如何集成新界面？
A: 将 `AppGame.vue` 的内容替换到 `App.vue`，或修改 `main.js` 引入 `AppGame.vue`

### Q5: 如何查看所有 API？
A: 访问 http://localhost:5000/api/health 确认服务运行，参考本文档的 API 接口章节

---

## 📞 技术支持

如有问题，请查看：
- 后端日志输出
- 浏览器开发者工具 Console
- 数据库文件是否正常创建

---

**🎮 祝你成为真正的灵长类知识守护者！**

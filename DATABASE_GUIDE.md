# 🍌 香蕉大冒险 - 数据库版使用指南

## ✨ 新功能

### SQLite数据库持久化
- ✅ 用户数据永久保存
- ✅ 自动创建数据库文件 `banana_adventure.db`
- ✅ 会话管理（Token有效期7天）
- ✅ 密码加密存储（pbkdf2:sha256）

## 🚀 快速启动

### 1. 启动后端（带数据库）
```powershell
cd backend
python app_db.py
```

### 2. 启动前端
```powershell
cd frontend
npm run dev
```

访问：http://localhost:3000/

## 🔑 测试账号

| 用户名 | 密码 | 角色 | 香蕉币 |
|--------|------|------|--------|
| admin | admin123 | 管理员 | 1000 |
| demo | demo123 | 演示用户 | 100 |

## ✅ 功能测试

### 1. 注册新用户
1. 点击"注册"按钮
2. 填写信息：
   - 用户名：至少3个字符
   - 密码：至少6个字符
   - 邮箱：有效格式
   - 昵称：可选
3. 点击"注册"
4. **预期**：成功后自动登录

### 2. 登录
1. 点击"登录"按钮
2. 输入 `admin` / `admin123`
3. 点击"登录"
4. **预期**：显示用户信息，保存到数据库

### 3. 数据持久化验证
1. 注册一个新用户
2. **重启后端服务器**
3. 用新账号登录
4. **预期**：登录成功（数据已保存）

## 📊 API测试

### 注册
```powershell
$body = @{
    username='newuser'
    password='password123'
    email='new@example.com'
    nickname='新用户'
} | ConvertTo-Json

Invoke-RestMethod -Uri 'http://localhost:5000/api/auth/register' `
    -Method POST `
    -ContentType 'application/json' `
    -Body $body
```

### 登录
```powershell
$body = @{username='admin'; password='admin123'} | ConvertTo-Json
$response = Invoke-RestMethod -Uri 'http://localhost:5000/api/auth/login' `
    -Method POST `
    -ContentType 'application/json' `
    -Body $body

# 保存token
$token = $response.token
Write-Host "Token: $token"
```

### 获取用户信息
```powershell
$headers = @{Authorization="Bearer $token"}
Invoke-RestMethod -Uri 'http://localhost:5000/api/users/profile' `
    -Headers $headers
```

## 🗄️ 数据库结构

### users 表
```sql
CREATE TABLE users (
    id TEXT PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    nickname TEXT,
    avatar TEXT DEFAULT 'default.png',
    banana_coins INTEGER DEFAULT 100,
    unlocked_levels TEXT DEFAULT '1',
    achievements TEXT DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT
)
```

### sessions 表
```sql
CREATE TABLE sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT NOT NULL,
    token TEXT UNIQUE NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users (id)
)
```

## 🔍 数据库查看

使用SQLite工具查看数据库：
```powershell
# 安装 SQLite CLI 或使用 DB Browser for SQLite
# 数据库文件位置：backend/banana_adventure.db

# 查看所有用户
sqlite3 backend/banana_adventure.db "SELECT id, username, email, nickname FROM users;"

# 查看会话
sqlite3 backend/banana_adventure.db "SELECT user_id, token, expires_at FROM sessions;"
```

## ⚠️ 常见问题

### 注册失败
- **用户名已存在**：换一个用户名
- **邮箱已被注册**：换一个邮箱
- **密码太短**：至少6个字符
- **用户名太短**：至少3个字符

### 登录失败
- **用户名或密码错误**：检查大小写
- **网络错误**：确认后端在5000端口运行

### Token过期
- Token有效期7天
- 过期后需重新登录
- 清除localStorage并刷新页面

## 🎯 改进要点

### 已实现
- ✅ SQLite数据库持久化
- ✅ 密码加密存储
- ✅ Token会话管理
- ✅ 用户注册验证
- ✅ 错误处理和提示

### 数据持久化特性
1. **自动创建**：首次运行自动创建数据库和表
2. **默认数据**：自动创建admin和demo测试账号
3. **密码安全**：使用werkzeug的password_hash加密
4. **会话管理**：Token存储在sessions表中
5. **过期处理**：自动检查token是否过期

## 📝 与旧版本的区别

| 特性 | app_complete.py（旧） | app_db.py（新） |
|------|---------------------|----------------|
| 数据存储 | 内存（重启丢失） | SQLite数据库 |
| Token生成 | 简单JWT | 随机token + 数据库 |
| 用户持久化 | ❌ | ✅ |
| 会话管理 | 基础 | 完整（过期检查） |
| 密码加密 | ✅ | ✅ |

## 🔄 迁移指南

从旧版本迁移：
1. 停止旧的 `app_complete.py`
2. 启动新的 `app_db.py`
3. 前端无需改动（API兼容）
4. 旧账号需重新注册

---

**测试时间**: 2026年1月13日  
**版本**: v2.0.0 (数据库版)

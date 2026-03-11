# 🍌 香蕉大冒险 - 用户登录功能测试指南

## 快速启动

### 1. 启动后端服务器（Flask - 端口 5000）
```powershell
cd backend
python app_complete.py
```

### 2. 启动前端服务器（Vite - 端口 3000+）
```powershell
cd frontend
npm install
npm run dev
```

访问 Vite 输出的 URL（通常是 http://localhost:3000 或自动分配的其他端口）

## 测试账号

| 用户名 | 密码 | 角色 | 香蕉币 |
|--------|------|------|--------|
| admin | admin123 | 管理员 | 1000 |
| demo | demo123 | 演示用户 | 100 |

## 功能测试清单

### ✅ 登录功能
1. 点击导航栏"登录"按钮
2. 输入测试账号：`admin` / `admin123`
3. 点击"登录"按钮
4. **预期结果**：
   - 弹出成功提示："欢迎回来，XXX！"
   - 导航栏显示用户头像、昵称、香蕉币
   - 主页显示用户仪表盘（统计卡片）

### ✅ 注册功能
1. 点击导航栏"注册"按钮
2. 填写表单：
   - 用户名：至少3位
   - 邮箱：有效邮箱格式
   - 密码：至少6位
   - 昵称：可选
3. 点击"注册"按钮
4. **预期结果**：
   - 显示"注册成功！正在登录..."
   - 1.5秒后自动登录并关闭窗口
   - 显示用户信息

### ✅ 退出登录
1. 已登录状态下，点击导航栏"退出"按钮
2. 确认退出对话框
3. **预期结果**：
   - 显示"已退出登录"提示
   - 导航栏恢复为"登录/注册"按钮
   - 主页显示访客欢迎界面

### ✅ 后端健康检查
1. 页面加载时自动检查
2. 点击"重新检测"按钮可手动检测
3. **预期结果**：
   - 显示"后端可用：healthy @ 时间戳"
   - 或显示"后端不可用，请检查 5000 端口服务"

### ✅ 表单验证
- 用户名/密码为空时无法提交
- 注册时邮箱格式错误会提示
- 注册时密码少于6位会提示
- 加载中按钮显示"登录中..."且禁用

### ✅ 错误处理
- 错误的用户名/密码：显示"用户名或密码错误"
- 网络断开：显示"网络错误，请稍后重试"
- 后端未启动：显示连接错误

## API端点测试

### 手动测试登录接口
```powershell
# PowerShell
$body = @{username='admin'; password='admin123'} | ConvertTo-Json
Invoke-RestMethod -Uri 'http://localhost:5000/api/auth/login' -Method POST -ContentType 'application/json' -Body $body
```

**预期返回**：
```json
{
  "message": "登录成功",
  "user": {
    "id": "admin-001",
    "username": "admin",
    "email": "admin@banana.com",
    "nickname": "系统管理员",
    "banana_coins": 1000,
    "unlocked_levels": [1, 2, 3, 4, 5],
    "achievements": ["first_login", "admin_user"]
  },
  "token": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### 测试健康检查
```powershell
Invoke-RestMethod http://localhost:5000/api/health
```

**预期返回**：
```json
{
  "status": "healthy",
  "service": "banana-adventure-api",
  "timestamp": "2026-01-13 22:XX:XX",
  "uptime": "running"
}
```

## 前端技术栈
- **框架**: Vue 3 (Composition API)
- **状态管理**: Pinia
- **HTTP客户端**: Axios
- **构建工具**: Vite
- **开发代理**: Vite Proxy (`/api` → `http://localhost:5000`)

## 后端技术栈
- **框架**: Flask
- **认证**: JWT (简化版)
- **密码加密**: werkzeug.security (pbkdf2:sha256)
- **存储**: 内存数据存储（DataStore类）

## 问题排查

### 前端无法连接后端
1. 确认后端在 5000 端口运行
2. 检查浏览器控制台是否有 CORS 错误
3. 查看 Vite 终端是否显示代理错误
4. 尝试直接访问 http://localhost:5000/api/health

### 登录后刷新页面丢失状态
- 正常现象：当前实现未持久化登录状态
- 改进方向：可在 onMounted 时检查 localStorage 并自动调用 `/api/users/profile` 恢复会话

### Token 无效
- Token 默认有效期 24 小时
- 过期后需重新登录
- 检查 localStorage 中的 `access_token`

## 下一步开发建议
1. ✅ 添加路由保护（需登录才能访问某些页面）
2. ✅ 实现知识图谱可视化页面
3. ✅ 添加游戏关卡选择界面
4. ✅ 实现物种列表浏览功能
5. ✅ 添加用户个人中心页面
6. ✅ 持久化登录状态（刷新后自动恢复）

---

**测试时间**: 2026年1月13日  
**版本**: v1.0.0

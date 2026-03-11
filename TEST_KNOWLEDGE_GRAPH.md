# 知识图谱测试指南

## 问题诊断和解决

### 当前状态
- ✅ 后端服务运行正常 (http://localhost:5000)
- ✅ 前端服务运行正常 (http://localhost:3001)
- ✅ API `/api/graph` 返回24个节点和48条关系
- ✅ StarMap.vue 组件已修复和优化

### 最近修复

1. **CSS样式添加**: 为`.loading-message`添加了样式
2. **函数顺序调整**: 将`getNodeColor`和`getNodeRadius`移到`renderGraph`之前
3. **动画帧管理**: 改进了`currentAnimationFrame`的管理机制
4. **View切换处理**: 优化了`mapView`变化时的事件监听

### 测试步骤

1. **打开浏览器**
   ```
   http://localhost:3001
   ```

2. **登录**
   - 用户名: `demo`
   - 密码: `demo123`
   - 或使用 `admin` / `admin123`

3. **导航到星球地图**
   - 点击左侧菜单中的 "🗺️ 星球地图" 或主界面的地图按钮

4. **切换到知识图谱**
   - 在星球地图界面，点击顶部的 "🧠 知识图谱" 按钮
   - 应该看到：
     - 加载消息消失
     - Canvas 显示动画化的知识图谱
     - 24个彩色节点代表不同的灵长类动物概念
     - 连接节点的边显示它们之间的关系
     - 图谱自动布局，节点会动画化移动

### 预期结果

#### 成功显示
- 深色背景 (#0a0e27)
- 24个彩色节点：
  - 蓝色 (#667eea): 分类
  - 紫色 (#764ba2): 亚科
  - 粉红色 (#f093fb): 物种
  - 浅蓝色 (#4facfe): 行为
  - 青色 (#00f2fe): 认知
  - 绿色 (#43e97b): 感觉
  - 红粉色 (#fa709a): 生理
  - 黄色 (#fee140): 社会
  - 橙色 (#ff9a56): 生殖

- 48条灰色边连接节点
- 边标签显示关系类型
- 力导向算法使节点逐渐分散并稳定
- 节点在鼠标悬停时不响应（当前版本）

### 故障排除

#### 如果仍看不到图谱

1. **检查浏览器控制台** (按F12)
   - 查看是否有错误信息
   - 查看"知识图谱数据加载成功"是否显示

2. **验证API**
   ```bash
   # 在PowerShell中运行
   Invoke-WebRequest http://localhost:5000/api/graph -UseBasicParsing
   ```

3. **检查网络连接**
   - 确保http://localhost:3001和http://localhost:5000都能访问

4. **重启服务**
   ```bash
   # 停止当前服务
   # 重启后端: cd backend && python run.py
   # 重启前端: cd frontend && npm run dev
   ```

5. **清除浏览器缓存**
   - 按 Ctrl+Shift+Delete 打开清除缓存对话框
   - 选择"清除全部"或使用 Ctrl+F5 强制刷新

### 系统信息

**灵长类知识图谱数据**
- 总节点数: 24
- 总关系数: 48
- 节点类型: category, subclass, species, behavior, cognitive, sensory, physical, social, reproductive
- 关系类型: has_characteristic, contains, contains_species

**技术栈**
- 前端: Vue 3.3.4 + Vite 4.5.14 + Canvas 2D
- 后端: Flask + SQLite3
- 数据库: banana_adventure.db

### 代码检查点

如果需要调试，关键文件：
- `frontend/src/StarMap.vue` - 主要组件
- `backend/app_db.py` - API端点
- `backend/scraper_primates.py` - 数据生成脚本

### 联系信息

如有问题，请检查：
1. 终端输出是否有错误消息
2. 浏览器开发者工具的控制台
3. 后端服务是否仍在运行 (查看port 5000)

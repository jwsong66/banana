<template>
  <div class="admin-panel">
    <!-- 后台导航 -->
    <nav class="admin-navbar">
      <div class="admin-brand">
        <h1>⚙️ 管理后台</h1>
        <span class="admin-badge">Admin</span>
      </div>
      <div class="admin-nav-tabs">
        <button
          v-for="tab in tabs"
          :key="tab"
          @click="activeTab = tab"
          :class="['tab-btn', { active: activeTab === tab }]"
        >
          {{ getTabLabel(tab) }}
        </button>
      </div>
      <button @click="$emit('close')" class="close-btn">关闭后台</button>
    </nav>

    <!-- 内容区 -->
    <main class="admin-content">
      <!-- 知识图谱管理 -->
      <section v-show="activeTab === 'graph'" class="admin-section">
        <h2>📊 知识图谱管理</h2>
        
        <div class="section-tabs">
          <button
            @click="graphSubTab = 'nodes'"
            :class="['sub-tab', { active: graphSubTab === 'nodes' }]"
          >
            节点管理
          </button>
          <button
            @click="graphSubTab = 'edges'"
            :class="['sub-tab', { active: graphSubTab === 'edges' }]"
          >
            关系管理
          </button>
        </div>

        <!-- 节点管理 -->
        <div v-show="graphSubTab === 'nodes'" class="sub-section">
          <div class="form-section">
            <h3>添加节点</h3>
            <div class="form-grid">
              <input v-model="nodeForm.id" placeholder="节点ID（可选）" />
              <input v-model="nodeForm.label" placeholder="节点标签" required />
              <input v-model="nodeForm.type" placeholder="节点类型（如：species）" />
              <textarea v-model="nodeForm.description" placeholder="节点描述"></textarea>
              <button @click="addNode" class="btn-add">添加节点</button>
            </div>
          </div>

          <div class="list-section">
            <h3>节点列表 ({{ nodes.length }})</h3>
            <table class="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>标签</th>
                  <th>类型</th>
                  <th>描述</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="node in nodes" :key="node.id">
                  <td>{{ node.id }}</td>
                  <td>{{ node.label }}</td>
                  <td>{{ node.type }}</td>
                  <td>{{ node.description || '-' }}</td>
                  <td>
                    <button @click="deleteNode(node.id)" class="btn-delete">删除</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>

        <!-- 关系管理 -->
        <div v-show="graphSubTab === 'edges'" class="sub-section">
          <div class="form-section">
            <h3>添加关系</h3>
            <div class="form-grid">
              <input v-model="edgeForm.id" placeholder="关系ID（可选）" />
              <input v-model="edgeForm.source_id" placeholder="源节点ID" required />
              <input v-model="edgeForm.target_id" placeholder="目标节点ID" required />
              <input v-model="edgeForm.label" placeholder="关系标签" />
              <button @click="addEdge" class="btn-add">添加关系</button>
            </div>
          </div>

          <div class="list-section">
            <h3>关系列表 ({{ edges.length }})</h3>
            <table class="data-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>源</th>
                  <th>目标</th>
                  <th>标签</th>
                  <th>操作</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="edge in edges" :key="edge.id">
                  <td>{{ edge.id }}</td>
                  <td>{{ edge.source_id }}</td>
                  <td>{{ edge.target_id }}</td>
                  <td>{{ edge.label }}</td>
                  <td>
                    <button @click="deleteEdge(edge.id)" class="btn-delete">删除</button>
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      </section>

      <!-- 关卡管理 -->
      <section v-show="activeTab === 'levels'" class="admin-section">
        <h2>🎮 关卡管理</h2>
        
        <div class="form-section">
          <h3>添加关卡</h3>
          <div class="form-grid">
            <input v-model.number="levelForm.level_number" type="number" placeholder="关卡号（1-5）" min="1" max="5" />
            <input v-model="levelForm.title" placeholder="关卡标题" />
            <input v-model="levelForm.description" placeholder="关卡描述" />
            <select v-model="levelForm.difficulty">
              <option value="easy">简单</option>
              <option value="medium">中等</option>
              <option value="hard">困难</option>
              <option value="expert">专家</option>
            </select>
            <input v-model.number="levelForm.reward_coins" type="number" placeholder="奖励香蕉币" />
            <button @click="addLevel" class="btn-add">添加关卡</button>
          </div>
        </div>

        <div class="list-section">
          <h3>关卡列表 ({{ levels.length }})</h3>
          <table class="data-table">
            <thead>
              <tr>
                <th>关卡号</th>
                <th>标题</th>
                <th>难度</th>
                <th>奖励</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="level in levels" :key="level.id">
                <td>#{{ level.level_number }}</td>
                <td>{{ level.title }}</td>
                <td>{{ getDifficultyText(level.difficulty) }}</td>
                <td>🍌{{ level.reward_coins }}</td>
                <td>
                  <button @click="deleteLevel(level.id)" class="btn-delete">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 题目管理 -->
      <section v-show="activeTab === 'questions'" class="admin-section">
        <h2>❓ 题目管理</h2>
        
        <div class="form-section">
          <h3>添加题目</h3>
          <div class="form-grid">
            <select v-model.number="questionForm.level_id" required>
              <option value="">选择关卡</option>
              <option v-for="level in levels" :key="level.id" :value="level.id">
                {{ level.title }} (Level {{ level.level_number }})
              </option>
            </select>
            <select v-model="questionForm.question_type" required>
              <option value="choice">选择题</option>
              <option value="drag">拖拽题</option>
              <option value="video">视频题</option>
              <option value="audio">音频题</option>
            </select>
            <textarea v-model="questionForm.question_text" placeholder="题目内容" required></textarea>
            <input v-model="questionForm.options" placeholder='选项（JSON格式，如：["A","B","C"]）' />
            <input v-model="questionForm.correct_answer" placeholder="正确答案" required />
            <textarea v-model="questionForm.explanation" placeholder="解析说明"></textarea>
            <input v-model.number="questionForm.points" type="number" placeholder="分值" value="10" />
            <button @click="addQuestion" class="btn-add">添加题目</button>
          </div>
        </div>

        <div class="list-section">
          <h3>题目列表 ({{ questions.length }})</h3>
          <table class="data-table">
            <thead>
              <tr>
                <th>关卡</th>
                <th>类型</th>
                <th>题目</th>
                <th>分值</th>
                <th>操作</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="question in questions" :key="question.id">
                <td>Level {{ getLevelNumber(question.level_id) }}</td>
                <td>{{ getQuestionTypeText(question.question_type) }}</td>
                <td>{{ question.question_text.substring(0, 30) }}...</td>
                <td>{{ question.points }}</td>
                <td>
                  <button @click="deleteQuestion(question.id)" class="btn-delete">删除</button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 用户管理 -->
      <section v-show="activeTab === 'users'" class="admin-section">
        <h2>👥 用户管理</h2>
        <div class="list-section">
          <h3>用户列表 ({{ users.length }})</h3>
          <table class="data-table">
            <thead>
              <tr>
                <th>用户名</th>
                <th>邮箱</th>
                <th>香蕉币</th>
                <th>身份</th>
                <th>注册时间</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="user in users" :key="user.id">
                <td>{{ user.username }}</td>
                <td>{{ user.email }}</td>
                <td>{{ user.banana_coins }}</td>
                <td>
                  <span v-if="user.is_admin" class="badge-admin">👑 管理员</span>
                  <span v-else class="badge-user">👤 普通用户</span>
                </td>
                <td>{{ formatDate(user.created_at) }}</td>
              </tr>
            </tbody>
          </table>
        </div>
      </section>

      <!-- 统计信息 -->
      <section v-show="activeTab === 'stats'" class="admin-section">
        <h2>📈 统计信息</h2>
        <div class="stats-grid">
          <div class="stat-box">
            <div class="stat-icon">👥</div>
            <div class="stat-label">总用户数</div>
            <div class="stat-value">{{ users.length }}</div>
          </div>
          <div class="stat-box">
            <div class="stat-icon">🎮</div>
            <div class="stat-label">关卡总数</div>
            <div class="stat-value">{{ levels.length }}</div>
          </div>
          <div class="stat-box">
            <div class="stat-icon">❓</div>
            <div class="stat-label">题目总数</div>
            <div class="stat-value">{{ questions.length }}</div>
          </div>
          <div class="stat-box">
            <div class="stat-icon">📊</div>
            <div class="stat-label">知识节点</div>
            <div class="stat-value">{{ nodes.length }}</div>
          </div>
        </div>
      </section>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { apiClient } from './services/api'

const tabs = ['graph', 'levels', 'questions', 'users', 'stats']
const activeTab = ref('graph')
const graphSubTab = ref('nodes')

// 知识图谱数据
const nodes = ref([])
const edges = ref([])
const nodeForm = reactive({ id: '', label: '', type: '', description: '' })
const edgeForm = reactive({ id: '', source_id: '', target_id: '', label: '' })

// 关卡数据
const levels = ref([])
const levelForm = reactive({
  level_number: '',
  title: '',
  description: '',
  difficulty: 'medium',
  reward_coins: 100
})

// 题目数据
const questions = ref([])
const questionForm = reactive({
  level_id: '',
  question_type: 'choice',
  question_text: '',
  options: '',
  correct_answer: '',
  explanation: '',
  points: 10
})

// 用户数据
const users = ref([])

// 方法
function getTabLabel(tab) {
  const labels = {
    graph: '📊 知识图谱',
    levels: '🎮 关卡管理',
    questions: '❓ 题目管理',
    users: '👥 用户管理',
    stats: '📈 统计信息'
  }
  return labels[tab] || tab
}

function getDifficultyText(difficulty) {
  const map = {
    easy: '简单',
    medium: '中等',
    hard: '困难',
    expert: '专家'
  }
  return map[difficulty] || difficulty
}

function getQuestionTypeText(type) {
  const map = {
    choice: '选择题',
    drag: '拖拽题',
    video: '视频题',
    audio: '音频题'
  }
  return map[type] || type
}

function getLevelNumber(levelId) {
  const level = levels.value.find(l => l.id === levelId)
  return level?.level_number || levelId
}

function formatDate(dateString) {
  if (!dateString) return '-'
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 加载数据
async function loadGraphData() {
  try {
    const [nodesRes, edgesRes] = await Promise.all([
      apiClient.get('/admin/graph/nodes'),
      apiClient.get('/admin/graph/edges')
    ])
    nodes.value = nodesRes.data.nodes || []
    edges.value = edgesRes.data.edges || []
  } catch (error) {
    console.error('加载图谱数据失败:', error)
  }
}

async function loadLevels() {
  try {
    const res = await apiClient.get('/admin/levels')
    levels.value = res.data.levels || []
  } catch (error) {
    console.error('加载关卡失败:', error)
  }
}

async function loadQuestions() {
  try {
    const res = await apiClient.get('/admin/questions')
    questions.value = res.data.questions || []
  } catch (error) {
    console.error('加载题目失败:', error)
  }
}

async function loadUsers() {
  try {
    const res = await apiClient.get('/admin/users')
    users.value = res.users || []
  } catch (error) {
    console.error('加载用户失败:', error)
  }
}

// 添加节点
async function addNode() {
  if (!nodeForm.label) {
    alert('请输入节点标签')
    return
  }
  try {
    await apiClient.post('/admin/graph/nodes', {
      id: nodeForm.id || undefined,
      label: nodeForm.label,
      type: nodeForm.type,
      description: nodeForm.description
    })
    alert('节点添加成功')
    nodeForm.id = ''
    nodeForm.label = ''
    nodeForm.type = ''
    nodeForm.description = ''
    await loadGraphData()
  } catch (error) {
    alert('添加失败：' + (error.response?.data?.message || error.message))
  }
}

// 删除节点
async function deleteNode(nodeId) {
  if (!confirm('确定删除此节点吗？')) return
  try {
    await apiClient.delete(`/admin/graph/nodes/${nodeId}`)
    alert('节点删除成功')
    await loadGraphData()
  } catch (error) {
    alert('删除失败：' + (error.response?.data?.message || error.message))
  }
}

// 添加关系
async function addEdge() {
  if (!edgeForm.source_id || !edgeForm.target_id) {
    alert('请输入源和目标节点ID')
    return
  }
  try {
    await apiClient.post('/admin/graph/edges', {
      id: edgeForm.id || undefined,
      source_id: edgeForm.source_id,
      target_id: edgeForm.target_id,
      label: edgeForm.label
    })
    alert('关系添加成功')
    edgeForm.id = ''
    edgeForm.source_id = ''
    edgeForm.target_id = ''
    edgeForm.label = ''
    await loadGraphData()
  } catch (error) {
    alert('添加失败：' + (error.response?.data?.message || error.message))
  }
}

// 删除关系
async function deleteEdge(edgeId) {
  if (!confirm('确定删除此关系吗？')) return
  try {
    await apiClient.delete(`/admin/graph/edges/${edgeId}`)
    alert('关系删除成功')
    await loadGraphData()
  } catch (error) {
    alert('删除失败：' + (error.response?.data?.message || error.message))
  }
}

// 添加关卡
async function addLevel() {
  if (!levelForm.level_number || !levelForm.title) {
    alert('请填写必填项')
    return
  }
  try {
    await apiClient.post('/admin/levels', levelForm)
    alert('关卡添加成功')
    levelForm.level_number = ''
    levelForm.title = ''
    levelForm.description = ''
    levelForm.difficulty = 'medium'
    levelForm.reward_coins = 100
    await loadLevels()
  } catch (error) {
    alert('添加失败：' + (error.response?.data?.message || error.message))
  }
}

// 删除关卡
async function deleteLevel(levelId) {
  if (!confirm('确定删除此关卡吗？')) return
  try {
    await apiClient.delete(`/admin/levels/${levelId}`)
    alert('关卡删除成功')
    await loadLevels()
    await loadQuestions()
  } catch (error) {
    alert('删除失败：' + (error.response?.data?.message || error.message))
  }
}

// 添加题目
async function addQuestion() {
  if (!questionForm.level_id || !questionForm.question_text || !questionForm.correct_answer) {
    alert('请填写必填项')
    return
  }
  try {
    const payload = {
      level_id: questionForm.level_id,
      question_type: questionForm.question_type,
      question_text: questionForm.question_text,
      options: questionForm.options,
      correct_answer: questionForm.correct_answer,
      explanation: questionForm.explanation,
      points: questionForm.points
    }
    await apiClient.post('/admin/questions', payload)
    alert('题目添加成功')
    questionForm.level_id = ''
    questionForm.question_type = 'choice'
    questionForm.question_text = ''
    questionForm.options = ''
    questionForm.correct_answer = ''
    questionForm.explanation = ''
    questionForm.points = 10
    await loadQuestions()
  } catch (error) {
    alert('添加失败：' + (error.response?.data?.message || error.message))
  }
}

// 删除题目
async function deleteQuestion(questionId) {
  if (!confirm('确定删除此题目吗？')) return
  try {
    await apiClient.delete(`/admin/questions/${questionId}`)
    alert('题目删除成功')
    await loadQuestions()
  } catch (error) {
    alert('删除失败：' + (error.response?.data?.message || error.message))
  }
}

// 生命周期
onMounted(async () => {
  await Promise.all([
    loadGraphData(),
    loadLevels(),
    loadQuestions(),
    loadUsers()
  ])
})
</script>

<style scoped>
.admin-panel {
  display: flex;
  flex-direction: column;
  min-height: 100vh;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
}

/* ===== 后台导航 ===== */
.admin-navbar {
  background: linear-gradient(135deg, #2c3e50 0%, #3498db 100%);
  color: white;
  padding: 1.5rem 2rem;
  display: flex;
  align-items: center;
  gap: 2rem;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.admin-brand {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-weight: 700;
}

.admin-brand h1 {
  font-size: 1.5rem;
  margin: 0;
}

.admin-badge {
  background: rgba(255, 255, 255, 0.2);
  padding: 0.3rem 0.8rem;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 600;
}

.admin-nav-tabs {
  display: flex;
  gap: 0.5rem;
  flex: 1;
}

.tab-btn {
  padding: 0.6rem 1.2rem;
  background: rgba(255, 255, 255, 0.1);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.tab-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.tab-btn.active {
  background: white;
  color: #2c3e50;
}

.close-btn {
  padding: 0.6rem 1.2rem;
  background: rgba(255, 255, 255, 0.2);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.close-btn:hover {
  background: #e74c3c;
}

/* ===== 内容区 ===== */
.admin-content {
  flex: 1;
  padding: 2rem;
  overflow-y: auto;
}

.admin-section {
  background: white;
  border-radius: 12px;
  padding: 2rem;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
}

.admin-section h2 {
  color: #2c3e50;
  margin-bottom: 1.5rem;
  font-size: 1.8rem;
  border-bottom: 3px solid #3498db;
  padding-bottom: 1rem;
}

/* ===== 子标签 ===== */
.section-tabs {
  display: flex;
  gap: 1rem;
  margin-bottom: 1.5rem;
}

.sub-tab {
  padding: 0.6rem 1.2rem;
  background: #f0f0f0;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.sub-tab:hover {
  background: #e0e0e0;
}

.sub-tab.active {
  background: #3498db;
  color: white;
}

.sub-section {
  display: none;
}

.sub-section:first-of-type {
  display: block;
}

/* ===== 表单 ===== */
.form-section {
  margin-bottom: 2rem;
}

.form-section h3 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1rem;
}

.form-section input,
.form-section textarea,
.form-section select {
  padding: 0.8rem;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 0.95rem;
  font-family: inherit;
  transition: all 0.3s ease;
}

.form-section input:focus,
.form-section textarea:focus,
.form-section select:focus {
  outline: none;
  border-color: #3498db;
  box-shadow: 0 0 10px rgba(52, 152, 219, 0.2);
}

.btn-add {
  padding: 0.8rem 1.5rem;
  background: linear-gradient(135deg, #27ae60, #2ecc71);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-add:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(46, 204, 113, 0.3);
}

/* ===== 列表 ===== */
.list-section {
  margin-top: 2rem;
}

.list-section h3 {
  color: #2c3e50;
  margin-bottom: 1rem;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.data-table thead {
  background: #f8f9fa;
  border-bottom: 2px solid #e0e0e0;
}

.data-table th {
  padding: 1rem;
  text-align: left;
  font-weight: 600;
  color: #2c3e50;
}

.data-table td {
  padding: 1rem;
  border-bottom: 1px solid #f0f0f0;
}

.data-table tr:hover {
  background: #f9f9f9;
}

.btn-delete {
  padding: 0.4rem 0.8rem;
  background: #e74c3c;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-weight: 600;
  font-size: 0.85rem;
  transition: all 0.3s ease;
}

.btn-delete:hover {
  background: #c0392b;
  transform: scale(1.05);
}

.badge-admin {
  background: #f39c12;
  color: white;
  padding: 0.3rem 0.8rem;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.85rem;
}

.badge-user {
  background: #95a5a6;
  color: white;
  padding: 0.3rem 0.8rem;
  border-radius: 6px;
  font-weight: 600;
  font-size: 0.85rem;
}

/* ===== 统计信息 ===== */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 1.5rem;
}

.stat-box {
  background: linear-gradient(135deg, #3498db, #2980b9);
  color: white;
  padding: 2rem;
  border-radius: 12px;
  text-align: center;
  box-shadow: 0 6px 20px rgba(52, 152, 219, 0.3);
}

.stat-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.stat-label {
  font-size: 0.95rem;
  opacity: 0.9;
  margin-bottom: 0.5rem;
}

.stat-value {
  font-size: 2rem;
  font-weight: 700;
}

/* ===== 响应式 ===== */
@media (max-width: 768px) {
  .admin-navbar {
    flex-direction: column;
    gap: 1rem;
  }

  .admin-nav-tabs {
    flex-direction: column;
    width: 100%;
  }

  .tab-btn {
    width: 100%;
  }

  .form-grid {
    grid-template-columns: 1fr;
  }

  .data-table {
    font-size: 0.85rem;
  }

  .data-table th,
  .data-table td {
    padding: 0.6rem;
  }
}
</style>

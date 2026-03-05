<template>
  <div class="star-map-container">
    <h2 class="view-title">🗺️ 知识星球地图</h2>
    
    <!-- 图谱视图切换 -->
    <div class="map-controls">
      <button 
        :class="['view-toggle', { active: mapView === 'levels' }]"
        @click="mapView = 'levels'"
      >
        📚 关卡地图
      </button>
      <button 
        :class="['view-toggle', { active: mapView === 'knowledge' }]"
        @click="mapView = 'knowledge'"
      >
        🧠 知识图谱
      </button>
    </div>

    <!-- 关卡地图视图 -->
    <div v-if="mapView === 'levels'" class="levels-view">
      <div class="progress-bar">
        <div class="progress-fill" :style="{ width: overallProgress + '%' }"></div>
        <span class="progress-text">总体进度: {{ overallProgress }}%</span>
      </div>
      
      <div class="levels-container">
        <div 
          v-for="level in levels" 
          :key="level.id"
          :class="['level-card', `status-${level.status}`, `difficulty-${level.difficulty}`]"
          @click="selectLevel(level)"
        >
          <div class="level-number">{{ level.level_number }}</div>
          <div class="level-icon">{{ getLevelIcon(level.level_number) }}</div>
          <h3 class="level-title">{{ level.title }}</h3>
          <p class="level-description">{{ level.description }}</p>
          <div class="level-meta">
            <span class="difficulty">{{ getDifficultyText(level.difficulty) }}</span>
            <span class="reward">奖励: 🍌{{ level.reward_coins }}</span>
          </div>
            <div class="level-mechanics" v-if="level.mechanics && level.mechanics.length">
              <span v-for="m in level.mechanics" :key="m" class="mechanic">
                <span class="mechanic-icon">{{ getMechanicIcon(m) }}</span>
                <span class="mechanic-label">{{ getMechanicLabel(m) }}</span>
              </span>
            </div>
          <div class="level-status">
            <span v-if="level.status === 'locked'" class="status-badge locked">🔒 未解锁</span>
            <span v-else-if="level.status === 'unlocked'" class="status-badge unlocked">✨ 可挑战</span>
            <span v-else-if="level.status === 'in_progress'" class="status-badge in-progress">🎮 进行中</span>
            <span v-else-if="level.status === 'completed'" class="status-badge completed">✅ 已完成</span>
          </div>
          <div v-if="level.progress" class="level-progress">
            正确率: {{ level.progress.correct }}/{{ level.progress.total }}
          </div>
        </div>
      </div>
    </div>

    <!-- 知识图谱视图 -->
    <div v-else-if="mapView === 'knowledge'" class="knowledge-view">
      <div class="graph-controls">
        <div class="control-left">
          <button @click="resetGraphView" class="control-btn">🔄 重置视图</button>
          <div class="control-info">提示: 点击节点查看详情，滚轮缩放</div>
        </div>
        <div class="control-search">
          <input 
            v-model="graphSearch" 
            type="text" 
            placeholder="搜索物种、属、地区..." 
            class="search-input"
            @input="onSearchChange"
          />
          <span v-if="searchResults.length > 0" class="search-count">{{ searchResults.length }}</span>
        </div>
      </div>
      <div v-if="graphData" class="graph-container" ref="graphContainer"></div>
      <div v-else class="loading-message">加载知识图谱中...</div>
      
      <!-- 节点详情面板 -->
      <div v-if="selectedNode" class="node-details-panel">
        <button @click="selectedNode = null" class="close-details">✕</button>
        <h3>{{ selectedNode.label }}</h3>
        <div class="node-info">
          <p><strong>类型:</strong> {{ selectedNode.type }}</p>
          <p><strong>描述:</strong> {{ selectedNode.description }}</p>
          <div v-if="selectedNode.properties" class="node-properties">
            <p><strong>属性:</strong></p>
            <ul>
              <li v-for="(value, key) in selectedNode.properties" :key="key">
                {{ key }}: {{ value }}
              </li>
            </ul>
          </div>
        </div>

        <div class="node-quiz" v-if="nodeQuestions.length">
          <div class="quiz-header">🎯 小测验 - 基于该节点即时生成</div>
          <div v-for="q in nodeQuestions" :key="q.id" class="quiz-question">
            <p class="quiz-text">{{ q.question_text }}</p>
            <div class="quiz-options">
              <button
                v-for="opt in q.options"
                :key="opt"
                :class="[
                  'quiz-option',
                  answerState[q.id]?.selected === opt ? 'selected' : '',
                  answerState[q.id]?.correct && answerState[q.id]?.selected === opt ? 'correct' : '',
                  answerState[q.id] && !answerState[q.id]?.correct && answerState[q.id]?.selected === opt ? 'wrong' : ''
                ]"
                @click="selectAnswer(q, opt)"
              >
                {{ opt }}
              </button>
            </div>
            <div v-if="answerState[q.id]" :class="['quiz-feedback', answerState[q.id].correct ? 'ok' : 'bad']">
              <span v-if="answerState[q.id].correct">✅ 回答正确！</span>
              <span v-else>❌ 正确答案: {{ q.correct_answer }}</span>
              <div class="quiz-explain">{{ q.explanation }}</div>
            </div>
          </div>
        </div>

        <div v-else class="quiz-loading">点击节点后自动生成 3 道题目，可立即作答</div>
      </div>
      
      <div class="graph-legend">
        <div class="legend-title">图例 - 节点类型说明</div>
        <div class="legend-items">
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#667eea' }">●</span>
            <span class="legend-label">物种</span>
            <span class="legend-desc">猿类、猴类等灵长类物种</span>
          </div>
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#764ba2' }">●</span>
            <span class="legend-label">属/类群</span>
            <span class="legend-desc">生物学分类单位</span>
          </div>
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#f093fb' }">●</span>
            <span class="legend-label">特征/行为</span>
            <span class="legend-desc">形态、行为、认知特征</span>
          </div>
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#4facfe' }">●</span>
            <span class="legend-label">地区/栖息地</span>
            <span class="legend-desc">地理分布和生活环境</span>
          </div>
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#43e97b' }">●</span>
            <span class="legend-label">保护措施</span>
            <span class="legend-desc">物种保护和管理措施</span>
          </div>
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#ff6b6b' }">●</span>
            <span class="legend-label">威胁因素</span>
            <span class="legend-desc">对物种的威胁和风险</span>
          </div>
          <div class="legend-item">
            <span class="legend-icon" :style="{ color: '#ffd93d' }">●</span>
            <span class="legend-label">生态价值</span>
            <span class="legend-desc">物种的科学和生态价值</span>
          </div>
        </div>
      </div>
      
      <div class="graph-info" v-if="graphData">
        <p>总节点数: {{ graphData.nodes ? graphData.nodes.length : 0 }}</p>
        <p>总关系数: {{ graphData.edges ? graphData.edges.length : 0 }}</p>
        <p class="tip">💡 点击节点查看详细信息</p>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, watch } from 'vue'
import { apiClient } from '@/services/api'

export default {
  name: 'StarMap',
  props: {
    levels: {
      type: Array,
      required: true
    },
    overallProgress: {
      type: Number,
      default: 0
    },
    getLevelIcon: {
      type: Function,
      required: true
    },
    getDifficultyText: {
      type: Function,
      required: true
    },
    selectLevel: {
      type: Function,
      required: true
    }
  },
  setup() {
    const mapView = ref('levels')
    const graphData = ref(null)
    const graphContainer = ref(null)
    const selectedNode = ref(null)
    const nodeQuestions = ref([])
    const answerState = ref({})
    const graphSearch = ref('')
    const filteredGraphData = ref(null)
    const activeTypeFilters = ref(new Set())
    let currentAnimationFrame = null
    let nodeHoverTarget = null

    // 获取节点颜色 - 扩展支持更多类型
    const getNodeColor = (type) => {
      const colors = {
        // 主要分类
        'category': '#667eea',
        'genus': '#764ba2',
        'species': '#667eea',
        
        // 地理和栖息地
        'region': '#4facfe',
        'habitat': '#00f2fe',
        
        // 生态和行为
        'behavior': '#f093fb',
        'diet': '#f093fb',
        'social_behavior': '#f093fb',
        'morphology': '#fa709a',
        'cognition': '#fee140',
        
        // 保护和威胁
        'conservation_status': '#43e97b',
        'conservation_action': '#43e97b',
        'threat': '#ff6b6b',
        
        // 价值
        'value': '#ffd93d',
        
        // 默认
        'default': '#a0aec0'
      }
      return colors[type] || colors['default']
    }

    const getMechanicIcon = (m) => {
      const map = {
        choice: '🔘',
        true_false: '✔️',
        fill_blank: '✍️',
        multiple_choice: '🔢',
        matching: '🔗',
        ordering: '1️⃣',
        drag: '🧩',
        video: '🎬',
        audio: '🔊',
        short_answer: '📝',
        simulation: '⚙️'
      }
      return map[m] || '❓'
    }

    const getMechanicLabel = (m) => {
      const map = {
        choice: '单选',
        true_false: '判断',
        fill_blank: '填空',
        multiple_choice: '多选',
        matching: '配对',
        ordering: '排序',
        drag: '拖拽',
        video: '视频',
        audio: '音频',
        short_answer: '简答',
        simulation: '模拟'
      }
      return map[m] || m
    }

    // 获取节点大小
    const getNodeRadius = (type) => {
      const sizes = {
        'category': 30,
        'genus': 25,
        'species': 20,
        'region': 20,
        'habitat': 18,
        'behavior': 16,
        'diet': 16,
        'social_behavior': 16,
        'morphology': 16,
        'cognition': 16,
        'conservation_status': 18,
        'conservation_action': 18,
        'threat': 16,
        'value': 16
      }
      return sizes[type] || 15
    }

    // 使用Canvas渲染图谱
    const renderGraph = (data, attempt = 0) => {
      if (!graphContainer.value) return

      // 防止容器尚未布局完成（width/height 为 0）导致画布尺寸为 0
      const containerWidthCheck = graphContainer.value.clientWidth
      const containerHeightCheck = graphContainer.value.clientHeight
      if ((containerWidthCheck < 50 || containerHeightCheck < 50) && attempt < 8) {
        // 延迟重试，指数退避
        setTimeout(() => renderGraph(data, attempt + 1), 100 * Math.pow(1.5, attempt))
        return
      }

      const canvas = document.createElement('canvas')
      graphContainer.value.innerHTML = ''
      graphContainer.value.appendChild(canvas)

      // 设置canvas大小（再次读取，保证最新）
      const containerWidth = graphContainer.value.clientWidth || 800
      const containerHeight = graphContainer.value.clientHeight || 600
      canvas.width = containerWidth
      canvas.height = containerHeight

      const ctx = canvas.getContext('2d')
      
      // 添加缩放和平移支持
      let scale = 1
      let offsetX = 0
      let offsetY = 0
      let isDragging = false
      let dragStartX = 0
      let dragStartY = 0
      
      // 计算节点位置（使用简单的力导向算法）
      const nodes = data.nodes.map((node, index) => ({
        ...node,
        x: Math.random() * containerWidth,
        y: Math.random() * containerHeight,
        vx: 0,
        vy: 0,
        properties: typeof node.properties === 'string' ? JSON.parse(node.properties) : node.properties
      }))

      const edges = data.edges

      // 鼠标事件处理
      const getNodeAtPosition = (x, y) => {
        // 考虑缩放和平移
        const transformedX = (x - offsetX) / scale
        const transformedY = (y - offsetY) / scale
        for (let node of nodes) {
          const dx = node.x - transformedX
          const dy = node.y - transformedY
          const distance = Math.sqrt(dx * dx + dy * dy)
          const radius = getNodeRadius(node.type)
          if (distance <= radius + 5) {
            return node
          }
        }
        return null
      }

      // 鼠标移动事件
      canvas.addEventListener('mousemove', (e) => {
        const rect = canvas.getBoundingClientRect()
        const x = e.clientX - rect.left
        const y = e.clientY - rect.top
        
        if (isDragging) {
          offsetX += x - dragStartX
          offsetY += y - dragStartY
          dragStartX = x
          dragStartY = y
        } else {
          nodeHoverTarget = getNodeAtPosition(x, y)
          canvas.style.cursor = nodeHoverTarget ? 'pointer' : 'grab'
        }
      })

      // 鼠标按下事件
      canvas.addEventListener('mousedown', (e) => {
        const rect = canvas.getBoundingClientRect()
        const x = e.clientX - rect.left
        const y = e.clientY - rect.top
        const node = getNodeAtPosition(x, y)
        
        if (node) {
          selectedNode.value = node
          loadNodeQuestions(node.id)
        } else {
          isDragging = true
          dragStartX = x
          dragStartY = y
          canvas.style.cursor = 'grabbing'
        }
      })

      // 鼠标释放事件
      canvas.addEventListener('mouseup', () => {
        isDragging = false
        canvas.style.cursor = nodeHoverTarget ? 'pointer' : 'grab'
      })

      // 鼠标滚轮缩放
      canvas.addEventListener('wheel', (e) => {
        e.preventDefault()
        const rect = canvas.getBoundingClientRect()
        const mouseX = e.clientX - rect.left
        const mouseY = e.clientY - rect.top
        
        const zoom = e.deltaY < 0 ? 1.1 : 0.9
        const newScale = Math.max(0.3, Math.min(3, scale * zoom))
        
        // 以鼠标位置为中心缩放
        offsetX = mouseX - (mouseX - offsetX) * (newScale / scale)
        offsetY = mouseY - (mouseY - offsetY) * (newScale / scale)
        scale = newScale
      })

      // 绘制函数
      const draw = () => {
        // 清空画布
        ctx.fillStyle = '#0a0e27'
        ctx.fillRect(0, 0, canvas.width, canvas.height)

        // 保存上下文状态
        ctx.save()
        
        // 应用缩放和平移
        ctx.translate(offsetX, offsetY)
        ctx.scale(scale, scale)

        // 绘制边 - 使用更明显的颜色和粗细
        ctx.lineWidth = 2 / scale  // 根据缩放调整线宽
        edges.forEach(edge => {
          const sourceNode = nodes.find(n => n.id === edge.source)
          const targetNode = nodes.find(n => n.id === edge.target)
          if (sourceNode && targetNode) {
            // 使用渐变色增强视觉效果
            const gradient = ctx.createLinearGradient(sourceNode.x, sourceNode.y, targetNode.x, targetNode.y)
            gradient.addColorStop(0, 'rgba(100, 116, 139, 0.4)')
            gradient.addColorStop(1, 'rgba(148, 163, 184, 0.4)')
            ctx.strokeStyle = gradient
            ctx.beginPath()
            ctx.moveTo(sourceNode.x, sourceNode.y)
            ctx.lineTo(targetNode.x, targetNode.y)
            ctx.stroke()

            // 绘制边标签 - 使用更大字体和背景
            const distance = Math.sqrt(
              Math.pow(targetNode.x - sourceNode.x, 2) + 
              Math.pow(targetNode.y - sourceNode.y, 2)
            )
            if (distance > 80) {
              const midX = (sourceNode.x + targetNode.x) / 2
              const midY = (sourceNode.y + targetNode.y) / 2
              const rawLabel = (edge.label || edge.relation || '')
              const label = rawLabel.length > 10 ? rawLabel.substring(0, 10) + '...' : rawLabel
              
              // 绘制标签背景
              ctx.font = '11px Arial'
              const textWidth = ctx.measureText(label).width
              ctx.fillStyle = 'rgba(15, 23, 42, 0.8)'
              ctx.fillRect(midX - textWidth/2 - 3, midY - 10, textWidth + 6, 16)
              
              // 绘制标签文字
              ctx.fillStyle = '#94a3b8'
              ctx.textAlign = 'center'
              ctx.fillText(label, midX, midY)
            }
          }
        })

        // 绘制节点
        nodes.forEach(node => {
          const radius = getNodeRadius(node.type)
          const color = getNodeColor(node.type)
          const isHovered = nodeHoverTarget && nodeHoverTarget.id === node.id
          const isSearchMatch = graphSearch.value && node.label.toLowerCase().includes(graphSearch.value.toLowerCase())

          // 绘制节点圆形
          ctx.fillStyle = color
          ctx.beginPath()
          ctx.arc(node.x, node.y, radius, 0, Math.PI * 2)
          ctx.fill()

          // 绘制搜索匹配高亮环
          if (isSearchMatch && !selectedNode.value) {
            ctx.strokeStyle = '#ffd93d'
            ctx.lineWidth = 3
            ctx.beginPath()
            ctx.arc(node.x, node.y, radius + 3, 0, Math.PI * 2)
            ctx.stroke()
          }

          // 绘制节点边框
          ctx.strokeStyle = isHovered ? '#ffffff' : '#cbd5e0'
          ctx.lineWidth = isHovered ? 3 : 2
          ctx.stroke()

          // 绘制选中指示
          if (selectedNode.value && selectedNode.value.id === node.id) {
            ctx.strokeStyle = '#ff6b6b'
            ctx.lineWidth = 4
            ctx.beginPath()
            ctx.arc(node.x, node.y, radius + 6, 0, Math.PI * 2)
            ctx.stroke()
          }

          // 绘制节点标签 - 增大字体，添加阴影
          ctx.fillStyle = '#ffffff'
          ctx.font = isHovered ? 'bold 15px Arial' : 'bold 13px Arial'
          ctx.textAlign = 'center'
          ctx.textBaseline = 'middle'
          // 添加文字阴影，提高可读性
          ctx.shadowColor = 'rgba(0, 0, 0, 0.8)'
          ctx.shadowBlur = 4
          ctx.shadowOffsetX = 1
          ctx.shadowOffsetY = 1
          const text = node.label.length > 8 ? node.label.substring(0, 8) + '...' : node.label
          ctx.fillText(text, node.x, node.y)
          // 重置阴影
          ctx.shadowColor = 'transparent'
          ctx.shadowBlur = 0
          ctx.shadowOffsetX = 0
          ctx.shadowOffsetY = 0
        })
        
        // 恢复上下文状态
        ctx.restore()
        
        // 绘制缩放指示器
        ctx.fillStyle = 'rgba(255, 255, 255, 0.5)'
        ctx.font = '12px Arial'
        ctx.textAlign = 'left'
        ctx.fillText(`缩放: ${(scale * 100).toFixed(0)}%`, 10, canvas.height - 10)
      }

      // 力导向算法
      const simulate = () => {
        // 斥力计算 - 增强斥力，减少节点重叠
        for (let i = 0; i < nodes.length; i++) {
          for (let j = i + 1; j < nodes.length; j++) {
            const dx = nodes[j].x - nodes[i].x
            const dy = nodes[j].y - nodes[i].y
            const distance = Math.sqrt(dx * dx + dy * dy) || 1
            const force = 2000 / (distance * distance)

            nodes[i].vx -= (dx / distance) * force * 0.015
            nodes[i].vy -= (dy / distance) * force * 0.015
            nodes[j].vx += (dx / distance) * force * 0.015
            nodes[j].vy += (dx / distance) * force * 0.015
          }
        }

        // 引力计算 - 保持连接节点的适当距离
        edges.forEach(edge => {
          const sourceNode = nodes.find(n => n.id === edge.source)
          const targetNode = nodes.find(n => n.id === edge.target)
          if (sourceNode && targetNode) {
            const dx = targetNode.x - sourceNode.x
            const dy = targetNode.y - sourceNode.y
            const distance = Math.sqrt(dx * dx + dy * dy)
            const force = distance * 0.012

            sourceNode.vx += (dx / distance) * force * 0.002
            sourceNode.vy += (dy / distance) * force * 0.002
            targetNode.vx -= (dx / distance) * force * 0.002
            targetNode.vy -= (dy / distance) * force * 0.002
          }
        })

        // 更新节点位置
        nodes.forEach(node => {
          node.vx *= 0.92
          node.vy *= 0.92
          node.x += node.vx
          node.y += node.vy

          // 边界约束 - 增大边界留白
          node.x = Math.max(50, Math.min(containerWidth - 50, node.x))
          node.y = Math.max(50, Math.min(containerHeight - 50, node.y))
        })

        draw()
      }

      // 动画循环
      const animate = () => {
        simulate()
        currentAnimationFrame = requestAnimationFrame(animate)
      }
      animate()
    }

    // 在窗口大小变化时重绘（确保 canvas 尺寸与容器一致）
    window.addEventListener('resize', () => {
      if (graphData.value && graphContainer.value && mapView.value === 'knowledge') {
        try {
          renderGraph(graphData.value)
        } catch (e) {
          // ignore
        }
      }
    })

    // 加载知识图谱数据
    const loadGraphData = async () => {
      try {
        const response = await apiClient.get('/knowledge/graph')
        graphData.value = response
        console.log('知识图谱数据加载成功:', graphData.value)
        
        // 只在已经切换到知识图谱视图时立即渲染
        // 否则等待用户切换视图时通过watch触发渲染
        if (mapView.value === 'knowledge') {
          setTimeout(() => {
            if (graphContainer.value) {
              renderGraph(response)
            }
          }, 200)
        }
      } catch (error) {
        console.error('加载知识图谱失败:', error)
      }
    }

    // 监听 mapView 变化，当切换到知识图谱时重新渲染
    watch(() => mapView.value, (newView) => {
      if (newView === 'knowledge' && graphData.value) {
        // 清理之前的动画
        if (currentAnimationFrame) {
          cancelAnimationFrame(currentAnimationFrame)
          currentAnimationFrame = null
        }
        
        // 确保容器已经挂载到DOM
        setTimeout(() => {
          if (graphContainer.value) {
            renderGraph(graphData.value)
          }
        }, 50)
      } else if (newView !== 'knowledge' && currentAnimationFrame) {
        // 切换离开知识图谱视图时清理动画
        cancelAnimationFrame(currentAnimationFrame)
        currentAnimationFrame = null
      }
    })
    
    // 重置图谱视图
    const resetGraphView = () => {
      graphSearch.value = ''
      activeTypeFilters.value.clear()
      selectedNode.value = null
      if (currentAnimationFrame) {
        cancelAnimationFrame(currentAnimationFrame)
        currentAnimationFrame = null
      }
      if (graphData.value && graphContainer.value) {
        renderGraph(graphData.value)
      }
    }
    
    // 获取类型的中文标签
    const getTypeLabel = (type) => {
      const labels = {
        'species': '物种',
        'genus': '属/类群',
        'category': '分类',
        'region': '地区',
        'habitat': '栖息地',
        'behavior': '行为',
        'diet': '食性',
        'cognition': '认知',
        'morphology': '形态',
        'social_behavior': '社群行为',
        'conservation_status': '保护状态',
        'threat': '威胁因素',
        'conservation_action': '保护措施',
        'value': '价值'
      }
      return labels[type] || type
    }
    
    // 过滤节点
    const filterGraphNodes = () => {
      if (!graphData.value) return
      
      const searchLower = graphSearch.value.toLowerCase()
      const filtered = {
        nodes: graphData.value.nodes.filter(node => {
          const matchSearch = !searchLower || node.label.toLowerCase().includes(searchLower)
          const matchFilter = activeTypeFilters.value.size === 0 || activeTypeFilters.value.has(node.type)
          return matchSearch && matchFilter
        }),
        edges: graphData.value.edges.filter(edge => {
          const nodeIds = filtered.nodes.map(n => n.id)
          return nodeIds.includes(edge.source) && nodeIds.includes(edge.target)
        })
      }
      filteredGraphData.value = filtered
      if (graphContainer.value) {
        renderGraph(filtered)
      }
    }
    
    // 切换类型过滤
    const toggleTypeFilter = (type) => {
      if (activeTypeFilters.value.has(type)) {
        activeTypeFilters.value.delete(type)
      } else {
        activeTypeFilters.value.add(type)
      }
      filterGraphNodes()
    }
    
    // 获取节点类型的统计
    const getTypeCount = (type) => {
      if (!graphData.value) return 0
      return graphData.value.nodes.filter(n => n.type === type).length
    }
    
    // 获取连接数量
    const getConnectedCount = (nodeId) => {
      if (!graphData.value) return 0
      return graphData.value.edges.filter(e => e.source === nodeId || e.target === nodeId).length
    }
    
    // 搜索变化处理
    const onSearchChange = () => {
      filterGraphNodes()
    }

    // 加载节点题目
    const loadNodeQuestions = async (nodeId) => {
      nodeQuestions.value = []
      answerState.value = {}
      try {
        const resp = await apiClient.get(`/knowledge/graph/nodes/${nodeId}/questions`)
        nodeQuestions.value = resp.questions || []
      } catch (e) {
        console.error('加载节点题目失败', e)
      }
    }

    const selectAnswer = (question, option) => {
      const correct = option === question.correct_answer
      answerState.value = {
        ...answerState.value,
        [question.id]: {
          selected: option,
          correct
        }
      }
    }
    
    // 计算搜索结果
    const searchResults = ref([])
    watch(() => graphSearch.value, () => {
      if (!graphData.value) return
      const searchLower = graphSearch.value.toLowerCase()
      searchResults.value = graphData.value.nodes.filter(node =>
        searchLower && node.label.toLowerCase().includes(searchLower)
      )
    })

    onMounted(() => {
      loadGraphData()
    })

    return {
      mapView,
      graphData,
      graphContainer,
      selectedNode,
      graphSearch,
      filteredGraphData,
      activeTypeFilters,
      searchResults,
      loadGraphData,
      renderGraph,
      resetGraphView,
      filterGraphNodes,
      toggleTypeFilter,
      onSearchChange,
      nodeQuestions,
      answerState,
      selectAnswer,
      loadNodeQuestions,
      getNodeColor,
      getNodeRadius,
      getTypeLabel,
      getTypeCount,
      getConnectedCount
      ,getMechanicIcon, getMechanicLabel
    }
  }
}
</script>

<style scoped>
.star-map-container {
  width: 100%;
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 20px;
}

.view-title {
  font-size: 1.8rem;
  margin-bottom: 20px;
  text-align: center;
  color: #fff;
}

.map-controls {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
  justify-content: center;
}

.view-toggle {
  padding: 10px 20px;
  background: #2d3748;
  color: #fff;
  border: 2px solid #4a5568;
  border-radius: 8px;
  cursor: pointer;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.view-toggle.active {
  background: #667eea;
  border-color: #667eea;
  box-shadow: 0 0 15px rgba(102, 126, 234, 0.5);
}

.view-toggle:hover {
  transform: translateY(-2px);
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.3);
}

/* 关卡视图 */
.levels-view {
  flex: 1;
  overflow-y: auto;
}

.progress-bar {
  width: 100%;
  height: 30px;
  background: #2d3748;
  border-radius: 15px;
  overflow: hidden;
  margin-bottom: 30px;
  position: relative;
  border: 2px solid #4a5568;
}

.progress-fill {
  height: 100%;
  background: linear-gradient(90deg, #667eea, #764ba2);
  transition: width 0.3s ease;
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: #fff;
  font-weight: bold;
  font-size: 0.9rem;
}

.levels-container {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 20px;
  padding: 20px 0;
}

.level-card {
  background: linear-gradient(135deg, #2d3748, #1a202c);
  border: 2px solid #4a5568;
  border-radius: 12px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.level-card:hover {
  transform: translateY(-5px);
  border-color: #667eea;
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
}

.level-card.status-locked {
  opacity: 0.6;
  cursor: not-allowed;
}

.level-number {
  font-size: 2.5rem;
  font-weight: bold;
  color: #667eea;
  margin-bottom: 10px;
}

.level-icon {
  font-size: 3rem;
  margin-bottom: 10px;
}

.level-title {
  font-size: 1.2rem;
  margin: 10px 0;
  color: #fff;
}

.level-description {
  font-size: 0.9rem;
  color: #cbd5e0;
  margin: 10px 0;
  min-height: 40px;
}

.level-meta {
  display: flex;
  justify-content: space-between;
  margin: 10px 0;
  font-size: 0.9rem;
}

.difficulty {
  color: #f093fb;
}

.reward {
  color: #fee140;
}

.level-status {
  margin: 15px 0;
}

.status-badge {
  display: inline-block;
  padding: 5px 10px;
  border-radius: 6px;
  font-size: 0.9rem;
  font-weight: bold;
}

.status-badge.locked {
  background: rgba(160, 174, 192, 0.3);
  color: #a0aec0;
}

.status-badge.unlocked {
  background: rgba(102, 126, 234, 0.3);
  color: #667eea;
}

.status-badge.in-progress {
  background: rgba(240, 147, 251, 0.3);
  color: #f093fb;
}

.status-badge.completed {
  background: rgba(67, 233, 123, 0.3);
  color: #43e97b;
}

.level-progress {
  font-size: 0.85rem;
  color: #a0aec0;
  margin-top: 10px;
}

/* 知识图谱视图 */
.knowledge-view {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.graph-controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 20px;
  background: rgba(45, 55, 72, 0.5);
  border-radius: 8px;
  border: 1px solid #4a5568;
  gap: 15px;
  flex-wrap: wrap;
}

.control-left {
  display: flex;
  gap: 10px;
  align-items: center;
}

.control-search {
  display: flex;
  align-items: center;
  gap: 8px;
  position: relative;
}

.search-input {
  padding: 8px 12px;
  background: rgba(26, 32, 44, 0.8);
  color: #e2e8f0;
  border: 1px solid #4a5568;
  border-radius: 6px;
  font-size: 0.9rem;
  width: 250px;
  transition: all 0.3s ease;
}

.search-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 12px rgba(102, 126, 234, 0.3);
  background: rgba(26, 32, 44, 1);
  width: 280px;
}

.search-input::placeholder {
  color: #718096;
}

.search-count {
  position: absolute;
  right: 12px;
  background: #667eea;
  color: #fff;
  padding: 2px 8px;
  border-radius: 12px;
  font-size: 0.75rem;
  font-weight: bold;
}

.control-btn {
  padding: 8px 16px;
  background: #667eea;
  color: #fff;
  border: none;
  border-radius: 6px;
  cursor: pointer;
  font-size: 0.9rem;
  transition: all 0.3s ease;
  white-space: nowrap;
}

.control-btn:hover {
  background: #5568d3;
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
}

.control-info {
  color: #a0aec0;
  font-size: 0.85rem;
  display: flex;
  gap: 10px;
}

.separator {
  color: #4a5568;
}

.graph-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  min-height: 600px;
}

.graph-container {
  flex: 1;
  background: #0a0e27;
  border: 2px solid #4a5568;
  border-radius: 12px;
  overflow: hidden;
  min-height: 500px;
  position: relative;
}

.loading-message {
  display: flex;
  align-items: center;
  justify-content: center;
  flex: 1;
  background: #0a0e27;
  border: 2px solid #4a5568;
  border-radius: 12px;
  color: #a0aec0;
  font-size: 1.1rem;
  min-height: 500px;
}

.node-details-panel {
  position: absolute;
  top: 20px;
  right: 20px;
  background: rgba(26, 32, 44, 0.95);
  border: 2px solid #667eea;
  border-radius: 12px;
  padding: 20px;
  width: 320px;
  max-height: 500px;
  overflow-y: auto;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.8);
  z-index: 100;
  backdrop-filter: blur(10px);
}

.node-quiz {
  margin-top: 16px;
  padding: 12px;
  background: rgba(102, 126, 234, 0.08);
  border: 1px solid rgba(102, 126, 234, 0.25);
  border-radius: 10px;
}

.quiz-header {
  font-weight: 600;
  margin-bottom: 10px;
  color: #edf2f7;
}

.quiz-question {
  margin-bottom: 14px;
  padding: 10px;
  background: rgba(26, 32, 44, 0.8);
  border-radius: 8px;
}

.quiz-text {
  margin-bottom: 8px;
  color: #f7fafc;
}

.quiz-options {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.quiz-option {
  padding: 6px 10px;
  background: #2d3748;
  color: #edf2f7;
  border: 1px solid #4a5568;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s ease;
}

.quiz-option.selected {
  border-color: #7f9cf5;
  box-shadow: 0 0 8px rgba(127, 156, 245, 0.6);
}

.quiz-option.correct {
  background: #276749;
  border-color: #38a169;
}

.quiz-option.wrong {
  background: #742a2a;
  border-color: #f56565;
}

.quiz-feedback {
  margin-top: 6px;
  font-size: 0.9rem;
  padding: 6px 8px;
  border-radius: 6px;
}

.quiz-feedback.ok {
  background: rgba(56, 161, 105, 0.15);
  color: #9ae6b4;
}

.quiz-feedback.bad {
  background: rgba(245, 101, 101, 0.15);
  color: #feb2b2;
}

.quiz-explain {
  margin-top: 4px;
  color: #cbd5e0;
}

.quiz-loading {
  margin-top: 10px;
  color: #cbd5e0;
}

.node-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 10px;
  margin-bottom: 15px;
}

.node-header h3 {
  margin: 0;
  color: #ffffff;
  font-size: 1.2rem;
  flex: 1;
}

.node-type-badge {
  padding: 4px 12px;
  border-radius: 20px;
  color: #fff;
  font-size: 0.75rem;
  font-weight: bold;
  white-space: nowrap;
  opacity: 0.9;
}

.close-details {
  position: absolute;
  top: 10px;
  right: 10px;
  background: none;
  border: none;
  color: #a0aec0;
  font-size: 1.5rem;
  cursor: pointer;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.3s ease;
}

.close-details:hover {
  background: rgba(102, 126, 234, 0.2);
  color: #ffffff;
}

.node-info {
  color: #cbd5e0;
  font-size: 0.9rem;
  line-height: 1.6;
}

.node-info p {
  margin: 10px 0;
}

.node-info strong {
  color: #e2e8f0;
}

.node-properties {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #4a5568;
}

.node-properties ul {
  margin: 10px 0 0 0;
  padding: 0;
  list-style-type: none;
}

.node-properties li {
  margin: 8px 0;
  padding: 6px 10px;
  background: rgba(45, 55, 72, 0.5);
  border-left: 2px solid #667eea;
  border-radius: 4px;
}

.prop-key {
  color: #667eea;
  font-weight: bold;
  margin-right: 8px;
}

.prop-value {
  color: #cbd5e0;
}

.node-connections {
  margin-top: 15px;
  padding-top: 15px;
  border-top: 1px solid #4a5568;
  padding: 10px;
  background: rgba(102, 126, 234, 0.1);
  border-radius: 6px;
}

.node-connections p {
  margin: 5px 0;
  color: #a0aec0;
}

.node-properties li strong {
  color: #cbd5e0;
}

.graph-legend {
  position: absolute;
  bottom: 20px;
  left: 20px;
  background: rgba(26, 32, 44, 0.95);
  border: 2px solid #667eea;
  border-radius: 12px;
  padding: 16px 20px;
  max-width: 700px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(10px);
  max-height: 320px;
  overflow-y: auto;
  z-index: 99;
}

.legend-title {
  color: #667eea;
  font-weight: bold;
  font-size: 1rem;
  margin-bottom: 12px;
  display: block;
  border-bottom: 2px solid #667eea;
  padding-bottom: 8px;
}

.legend-items {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(160px, 1fr));
  gap: 12px;
}

.legend-item {
  display: flex;
  flex-direction: column;
  gap: 4px;
  padding: 10px 12px;
  background: rgba(45, 55, 72, 0.5);
  border-radius: 8px;
  transition: all 0.3s ease;
  border: 1px solid transparent;
}

.legend-item:hover {
  background: rgba(102, 126, 234, 0.2);
  border-color: #667eea;
  transform: translateY(-2px);
}

.legend-icon {
  font-size: 1rem;
  min-width: 20px;
}

.legend-label {
  color: #e2e8f0;
  font-weight: bold;
  font-size: 0.9rem;
}

.legend-desc {
  color: #a0aec0;
  font-size: 0.75rem;
  line-height: 1.3;
}

.graph-info {
  position: absolute;
  top: 20px;
  left: 20px;
  background: rgba(26, 32, 44, 0.95);
  border: 2px solid #764ba2;
  border-radius: 12px;
  padding: 16px;
  min-width: 220px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.8);
  backdrop-filter: blur(10px);
  z-index: 98;
}

.graph-info p {
  margin: 8px 0;
  color: #cbd5e0;
  font-size: 0.9rem;
}

.graph-info p strong {
  color: #667eea;
  font-weight: bold;
  margin-right: 8px;
}

.graph-info .tip {
  color: #a0aec0;
  font-size: 0.85rem;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid #4a5568;
  display: block;
}

@media (max-width: 768px) {
  .levels-container {
    grid-template-columns: 1fr;
  }

  .map-controls {
    flex-direction: column;
  }
}
</style>

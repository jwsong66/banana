<template>
  <div id="app-game">
    <!-- 背景 -->
    <div class="game-background"></div>
    
    <!-- Toast 通知 -->
    <transition name="toast">
      <div v-if="toast.show" :class="['toast', `toast-${toast.type}`]">
        {{ toast.message }}
      </div>
    </transition>
    
    <!-- 导航栏 -->
    <nav class="navbar">
      <div class="navbar-brand">
        <h1>🍌 香蕉大冒险 - 灵长类知识守护者</h1>
      </div>
      <div class="navbar-menu" v-if="store.isAuthenticated">
        <!-- 游戏菜单（仅在非管理模式下显示） -->
        <button 
          v-if="currentView !== 'admin'"
          @click="currentView = 'map'" 
          :class="['nav-btn', { active: currentView === 'map' }]"
        >
          🗺️ 星球地图
        </button>
        <button 
          v-if="currentView !== 'admin'"
          @click="currentView = 'profile'" 
          :class="['nav-btn', { active: currentView === 'profile' }]"
        >
          👤 个人中心
        </button>
        <button 
          v-if="currentView !== 'admin'"
          @click="currentView = 'shop'" 
          :class="['nav-btn', { active: currentView === 'shop' }]"
        >
          🏪 头像商店
        </button>
        <!-- 管理员按钮（仅管理员可见） -->
        <button 
          v-if="userStats.is_admin"
          @click="currentView = 'admin'" 
          :class="['nav-btn', 'admin-btn', { active: currentView === 'admin' }]"
        >
          ⚙️ 管理后台
        </button>
      </div>
      <div class="navbar-actions">
            <div v-if="store.isAuthenticated" class="user-info">
              <span class="level-badge">Lv.{{ userStats.level }}</span>
              <span :class="['coins', { 'coin-pop': coinPop }]">🍌 {{ displayedCoins }}</span>
              <button @click="handleLogout" class="btn-logout">退出</button>
            </div>
        <div v-else class="auth-buttons">
          <button @click="showLogin = true" class="btn btn-login">登录</button>
          <button @click="showRegister = true" class="btn btn-register">注册</button>
        </div>
      </div>
    </nav>
    
    <!-- 主内容区 -->
    <main class="main-content">
      <!-- 登录/注册页面 -->
      <div v-if="!store.isAuthenticated" class="welcome-page">
        <div class="welcome-card">
          <h1 class="welcome-title">🍌 欢迎来到香蕉大冒险</h1>
          <p class="welcome-subtitle">成为灵长类知识守护者，探索演化的奥秘！</p>
          <div class="welcome-features">
            <div class="feature">
              <div class="feature-icon">🌟</div>
              <h3>五大关卡</h3>
              <p>从灵长类起源到人类演化</p>
            </div>
            <div class="feature">
              <div class="feature-icon">🧠</div>
              <h3>多样题型</h3>
              <p>选择、拖拽、视频、音频</p>
            </div>
            <div class="feature">
              <div class="feature-icon">🏆</div>
              <h3>勋章收集</h3>
              <p>完成挑战获取珍贵勋章</p>
            </div>
          </div>
          <div class="welcome-actions">
            <button @click="showRegister = true" class="btn btn-primary btn-large">
              🎮 开始冒险
            </button>
            <button @click="showLogin = true" class="btn btn-secondary btn-large">
              🔑 已有账号登录
            </button>
          </div>
        </div>
      </div>
      
      <!-- 星球地图 -->
      <div v-else-if="currentView === 'map'" class="planet-map">
        <StarMap 
          :levels="levels"
          :overallProgress="overallProgress"
          :getLevelIcon="getLevelIcon"
          :getDifficultyText="getDifficultyText"
          :selectLevel="selectLevel"
        />
      </div>
      
      <!-- 答题界面 -->
      <div v-else-if="currentView === 'game'" class="game-view">
        <div class="game-header">
          <button @click="exitGame" class="btn btn-back">← 返回地图</button>
          <h2>{{ selectedLevel?.title }}</h2>
          <div class="level-mechanics" v-if="selectedLevel && selectedLevel.mechanics && selectedLevel.mechanics.length">
            <span v-for="m in selectedLevel.mechanics" :key="m" class="mechanic">
              <span class="mechanic-icon">{{ getMechanicIcon(m) }}</span>
              <span class="mechanic-label">{{ getMechanicLabel(m) }}</span>
            </span>
          </div>
          <div class="game-stats">
            <span>题目: {{ currentQuestionIndex + 1 }}/{{ questions.length }}</span>
            <span>得分: {{ gameScore }}</span>
          </div>
        </div>
        
        <div v-if="currentQuestion" class="question-card">
          <div class="question-header">
            <span class="question-type">{{ getQuestionTypeText(currentQuestion.type) }}</span>
            <span class="question-points">{{ currentQuestion.points }} 分</span>
          </div>
          
          <div class="question-content">
            <p class="question-text">{{ currentQuestion.text }}</p>
            
            <!-- 单选题 -->
            <div v-if="currentQuestion.type === 'choice'" class="options-list">
              <div 
                v-for="(option, index) in currentQuestion.options" 
                :key="index"
                :class="['option-item', { 
                  selected: userAnswer === option,
                  correct: showAnswer && option === currentQuestion.correct_answer,
                  wrong: showAnswer && userAnswer === option && option !== currentQuestion.correct_answer
                }]"
                @click="!showAnswer && selectOption(option)"
              >
                <span class="option-label">{{ String.fromCharCode(65 + index) }}</span>
                <span class="option-text">{{ option }}</span>
              </div>
            </div>
            
            <!-- 判断题 (真假题) -->
            <div v-else-if="currentQuestion.type === 'true_false'" class="true-false-area">
              <div class="true-false-buttons">
                <button
                  @click="!showAnswer && selectOption('true')"
                  :class="['tf-button', 'true-btn', {
                    selected: userAnswer === 'true',
                    correct: showAnswer && currentQuestion.correct_answer === 'true',
                    wrong: showAnswer && userAnswer === 'true' && currentQuestion.correct_answer !== 'true'
                  }]"
                  :disabled="showAnswer"
                >
                  ✓ 正确
                </button>
                <button
                  @click="!showAnswer && selectOption('false')"
                  :class="['tf-button', 'false-btn', {
                    selected: userAnswer === 'false',
                    correct: showAnswer && currentQuestion.correct_answer === 'false',
                    wrong: showAnswer && userAnswer === 'false' && currentQuestion.correct_answer !== 'false'
                  }]"
                  :disabled="showAnswer"
                >
                  ✗ 错误
                </button>
              </div>
            </div>
            
            <!-- 填空题 -->
            <div v-else-if="currentQuestion.type === 'fill_blank'" class="fill-blank-area">
              <p class="blank-question">{{ currentQuestion.text }}</p>
              <div class="blank-input-wrapper">
                <input
                  v-model="userAnswer"
                  type="text"
                  class="blank-input"
                  placeholder="请填入答案"
                  :disabled="showAnswer"
                  @keyup.enter="!showAnswer && submitAnswer()"
                >
                <span v-if="currentQuestion.blank" class="blank-hint">提示: {{ currentQuestion.blank }}</span>
              </div>
            </div>
            
            <!-- 多选题 -->
            <div v-else-if="currentQuestion.type === 'multiple_choice'" class="multiple-choice-area">
              <p class="mc-hint">选择所有正确的选项</p>
              <div class="mc-options">
                <div
                  v-for="(option, index) in currentQuestion.options"
                  :key="index"
                  :class="['mc-option', {
                    selected: userAnswer && userAnswer.includes(option),
                    correct: showAnswer && currentQuestion.correct_answer && currentQuestion.correct_answer.includes(option),
                    wrong: showAnswer && userAnswer && userAnswer.includes(option) && currentQuestion.correct_answer && !currentQuestion.correct_answer.includes(option)
                  }]"
                  @click="!showAnswer && toggleMultipleChoice(option)"
                >
                  <input 
                    type="checkbox" 
                    :checked="userAnswer && userAnswer.includes(option)"
                    :disabled="showAnswer"
                  >
                  <span class="option-label">{{ String.fromCharCode(65 + index) }}</span>
                  <span class="option-text">{{ option }}</span>
                </div>
              </div>
            </div>
            
            <!-- 配对题 -->
            <div v-else-if="currentQuestion.type === 'matching'" class="matching-area">
              <p class="matching-hint">将左侧项目与右侧项目配对</p>
              <div class="matching-container">
                <div class="matching-left">
                  <div
                    v-for="(pair, index) in currentQuestion.pairs"
                    :key="`left-${index}`"
                    :class="['matching-item', 'left-item', {
                      selected: matchingSelection && matchingSelection.left === index
                    }]"
                    @click="!showAnswer && selectMatchingLeft(index)"
                  >
                    {{ pair.left }}
                  </div>
                </div>
                <div class="matching-right">
                  <div
                    v-for="(pair, index) in currentQuestion.pairs"
                    :key="`right-${index}`"
                    :class="['matching-item', 'right-item', {
                      selected: matchingSelection && matchingSelection.right === index
                    }]"
                    @click="!showAnswer && selectMatchingRight(index)"
                  >
                    {{ pair.right }}
                  </div>
                </div>
              </div>
              <div v-if="userAnswer && Object.keys(userAnswer).length > 0" class="matching-pairs">
                <div v-for="(rightIdx, leftIdx) in userAnswer" :key="`pair-${leftIdx}`" class="pair-line">
                  {{ currentQuestion.pairs[leftIdx].left }} → {{ currentQuestion.pairs[rightIdx].right }}
                </div>
              </div>
            </div>
            
            <!-- 排序题 -->
            <div v-else-if="currentQuestion.type === 'ordering'" class="ordering-area">
              <p class="ordering-hint">按正确顺序排列以下项目</p>
              <draggable
                v-model="dragItems"
                :disabled="showAnswer"
                class="ordering-list"
                item-key="id"
              >
                <template #item="{element, index}">
                  <div class="ordering-item">
                    <span class="order-number">{{ index + 1 }}</span>
                    <span class="order-text">{{ element.text }}</span>
                  </div>
                </template>
              </draggable>
              <p class="ordering-hint-bottom">💡 拖动项目调整顺序</p>
            </div>
            
            <!-- 拖拽排序题 -->
            <div v-else-if="currentQuestion.type === 'drag'" class="drag-area">
              <draggable 
                v-model="dragItems" 
                :disabled="showAnswer"
                class="drag-list"
                item-key="id"
              >
                <template #item="{element, index}">
                  <div class="drag-item">
                    <span class="drag-index">{{ index + 1 }}</span>
                    <span>{{ element.text }}</span>
                  </div>
                </template>
              </draggable>
              <p class="drag-hint">💡 拖动选项调整顺序</p>
            </div>
            
            <!-- 视频/音频题 -->
            <div v-else-if="currentQuestion.type === 'video' || currentQuestion.type === 'audio'" class="media-container">
              <video 
                v-if="currentQuestion.type === 'video'" 
                ref="mediaRef"
                :src="currentQuestion.media_url" 
                controls 
                class="media-player"
                @ended="onMediaEnded"
                @timeupdate="onMediaTimeUpdate"
              ></video>
              <audio 
                v-else 
                ref="mediaRef"
                :src="currentQuestion.media_url" 
                controls 
                class="media-player"
                @ended="onMediaEnded"
                @timeupdate="onMediaTimeUpdate"
              ></audio>
              <p v-if="!mediaWatched" class="media-hint">请完整观看/收听后继续</p>
            </div>
            <!-- 模拟/策略题 -->
            <div v-else-if="currentQuestion.type === 'simulation'" class="simulation-area">
              <h4>🔧 模拟决策：分配预算</h4>
              <p class="sim-hint">将 100 点预算分配到以下项目（可不满）：</p>
              <div class="sim-grid">
                <div class="sim-item">
                  <label>反偷猎 (antiPoaching): {{ userAnswer.antiPoaching || userAnswer.value?.antiPoaching || 0 }}%</label>
                  <input type="range" min="0" max="100" v-model.number="userAnswer.value.antiPoaching" @input="onSimChange" />
                </div>
                <div class="sim-item">
                  <label>栖息地恢复 (habitatRestoration): {{ userAnswer.value?.habitatRestoration || 0 }}%</label>
                  <input type="range" min="0" max="100" v-model.number="userAnswer.value.habitatRestoration" @input="onSimChange" />
                </div>
                <div class="sim-item">
                  <label>社区教育 (communityEducation): {{ userAnswer.value?.communityEducation || 0 }}%</label>
                  <input type="range" min="0" max="100" v-model.number="userAnswer.value.communityEducation" @input="onSimChange" />
                </div>
              </div>
              <div class="sim-footer">
                <p>当前总分配: {{ simTotal }}%</p>
                <p class="sim-note">提示：不同分配会影响模拟评分，尝试找到平衡策略！</p>
              </div>
            </div>
          </div>
          
          <!-- 答案反馈 -->
          <div v-if="showAnswer" class="answer-feedback">
            <div :class="['feedback-message', isCorrect ? 'correct' : 'wrong']">
              <div class="feedback-icon">{{ isCorrect ? '🎉' : '😔' }}</div>
              <h3>{{ isCorrect ? '回答正确！' : '回答错误' }}</h3>
              <p v-if="!isCorrect">正确答案: {{ answerFeedback.correct_answer }}</p>
            </div>
            <div class="explanation">
              <h4>💡 知识解释</h4>
              <p>{{ answerFeedback.explanation }}</p>
            </div>
            <div class="feedback-actions">
              <button @click="nextQuestion" class="btn btn-primary btn-large">
                {{ currentQuestionIndex < questions.length - 1 ? '下一题 →' : '完成关卡 🏁' }}
              </button>
            </div>
          </div>
          
          <!-- 提交按钮 -->
          <div v-else class="question-actions">
            <button 
              @click="submitAnswer" 
              :disabled="!canSubmit"
              class="btn btn-primary btn-large"
            >
              提交答案
            </button>
          </div>
        </div>
        
        <!-- 关卡完成界面 -->
        <div v-if="levelCompleted" class="level-complete">
          <div class="complete-card">
            <h2 class="complete-title">🎊 恭喜通过关卡！</h2>
            <div class="complete-stats">
              <div class="stat-item">
                <div class="stat-value">{{ completionData.pass_rate }}%</div>
                <div class="stat-label">正确率</div>
              </div>
              <div class="stat-item">
                <div class="stat-value">🍌 {{ completionData.reward_coins }}</div>
                <div class="stat-label">获得奖励</div>
              </div>
              <div v-if="completionData.badge_earned" class="stat-item">
                <div class="stat-value">🏅</div>
                <div class="stat-label">获得勋章</div>
              </div>
            </div>
            <div v-if="completionData.next_level_unlocked" class="unlock-notice">
              ✨ 下一关卡已解锁！
            </div>
            <button @click="backToMap" class="btn btn-primary btn-large">
              返回地图
            </button>
          </div>
        </div>
      </div>
      
      <!-- 个人中心 -->
      <div v-else-if="currentView === 'profile'" class="profile-view">
        <h2 class="view-title">👤 个人中心</h2>
        
        <div class="profile-grid">
          <!-- 基本信息卡片 -->
          <div class="profile-card">
            <h3>基本信息</h3>
            <div class="profile-info">
              <div class="avatar-section">
                <img :src="`/avatars/${userStats.user_info?.avatar || 'default_monkey.png'}`" class="large-avatar" alt="avatar">
                <button @click="editingProfile = !editingProfile" class="btn btn-small">
                  {{ editingProfile ? '取消' : '编辑' }}
                </button>
              </div>
              <div class="info-section">
                <div v-if="!editingProfile" class="info-display">
                  <p><strong>用户名:</strong> {{ userStats.user_info?.username }}</p>
                  <p><strong>昵称:</strong> {{ userStats.user_info?.nickname }}</p>
                  <p><strong>等级:</strong> Lv.{{ userStats.user_info?.level }} ({{ userStats.user_info?.exp }} EXP)</p>
                  <p><strong>香蕉币:</strong> 🍌 {{ userStats.banana_coins }}</p>
                </div>
                <div v-else class="info-edit">
                  <div class="form-group">
                    <label>昵称</label>
                    <input v-model="editForm.nickname" type="text" placeholder="输入昵称">
                  </div>
                  <button @click="updateProfile" class="btn btn-primary">保存修改</button>
                </div>
              </div>
            </div>
          </div>
          
          <!-- 统计数据卡片 -->
          <div class="profile-card">
            <h3>游戏统计</h3>
            <div class="stats-grid">
              <div class="stat-box">
                <div class="stat-number">{{ userStats.levels_completed }}</div>
                <div class="stat-label">已完成关卡</div>
              </div>
              <div class="stat-box">
                <div class="stat-number">{{ userStats.total_answers }}</div>
                <div class="stat-label">总答题数</div>
              </div>
              <div class="stat-box">
                <div class="stat-number">{{ userStats.accuracy_rate }}%</div>
                <div class="stat-label">正确率</div>
              </div>
              <div class="stat-box">
                <div class="stat-number">{{ userStats.badges_earned }}</div>
                <div class="stat-label">勋章数量</div>
              </div>
            </div>
          </div>
          
          <!-- 勋章展示 -->
          <div class="profile-card badges-card">
            <h3>我的勋章 🏅</h3>
            <div v-if="userBadges.length > 0" class="badges-grid">
              <div v-for="badge in userBadges" :key="badge.id" class="badge-item">
                <img :src="`/badges/${badge.icon_url}`" :alt="badge.name" class="badge-icon">
                <p class="badge-name">{{ badge.name }}</p>
                <p class="badge-date">{{ formatDate(badge.earned_at) }}</p>
              </div>
            </div>
            <div v-else class="empty-state">
              暂无勋章，快去闯关吧！
            </div>
          </div>
        </div>
      </div>
      
      <!-- 头像商店 -->
      <div v-else-if="currentView === 'shop'" class="shop-view">
        <h2 class="view-title">🏪 头像商店</h2>
        <p class="shop-balance">当前拥有: 🍌 {{ userStats.banana_coins }}</p>
        
        <div class="shop-grid">
          <div 
            v-for="avatar in shopAvatars" 
            :key="avatar.id"
            :class="['shop-item', `rarity-${avatar.rarity}`]"
          >
            <img :src="`/avatars/${avatar.image_url}`" :alt="avatar.name" class="shop-avatar">
            <h4>{{ avatar.name }}</h4>
            <p class="rarity">{{ getRarityText(avatar.rarity) }}</p>
            <p class="price">🍌 {{ avatar.price }}</p>
            <button 
              @click="purchaseAvatar(avatar)" 
              :disabled="(Number(userStats.banana_coins) || displayedCoins) < avatar.price || isPurchased(avatar.id)"
              class="btn btn-primary"
            >
              {{ isPurchased(avatar.id) ? '已拥有' : '购买' }}
            </button>
          </div>
        </div>
      </div>

      <!-- 管理后台 -->
      <AdminPanel v-else-if="currentView === 'admin'" @close="currentView = 'map'" />
    </main>
    
    <!-- 登录模态框 -->
    <div v-if="showLogin" class="modal" @click.self="showLogin = false">
      <div class="modal-content">
        <button class="modal-close" @click="showLogin = false">✕</button>
        <h2>🔑 登录</h2>
        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label>用户名</label>
            <input v-model="loginForm.username" type="text" required>
          </div>
          <div class="form-group">
            <label>密码</label>
            <input v-model="loginForm.password" type="password" required>
          </div>
          <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
            {{ loading ? '登录中...' : '登录' }}
          </button>
          <p class="modal-hint">💡 测试账号: admin / admin123</p>
        </form>
      </div>
    </div>
    
    <!-- 注册模态框 -->
    <div v-if="showRegister" class="modal" @click.self="showRegister = false">
      <div class="modal-content">
        <button class="modal-close" @click="showRegister = false">✕</button>
        <h2>🎮 注册</h2>
        <form @submit.prevent="handleRegister">
          <div class="form-group">
            <label>用户名</label>
            <input v-model="registerForm.username" type="text" required minlength="3">
          </div>
          <div class="form-group">
            <label>邮箱</label>
            <input v-model="registerForm.email" type="email" required>
          </div>
          <div class="form-group">
            <label>密码</label>
            <input v-model="registerForm.password" type="password" required minlength="6">
          </div>
          <div class="form-group">
            <label>昵称</label>
            <input v-model="registerForm.nickname" type="text" placeholder="选填">
          </div>
          <button type="submit" class="btn btn-primary btn-block" :disabled="loading">
            {{ loading ? '注册中...' : '注册' }}
          </button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useUserStore } from './store'
import { apiClient } from './services/api'
import draggable from 'vuedraggable'
import AdminPanel from './AdminPanel.vue'
import StarMap from './StarMap.vue'

const store = useUserStore()

// 视图状态
const currentView = ref('map')
const showLogin = ref(false)
const showRegister = ref(false)
const loading = ref(false)
const editingProfile = ref(false)

// Toast 通知
const toast = reactive({
  show: false,
  message: '',
  type: 'success' // success, error, info
})

function showToast(message, type = 'success') {
  toast.message = message
  toast.type = type
  toast.show = true
  setTimeout(() => {
    toast.show = false
  }, 3000)
}

// 表单数据
const loginForm = reactive({
  username: '',
  password: ''
})

const registerForm = reactive({
  username: '',
  email: '',
  password: '',
  nickname: ''
})

const editForm = reactive({
  nickname: '',
  avatar: ''
})

// 游戏数据
const levels = ref([])
const selectedLevel = ref(null)
const questions = ref([])
const currentQuestionIndex = ref(0)
const currentQuestion = computed(() => questions.value[currentQuestionIndex.value])
const userAnswer = ref(null)
const collectedAnswers = ref([])
const dragItems = ref([])
const mediaWatched = ref(false)
const mediaRef = ref(null)
const mediaReported = ref(false)
const showAnswer = ref(false)
const answerFeedback = ref({})
const isCorrect = ref(false)
const gameScore = ref(0)
const levelCompleted = ref(false)
const completionData = ref({})
const matchingSelection = ref(null)  // 配对题选择

// 用户数据
const userStats = ref({
  banana_coins: 0,
  levels_completed: 0,
  total_answers: 0,
  correct_answers: 0,
  accuracy_rate: 0,
  badges_earned: 0,
  user_info: {},
  is_admin: false,
  level: 1
})
const userBadges = ref([])
const shopAvatars = ref([])
const purchasedAvatars = ref([])
const userUnlockedLevels = ref([])

const displayedCoins = ref(0)
const coinPop = ref(false)

async function animateCoins(oldVal, newVal) {
  const steps = 20
  const duration = 600
  const delay = Math.max(10, Math.floor(duration / steps))
  const delta = (newVal - oldVal) / steps
  coinPop.value = true
  for (let i = 1; i <= steps; i++) {
    // eslint-disable-next-line no-await-in-loop
    displayedCoins.value = Math.round(oldVal + delta * i)
    // small delay
    // eslint-disable-next-line no-await-in-loop
    await new Promise(r => setTimeout(r, delay))
  }
  setTimeout(() => { coinPop.value = false }, 300)
}

// 计算属性
const overallProgress = computed(() => {
  if (levels.value.length === 0) return 0
  const completed = levels.value.filter(l => l.status === 'completed').length
  return Math.round((completed / levels.value.length) * 100)
})

const canSubmit = computed(() => {
  if (!currentQuestion.value) return false
  
  const type = currentQuestion.value.type
  
  if (type === 'choice' || type === 'true_false') {
    return userAnswer.value !== null
  } else if (type === 'fill_blank') {
    return userAnswer.value && userAnswer.value.trim().length > 0
  } else if (type === 'multiple_choice') {
    return userAnswer.value && userAnswer.value.length > 0
  } else if (type === 'matching') {
    return userAnswer.value && Object.keys(userAnswer.value).length > 0
  } else if (type === 'ordering' || type === 'drag') {
    return dragItems.value.length > 0
  } else if (type === 'video' || type === 'audio') {
    return mediaWatched.value
  } else if (type === 'short_answer') {
    return userAnswer.value && userAnswer.value.trim().length > 0
  } else if (type === 'simulation') {
    // simulation 需要至少有一项分配 > 0
    if (!userAnswer.value) return false
    const vals = Object.values(userAnswer.value).map(v => Number(v) || 0)
    const sum = vals.reduce((s, n) => s + n, 0)
    return sum > 0
  }
  return false
})

// 方法
async function handleLogin() {
  loading.value = true
  try {
    await store.login(loginForm)
    showToast('登录成功！')
    showLogin.value = false
    // 更新 is_admin 信息
    if (store.user) {
      userStats.value.is_admin = store.user.is_admin || false
    }
    // 确保切换到地图视图
    currentView.value = 'map'
    // 加载游戏数据
    await Promise.all([
      loadLevels(),
      loadUserData(),
      loadShopAvatars()
    ])
  } catch (error) {
    showToast(error.response?.data?.error || '登录失败', 'error')
  } finally {
    loading.value = false
  }
}

async function handleRegister() {
  loading.value = true
  try {
    await store.register(registerForm)
    showToast('注册成功！')
    showRegister.value = false
    // 更新 is_admin 信息
    if (store.user) {
      userStats.value.is_admin = store.user.is_admin || false
    }
    // 确保切换到地图视图
    currentView.value = 'map'
    // 加载游戏数据
    await Promise.all([
      loadLevels(),
      loadUserData(),
      loadShopAvatars()
    ])
  } catch (error) {
    showToast(error.response?.data?.error || '注册失败', 'error')
  } finally {
    loading.value = false
  }
}

function handleLogout() {
  store.logout()
  showToast('已退出登录')
  currentView.value = 'map'
}

async function loadLevels() {
  try {
    const response = await apiClient.get('/game/levels')
    console.log('关卡数据:', response)

    let rawLevels = []
    if (Array.isArray(response)) {
      rawLevels = response
    } else if (response && typeof response === 'object') {
      rawLevels = response.levels || response.data || []
    }

    // 规范化关卡数据，兼容 StarMap 期望的字段
    levels.value = rawLevels.map(l => {
      const unlocked = !!(l.unlocked || (userUnlockedLevels.value && userUnlockedLevels.value.includes(l.id)))
      const completed = !!l.completed
      const status = !unlocked ? 'locked' : (completed ? 'completed' : 'unlocked')
      return {
        id: l.id,
        level_number: l.id,
        title: l.title || l.name,
        description: l.description || l.summary || '',
        reward_coins: l.reward_coins || l.reward || 0,
        mechanics: l.mechanics || l.mechanics || [],
        difficulty: l.difficulty || 'medium',
        status: status,
        progress: l.progress || null
      }
    })
    
    if (levels.value.length === 0) {
      console.warn('警告: 没有获取到任何关卡数据')
    }
  } catch (error) {
    console.error('加载关卡错误:', error)
    console.error('错误详情:', {
      message: error.message,
      status: error.response?.status,
      data: error.response?.data,
      config: error.config
    })
    showToast('加载关卡失败: ' + (error.message || '未知错误'), 'error')
  }
}

async function loadUserData() {
  try {
    const [statsRes, badgesRes, avatarsRes] = await Promise.all([
      apiClient.get('/users/stats').catch(err => {
        console.error('获取用户统计失败:', err)
        return null
      }),
      apiClient.get('/users/badges').catch(err => {
        console.error('获取勋章失败:', err)
        return null
      }),
      apiClient.get('/users/purchased-avatars').catch(err => {
        console.error('获取已购头像失败:', err)
        return null
      })
    ])
    
    userStats.value = statsRes || {}
    userBadges.value = badgesRes || []
    // 支持后端返回 { avatars: [...] } 或直接返回数组
    if (avatarsRes && Array.isArray(avatarsRes)) {
      purchasedAvatars.value = avatarsRes
    } else if (avatarsRes && avatarsRes.avatars && Array.isArray(avatarsRes.avatars)) {
      purchasedAvatars.value = avatarsRes.avatars
    } else {
      purchasedAvatars.value = []
    }
    // 初始化或更新展示用的金币数（平滑过渡由 animateCoins 处理）
    if (typeof userStats.value.banana_coins !== 'undefined') {
      // 如果当前 displayedCoins 是 0 或者不同步，则直接设置（首次加载）
      if (!displayedCoins.value) {
        displayedCoins.value = userStats.value.banana_coins
      }
    }
    
    console.log('用户数据加载完成:', {
      stats: userStats.value,
      badges: userBadges.value,
      avatars: purchasedAvatars.value
    })
    // 获取用户 profile，以便拿到 unlocked_levels 列表用于关卡显示逻辑
    try {
      const profileRes = await apiClient.get('/users/profile')
      const profile = profileRes.user || profileRes
      userUnlockedLevels.value = profile.unlocked_levels || []
      // reload levels mapping with unlocked info
      await loadLevels()
    } catch (e) {
      console.warn('获取用户 profile 失败，关卡解锁信息可能不完整', e)
    }
  } catch (error) {
    console.error('加载用户数据失败:', error)
    showToast('加载用户数据失败: ' + (error.message || '未知错误'), 'error')
  }
}

async function selectLevel(level) {
  if (level.status === 'locked') {
    showToast('此关卡尚未解锁', 'error')
    return
  }
  
  selectedLevel.value = level
  currentView.value = 'game'
  
  try {
  // 加载关卡详情
  const response = await apiClient.get(`/game/levels/${level.id}`)
    
    // 转换后端字段名为前端期望的格式
    questions.value = (response.questions || []).map(q => ({
      ...q,
      type: q.question_type || q.type,
      text: q.question_text || q.text
    }))
    
    // 开始关卡
    await apiClient.post(`/game/levels/${level.id}/start`)

    // 清空本关提交记录
    collectedAnswers.value = []
    
    // 重置游戏状态
    currentQuestionIndex.value = 0
    gameScore.value = 0
    levelCompleted.value = false
    resetQuestion()
  } catch (error) {
    console.error('加载关卡失败:', error)
    showToast('加载关卡失败', 'error')
    currentView.value = 'map'
  }
}

function resetQuestion() {
  userAnswer.value = null
  showAnswer.value = false
  mediaWatched.value = false
  mediaReported.value = false
  answerFeedback.value = {}
  matchingSelection.value = null
  
  if (currentQuestion.value?.type === 'drag' || currentQuestion.value?.type === 'ordering') {
    dragItems.value = (currentQuestion.value.options || currentQuestion.value.items || []).map((text, index) => ({
      id: index,
      text: text
    }))
  } else if (currentQuestion.value?.type === 'multiple_choice') {
    userAnswer.value = []
  } else if (currentQuestion.value?.type === 'matching') {
    userAnswer.value = {}
  } else if (currentQuestion.value?.type === 'short_answer') {
    userAnswer.value = ''
  } else if (currentQuestion.value?.type === 'simulation') {
    userAnswer.value = { antiPoaching: 0, habitatRestoration: 0, communityEducation: 0 }
  }
}

function onMediaTimeUpdate(e) {
  try {
    const media = e.target || mediaRef.value
    if (!media || !media.duration || isNaN(media.duration)) return
    const pct = (media.currentTime || 0) / media.duration
    if (pct >= 0.98) {
      mediaWatched.value = true
      // 只上报一次，避免频繁请求
      if (!mediaReported.value && selectedLevel.value && currentQuestion.value) {
        mediaReported.value = true
        try {
          apiClient.post(`/game/levels/${selectedLevel.value.id}/media_progress`, {
            question_id: currentQuestion.value.id,
            percent: Math.round(pct * 10000) / 100, // 保留两位小数
            watched_seconds: media.currentTime || 0,
            total_seconds: media.duration || 0
          }).catch(() => {})
        } catch (err) {
          // 忽略上报错误
        }
      }
    }
  } catch (err) {
    // ignore
  }
}

function onMediaEnded(e) {
  try {
    const media = e.target || mediaRef.value
    if (!media) return
    mediaWatched.value = true
    if (!mediaReported.value && selectedLevel.value && currentQuestion.value) {
      mediaReported.value = true
      try {
        apiClient.post(`/game/levels/${selectedLevel.value.id}/media_progress`, {
          question_id: currentQuestion.value.id,
          percent: 100,
          watched_seconds: media.currentTime || 0,
          total_seconds: media.duration || 0
        }).catch(() => {})
      } catch (err) {
        // ignore
      }
    }
  } catch (err) {}
}

function selectOption(option) {
  userAnswer.value = option
}

function toggleMultipleChoice(option) {
  if (!userAnswer.value) {
    userAnswer.value = []
  }
  const index = userAnswer.value.indexOf(option)
  if (index > -1) {
    userAnswer.value.splice(index, 1)
  } else {
    userAnswer.value.push(option)
  }
}

function selectMatchingLeft(index) {
  if (!matchingSelection.value) {
    matchingSelection.value = {}
  }
  if (matchingSelection.value.left === index) {
    matchingSelection.value.left = null
  } else {
    matchingSelection.value.left = index
  }
  
  // 如果两端都选中，自动配对
  if (matchingSelection.value.left !== null && matchingSelection.value.right !== null) {
    if (!userAnswer.value) {
      userAnswer.value = {}
    }
    userAnswer.value[matchingSelection.value.left] = matchingSelection.value.right
    matchingSelection.value = null
  }
}

function selectMatchingRight(index) {
  if (!matchingSelection.value) {
    matchingSelection.value = {}
  }
  if (matchingSelection.value.right === index) {
    matchingSelection.value.right = null
  } else {
    matchingSelection.value.right = index
  }
  
  // 如果两端都选中，自动配对
  if (matchingSelection.value.left !== null && matchingSelection.value.right !== null) {
    if (!userAnswer.value) {
      userAnswer.value = {}
    }
    userAnswer.value[matchingSelection.value.left] = matchingSelection.value.right
    matchingSelection.value = null
  }
}

async function submitAnswer() {
  if (!canSubmit.value) return
  
  let answer = userAnswer.value
  
  if (currentQuestion.value.type === 'drag' || currentQuestion.value.type === 'ordering') {
    answer = JSON.stringify(dragItems.value.map(item => item.text))
  } else if (currentQuestion.value.type === 'video' || currentQuestion.value.type === 'audio') {
    answer = 'watched'
  } else if (currentQuestion.value.type === 'multiple_choice') {
    answer = JSON.stringify(userAnswer.value)
  } else if (currentQuestion.value.type === 'matching') {
    answer = JSON.stringify(userAnswer.value)
  } else if (currentQuestion.value.type === 'fill_blank') {
    answer = userAnswer.value.trim()
  } else if (currentQuestion.value.type === 'short_answer') {
    answer = userAnswer.value.trim()
  } else if (currentQuestion.value.type === 'simulation') {
    answer = JSON.stringify(userAnswer.value)
  }
  
  try {
    const response = await apiClient.post(`/questions/${currentQuestion.value.id}/answer`, {
      answer: answer,
      time_spent: 0
    })
    
    answerFeedback.value = response
    isCorrect.value = response.is_correct
    showAnswer.value = true
    
    if (isCorrect.value) {
      gameScore.value += response.points_earned
      showToast(`+${response.points_earned} 分`, 'success')
    }

    // 收集当前题答案用于整关提交
    try {
      collectedAnswers.value.push({ question_id: currentQuestion.value.id, answer: answer })
    } catch (e) {
      console.error('收集答案失败', e)
    }
  } catch (error) {
    showToast('提交失败', 'error')
  }
}

async function nextQuestion() {
  if (currentQuestionIndex.value < questions.value.length - 1) {
    currentQuestionIndex.value++
    resetQuestion()
  } else {
    // 完成关卡
    await completeLevel()
  }
}

async function completeLevel() {
  try {
    // 先整关提交答案进行判分
    const submitRes = await apiClient.post(`/game/levels/${selectedLevel.value.id}/submit`, { answers: collectedAnswers.value })
    completionData.value = submitRes

    if (submitRes.passed) {
      // 标记完成并领取奖励
      let completeRes = null
      try {
        completeRes = await apiClient.post(`/game/levels/${selectedLevel.value.id}/complete`)
      } catch (err) {
        // 如果 /complete 失败，显示友好提示并继续刷新数据以保持一致性
        console.error('complete 接口失败', err)
        showToast(err.data?.message || err.message || '领取奖励失败，请稍后重试', 'error')
        // 仍然尝试刷新数据以保持前端一致性
      }

      // 合并提交结果与完成结果（若有）
      completionData.value = Object.assign({}, submitRes, completeRes || {})
      levelCompleted.value = true

      // 刷新关卡与用户数据，并在金币变化时播放动画
      const oldCoins = userStats.value.banana_coins || displayedCoins.value || 0
      // 如果 /complete 返回了 user_coins 字段，优先使用它来更新 UI（避免多余请求）
      if (completeRes && typeof completeRes.user_coins === 'number') {
        const newCoins = completeRes.user_coins
        // 先更新本地状态，再触发动画
        userStats.value.banana_coins = newCoins
        await animateCoins(oldCoins, newCoins)
      } else {
        // 否则刷新后端数据再比较并动画
        await loadLevels()
        await loadUserData()
        const newCoins = userStats.value.banana_coins || 0
        if (newCoins !== oldCoins) {
          await animateCoins(oldCoins, newCoins)
        }
      }

      // 清空收集答案
      collectedAnswers.value = []
    } else {
      showToast('未通过关卡，继续努力！', 'error')
      currentView.value = 'map'
    }
  } catch (error) {
    console.error('完成关卡失败', error)
    showToast('关卡完成失败', 'error')
  }
}

function exitGame() {
  if (confirm('确定要退出当前关卡吗？进度将不会保存。')) {
    currentView.value = 'map'
  }
}

function backToMap() {
  levelCompleted.value = false
  currentView.value = 'map'
}

async function updateProfile() {
  try {
    await apiClient.put('/users/profile', editForm)
    showToast('更新成功')
    editingProfile.value = false
    await loadUserData()
  } catch (error) {
    showToast('更新失败', 'error')
  }
}

async function loadShopAvatars() {
  try {
    const response = await apiClient.get('/shop/avatars')
    // 检查响应格式
    if (Array.isArray(response)) {
      shopAvatars.value = response
    } else if (response && response.avatars) {
      shopAvatars.value = response.avatars
    } else {
      shopAvatars.value = []
    }
    console.log('商店头像加载完成:', shopAvatars.value)
  } catch (error) {
    console.error('加载商店失败:', error)
    showToast('加载商店失败: ' + (error.message || '未知错误'), 'error')
  }
}

// simulation helpers
const simTotal = computed(() => {
  if (!userAnswer.value) return 0
  const v = userAnswer.value
  return (Number(v.antiPoaching || 0) + Number(v.habitatRestoration || 0) + Number(v.communityEducation || 0))
})

function onSimChange() {
  // keep values as numbers
  if (!userAnswer.value) return
  userAnswer.value.antiPoaching = Number(userAnswer.value.antiPoaching || 0)
  userAnswer.value.habitatRestoration = Number(userAnswer.value.habitatRestoration || 0)
  userAnswer.value.communityEducation = Number(userAnswer.value.communityEducation || 0)
}

async function purchaseAvatar(avatar) {
  try {
    const response = await apiClient.post(`/shop/avatars/${avatar.id}/purchase`)
    showToast('购买成功！')
    await loadUserData()
    await loadShopAvatars()
  } catch (error) {
    showToast(error.response?.data?.error || '购买失败', 'error')
  }
}

function isPurchased(avatarId) {
  return purchasedAvatars.value.some(a => a.id === avatarId)
}

// 工具函数
function getLevelIcon(levelNumber) {
  const icons = ['🌟', '🐵', '🦍', '🧬', '🏆']
  return icons[levelNumber - 1] || '🎯'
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
    choice: '单选题',
    true_false: '判断题',
    fill_blank: '填空题',
    multiple_choice: '多选题',
    matching: '配对题',
    ordering: '排序题',
    drag: '拖拽题',
    video: '视频题',
    audio: '音频题'
    ,
    short_answer: '简答题',
    simulation: '模拟题'
  }
  return map[type] || type
}

function getRarityText(rarity) {
  const map = {
    common: '普通',
    uncommon: '罕见',
    rare: '稀有',
    epic: '史诗',
    legendary: '传说'
  }
  return map[rarity] || rarity
}

function getMechanicIcon(m) {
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

function getMechanicLabel(m) {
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

function formatDate(dateString) {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('zh-CN')
}

// 生命周期
onMounted(async () => {
  if (store.isAuthenticated && store.user) {
    userStats.value.is_admin = store.user.is_admin || false
    await Promise.all([
      loadLevels(),
      loadUserData(),
      loadShopAvatars()
    ])
  }
  // 不在此处监听全局未认证事件（由 App.vue 统一处理），避免重复更新导致的渲染冲突
})

watch(() => store.isAuthenticated, async (newVal) => {
  if (newVal) {
    await Promise.all([
      loadLevels(),
      loadUserData(),
      loadShopAvatars()
    ])
  }
})
</script>

<style scoped>
/* ===== 全局样式 ===== */
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app-game {
  min-height: 100vh;
  background: linear-gradient(135deg, #1e3c72 0%, #2a5298 50%, #7e22ce 100%);
  font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
  color: #333;
  overflow-x: hidden;
}

/* ===== 背景动画 ===== */
.game-background {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: linear-gradient(45deg, #667eea 0%, #764ba2 25%, #f093fb 50%, #4facfe 75%, #00f2fe 100%);
  background-size: 400% 400%;
  animation: gradient 15s ease infinite;
  z-index: 0;
}

@keyframes gradient {
  0% { background-position: 0% 50%; }
  50% { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}

/* ===== 导航栏 ===== */
.navbar {
  position: sticky;
  top: 0;
  z-index: 100;
  background: rgba(255, 255, 255, 0.95);
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  padding: 1rem 2rem;
  border-bottom: 3px solid #667eea;
}

.navbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 2rem;
}

.navbar-brand h1 {
  font-size: 1.8rem;
  background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 800;
  letter-spacing: 1px;
}

.navbar-menu {
  display: flex;
  gap: 1.5rem;
  flex: 1;
  justify-content: center;
}

.nav-btn {
  padding: 0.6rem 1.2rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
  font-size: 0.95rem;
}

.nav-btn:hover:not(:disabled) {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.nav-btn.active {
  background: linear-gradient(135deg, #f093fb, #f5576c);
  box-shadow: 0 8px 20px rgba(245, 87, 108, 0.4);
}

.nav-btn.admin-btn {
  background: linear-gradient(135deg, #f59e0b, #dc2626);
}

.nav-btn.admin-btn:hover {
  box-shadow: 0 8px 20px rgba(245, 158, 11, 0.4);
}

.nav-btn.admin-btn.active {
  background: linear-gradient(135deg, #ec4899, #dc2626);
  box-shadow: 0 8px 20px rgba(236, 72, 153, 0.4);
}

.navbar-actions {
  display: flex;
  align-items: center;
  gap: 1.5rem;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 1rem;
  font-weight: 600;
}

.level-badge {
  background: linear-gradient(135deg, #f093fb, #f5576c);
  color: white;
  padding: 0.4rem 0.8rem;
  border-radius: 12px;
  font-weight: 700;
}

.coins {
  font-size: 1.1rem;
  font-weight: 700;
  color: #f5af19;
}

.coin-pop {
  transform: translateY(-6px) scale(1.06);
  transition: transform 0.25s ease;
  text-shadow: 0 6px 14px rgba(245, 175, 25, 0.35);
}

.btn-logout {
  padding: 0.5rem 1rem;
  background: linear-gradient(135deg, #f5576c, #f093fb);
  color: white;
  border: none;
  border-radius: 20px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
}

.btn-logout:hover {
  transform: scale(1.05);
  box-shadow: 0 6px 15px rgba(245, 87, 108, 0.3);
}

.auth-buttons {
  display: flex;
  gap: 1rem;
}

.btn {
  padding: 0.6rem 1.2rem;
  border: none;
  border-radius: 25px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
  font-size: 0.95rem;
}

.btn-login {
  background: white;
  color: #667eea;
  border: 2px solid #667eea;
}

.btn-login:hover {
  background: #667eea;
  color: white;
}

.btn-register {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
}

.btn-register:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

/* ===== 主内容区 ===== */
.main-content {
  position: relative;
  z-index: 10;
  padding: 2rem;
  max-width: 1400px;
  margin: 0 auto;
  min-height: calc(100vh - 80px);
}

/* ===== 欢迎页面 ===== */
.welcome-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: calc(100vh - 100px);
}

.welcome-card {
  background: white;
  border-radius: 20px;
  padding: 3rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.2);
  text-align: center;
  max-width: 800px;
  animation: slideUp 0.6s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.welcome-title {
  font-size: 3rem;
  background: linear-gradient(135deg, #667eea, #764ba2, #f093fb);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  margin-bottom: 1rem;
  font-weight: 800;
}

.welcome-subtitle {
  font-size: 1.3rem;
  color: #666;
  margin-bottom: 2rem;
}

.welcome-features {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 2rem;
  margin: 3rem 0;
}

.feature {
  padding: 2rem;
  background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
  border-radius: 15px;
  transition: all 0.3s ease;
}

.feature:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.feature-icon {
  font-size: 2.5rem;
  margin-bottom: 1rem;
}

.feature h3 {
  color: #667eea;
  margin-bottom: 0.5rem;
}

.feature p {
  color: #888;
  font-size: 0.9rem;
}

.welcome-actions {
  display: flex;
  gap: 1.5rem;
  justify-content: center;
  margin-top: 2rem;
  flex-wrap: wrap;
}

.btn-primary {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  padding: 0.8rem 2rem;
  border-radius: 30px;
  border: none;
  cursor: pointer;
  font-weight: 700;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.btn-primary:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
}

.btn-secondary {
  background: white;
  color: #667eea;
  padding: 0.8rem 2rem;
  border-radius: 30px;
  border: 2px solid #667eea;
  cursor: pointer;
  font-weight: 700;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.btn-secondary:hover {
  background: #667eea;
  color: white;
}

.btn-large {
  padding: 1rem 2.5rem;
  font-size: 1.1rem;
}

/* ===== 模态框 ===== */
.modal {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 200;
  backdrop-filter: blur(5px);
}

.modal-content {
  background: white;
  border-radius: 20px;
  padding: 2.5rem;
  max-width: 450px;
  width: 95%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: popIn 0.3s ease;
}

@keyframes popIn {
  from {
    opacity: 0;
    transform: scale(0.9);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}

.modal-close {
  position: absolute;
  top: 1.5rem;
  right: 1.5rem;
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #666;
  transition: all 0.2s ease;
}

.modal-close:hover {
  color: #f5576c;
  transform: rotate(90deg);
}

.modal-content h2 {
  color: #333;
  margin-bottom: 1.5rem;
  font-size: 1.8rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
}

.form-group {
  margin-bottom: 1.5rem;
}

.form-group label {
  display: block;
  font-weight: 600;
  color: #333;
  margin-bottom: 0.5rem;
}

.form-group input {
  width: 100%;
  padding: 0.8rem;
  border: 2px solid #e0e0e0;
  border-radius: 10px;
  font-size: 1rem;
  transition: all 0.3s ease;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 10px rgba(102, 126, 234, 0.2);
}

.btn-block {
  width: 100%;
  margin-top: 1rem;
}

.modal-hint {
  text-align: center;
  color: #999;
  font-size: 0.9rem;
  margin-top: 1rem;
}

.simulation-area {
  background: white;
  padding: 1rem;
  border-radius: 12px;
  margin-top: 1rem;
}
.sim-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: 0.8rem;
}
.sim-item label { display:block; font-weight:600; margin-bottom:0.25rem }
.sim-footer { margin-top:0.6rem; display:flex; gap:1rem; align-items:center }
.sim-note { color:#666; font-size:0.9rem }

/* ===== 星球地图 ===== */
.planet-map {
  animation: fadeIn 0.5s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.view-title {
  font-size: 2rem;
  color: white;
  margin-bottom: 2rem;
  text-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
}

.progress-bar {
  background: rgba(255, 255, 255, 0.2);
  border-radius: 20px;
  height: 30px;
  overflow: hidden;
  margin-bottom: 2rem;
  border: 2px solid white;
  position: relative;
}

.progress-fill {
  background: linear-gradient(90deg, #4facfe, #00f2fe);
  height: 100%;
  transition: width 0.4s ease;
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: white;
  font-weight: 700;
  text-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
}

.levels-container {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 2rem;
  margin-bottom: 2rem;
}

.level-card {
  background: white;
  border-radius: 15px;
  padding: 2rem;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 3px solid transparent;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
  position: relative;
  overflow: hidden;
}

.level-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.1), rgba(240, 147, 251, 0.1));
  opacity: 0;
  transition: opacity 0.3s ease;
}

.level-card:hover {
  transform: translateY(-10px);
  box-shadow: 0 20px 50px rgba(0, 0, 0, 0.2);
}

.level-card:hover::before {
  opacity: 1;
}

.level-card.status-locked {
  opacity: 0.6;
  cursor: not-allowed;
}

.level-number {
  display: inline-block;
  width: 50px;
  height: 50px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  font-size: 1.5rem;
  margin-bottom: 1rem;
}

.level-icon {
  font-size: 2.5rem;
  margin: 1rem 0;
}

.level-title {
  font-size: 1.4rem;
  color: #333;
  margin-bottom: 0.5rem;
  font-weight: 700;
}

.level-description {
  color: #666;
  margin-bottom: 1rem;
  line-height: 1.5;
}

.level-meta {
  display: flex;
  justify-content: space-between;
  margin: 1rem 0;
  font-size: 0.9rem;
}

.level-mechanics {
  display: flex;
  gap: 0.6rem;
  margin-top: 0.6rem;
  flex-wrap: wrap;
}
.mechanic {
  display: inline-flex;
  align-items: center;
  gap: 0.4rem;
  background: rgba(255,255,255,0.9);
  padding: 0.25rem 0.6rem;
  border-radius: 14px;
  font-size: 0.85rem;
  color: #333;
  box-shadow: 0 4px 12px rgba(0,0,0,0.06);
}
.mechanic-icon { font-size: 1rem }
.mechanic-label { opacity: 0.9 }

.difficulty {
  background: #f5f5f5;
  padding: 0.3rem 0.8rem;
  border-radius: 10px;
  color: #667eea;
  font-weight: 600;
}

.reward {
  color: #f5af19;
  font-weight: 700;
}

.level-status {
  margin-top: 1rem;
}

.status-badge {
  display: inline-block;
  padding: 0.5rem 1rem;
  border-radius: 15px;
  font-weight: 600;
  font-size: 0.85rem;
}

.status-badge.locked {
  background: #f5f5f5;
  color: #999;
}

.status-badge.unlocked {
  background: #d4edda;
  color: #155724;
}

.status-badge.in-progress {
  background: #fff3cd;
  color: #856404;
}

.status-badge.completed {
  background: #d1ecf1;
  color: #0c5460;
}

/* ===== 游戏视图 ===== */
.game-view {
  position: relative;
  z-index: 10;
  padding: 2rem;
  animation: fadeIn 0.5s ease;
}

.game-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 2rem;
  background: rgba(255, 255, 255, 0.95);
  padding: 1.5rem;
  border-radius: 20px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
}

.game-header h2 {
  font-size: 1.8rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  background-clip: text;
  font-weight: 700;
}

.btn-back {
  padding: 0.8rem 1.5rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  font-weight: 600;
  transition: all 0.3s ease;
  font-size: 1rem;
}

.btn-back:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 20px rgba(102, 126, 234, 0.4);
}

.game-stats {
  display: flex;
  gap: 2rem;
  font-size: 1.1rem;
  font-weight: 600;
  color: #333;
}

.game-stats span {
  background: rgba(102, 126, 234, 0.1);
  padding: 0.5rem 1rem;
  border-radius: 10px;
}

/* ===== 题目卡片 ===== */
.question-card {
  background: white;
  border-radius: 25px;
  padding: 2.5rem;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.15);
  margin-bottom: 2rem;
  animation: slideInUp 0.5s ease;
  border: 3px solid transparent;
  background-image: linear-gradient(white, white), 
                    linear-gradient(135deg, #667eea, #764ba2, #f093fb);
  background-origin: border-box;
  background-clip: padding-box, border-box;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(30px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.question-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
  padding-bottom: 1rem;
  border-bottom: 2px solid #f0f0f0;
}

.question-type {
  display: inline-block;
  padding: 0.5rem 1.2rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border-radius: 20px;
  font-weight: 600;
  font-size: 0.9rem;
  letter-spacing: 0.5px;
}

.question-points {
  font-size: 1.2rem;
  font-weight: 700;
  color: #f5af19;
  display: flex;
  align-items: center;
  gap: 0.3rem;
}

.question-points::before {
  content: '⭐';
  font-size: 1.4rem;
}

.question-content {
  margin-top: 1.5rem;
}

.question-text {
  font-size: 1.3rem;
  font-weight: 600;
  color: #333;
  margin-bottom: 2rem;
  line-height: 1.8;
  letter-spacing: 0.3px;
}

/* ===== 选项列表 ===== */
.options-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.option-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1.2rem 1.5rem;
  background: linear-gradient(135deg, #f8f9fa, #ffffff);
  border: 3px solid #e9ecef;
  border-radius: 15px;
  cursor: pointer;
  transition: all 0.3s ease;
  position: relative;
  overflow: hidden;
}

.option-item::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  width: 5px;
  height: 100%;
  background: linear-gradient(135deg, #667eea, #764ba2);
  transform: scaleY(0);
  transition: transform 0.3s ease;
}

.option-item:hover {
  transform: translateX(10px);
  border-color: #667eea;
  box-shadow: 0 8px 25px rgba(102, 126, 234, 0.2);
}

.option-item:hover::before {
  transform: scaleY(1);
}

.option-item.selected {
  background: linear-gradient(135deg, rgba(102, 126, 234, 0.15), rgba(240, 147, 251, 0.15));
  border-color: #667eea;
  border-width: 3px;
  transform: translateX(10px);
}

.option-item.selected::before {
  transform: scaleY(1);
}

.option-item.correct {
  background: linear-gradient(135deg, rgba(52, 211, 153, 0.2), rgba(16, 185, 129, 0.15));
  border-color: #10b981;
  border-width: 3px;
  animation: correctAnswer 0.5s ease;
}

.option-item.correct::before {
  background: linear-gradient(135deg, #10b981, #059669);
  transform: scaleY(1);
}

.option-item.correct::after {
  content: '✓';
  position: absolute;
  right: 1.5rem;
  font-size: 2rem;
  color: #10b981;
  font-weight: 700;
  animation: checkMark 0.5s ease;
}

@keyframes correctAnswer {
  0% { transform: scale(1); }
  50% { transform: scale(1.05); }
  100% { transform: scale(1); }
}

@keyframes checkMark {
  0% { 
    opacity: 0;
    transform: scale(0) rotate(-180deg);
  }
  100% { 
    opacity: 1;
    transform: scale(1) rotate(0deg);
  }
}

.option-item.wrong {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.2), rgba(220, 38, 38, 0.15));
  border-color: #ef4444;
  border-width: 3px;
  animation: wrongAnswer 0.5s ease;
}

.option-item.wrong::before {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  transform: scaleY(1);
}

.option-item.wrong::after {
  content: '✗';
  position: absolute;
  right: 1.5rem;
  font-size: 2rem;
  color: #ef4444;
  font-weight: 700;
  animation: crossMark 0.5s ease;
}

@keyframes wrongAnswer {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-10px); }
  75% { transform: translateX(10px); }
}

@keyframes crossMark {
  0% { 
    opacity: 0;
    transform: scale(0) rotate(180deg);
  }
  100% { 
    opacity: 1;
    transform: scale(1) rotate(0deg);
  }
}

.option-label {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border-radius: 50%;
  font-weight: 700;
  font-size: 1.1rem;
  flex-shrink: 0;
  transition: all 0.3s ease;
}

.option-item:hover .option-label {
  transform: scale(1.1);
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);
}

.option-item.selected .option-label,
.option-item.correct .option-label {
  background: linear-gradient(135deg, #10b981, #059669);
}

.option-item.wrong .option-label {
  background: linear-gradient(135deg, #ef4444, #dc2626);
}

.option-text {
  flex: 1;
  font-size: 1.1rem;
  font-weight: 500;
  color: #333;
  line-height: 1.6;
}

/* ===== 判断题样式 ===== */
.true-false-area {
  display: flex;
  justify-content: center;
  gap: 2rem;
  margin: 2rem 0;
}

.true-false-buttons {
  display: flex;
  gap: 2rem;
}

.tf-button {
  flex: 1;
  padding: 1.5rem 2rem;
  font-size: 1.2rem;
  font-weight: 700;
  border: 3px solid #ddd;
  border-radius: 15px;
  background: white;
  color: #333;
  cursor: pointer;
  transition: all 0.3s ease;
  min-width: 150px;
}

.tf-button:hover:not(:disabled) {
  transform: translateY(-3px);
  box-shadow: 0 10px 25px rgba(0, 0, 0, 0.1);
  border-color: #667eea;
}

.tf-button.true-btn.selected {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
  border-color: #059669;
}

.tf-button.false-btn.selected {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: white;
  border-color: #dc2626;
}

.tf-button.correct {
  background: linear-gradient(135deg, #10b981, #059669);
  color: white;
  border-color: #059669;
  box-shadow: 0 0 20px rgba(16, 185, 129, 0.4);
}

.tf-button.wrong {
  background: linear-gradient(135deg, #ef4444, #dc2626);
  color: white;
  border-color: #dc2626;
  box-shadow: 0 0 20px rgba(239, 68, 68, 0.4);
}

/* ===== 填空题样式 ===== */
.fill-blank-area {
  margin: 2rem 0;
}

.blank-question {
  font-size: 1.1rem;
  margin-bottom: 1.5rem;
  color: #333;
  font-weight: 500;
}

.blank-input-wrapper {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.blank-input {
  padding: 1rem 1.5rem;
  font-size: 1.1rem;
  border: 2px solid #ddd;
  border-radius: 12px;
  transition: all 0.3s ease;
  font-family: inherit;
}

.blank-input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 15px rgba(102, 126, 234, 0.2);
}

.blank-input:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
}

.blank-hint {
  font-size: 0.95rem;
  color: #999;
  font-style: italic;
}

/* ===== 多选题样式 ===== */
.multiple-choice-area {
  margin: 2rem 0;
}

.mc-hint {
  font-size: 1rem;
  color: #667eea;
  margin-bottom: 1.5rem;
  font-weight: 600;
}

.mc-options {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.mc-option {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.5rem;
  border: 2px solid #ddd;
  border-radius: 12px;
  background: white;
  cursor: pointer;
  transition: all 0.3s ease;
}

.mc-option:hover {
  border-color: #667eea;
  background: #f8f9ff;
  transform: translateX(5px);
}

.mc-option.selected {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea15, #764ba215);
}

.mc-option input[type="checkbox"] {
  width: 20px;
  height: 20px;
  cursor: pointer;
}

.mc-option.correct {
  border-color: #10b981;
  background: linear-gradient(135deg, #10b98115, #05966915);
}

.mc-option.wrong {
  border-color: #ef4444;
  background: linear-gradient(135deg, #ef444415, #dc262615);
}

/* ===== 配对题样式 ===== */
.matching-area {
  margin: 2rem 0;
}

.matching-hint {
  font-size: 1rem;
  color: #667eea;
  margin-bottom: 1.5rem;
  font-weight: 600;
}

.matching-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 3rem;
  margin: 2rem 0;
}

.matching-left,
.matching-right {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.matching-item {
  padding: 1rem 1.5rem;
  border: 2px solid #ddd;
  border-radius: 12px;
  background: white;
  cursor: pointer;
  transition: all 0.3s ease;
  user-select: none;
}

.matching-item:hover {
  border-color: #667eea;
  background: #f8f9ff;
  transform: translateX(5px);
}

.matching-item.selected {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
}

.matching-pairs {
  margin-top: 2rem;
  padding: 1.5rem;
  background: #f8f9ff;
  border-radius: 12px;
  border-left: 4px solid #667eea;
}

.pair-line {
  padding: 0.5rem 0;
  font-size: 1rem;
  color: #333;
}

/* ===== 排序题样式 ===== */
.ordering-area {
  margin: 2rem 0;
}

.ordering-hint {
  font-size: 1rem;
  color: #667eea;
  margin-bottom: 1.5rem;
  font-weight: 600;
}

.ordering-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin: 1.5rem 0;
}

.ordering-item {
  display: flex;
  align-items: center;
  gap: 1rem;
  padding: 1rem 1.5rem;
  border: 2px solid #ddd;
  border-radius: 12px;
  background: white;
  cursor: grab;
  transition: all 0.3s ease;
}

.ordering-item:active {
  cursor: grabbing;
}

.order-number {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 35px;
  height: 35px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border-radius: 50%;
  font-weight: 700;
  flex-shrink: 0;
}

.order-text {
  flex: 1;
  font-size: 1.1rem;
  font-weight: 500;
  color: #333;
}

.ordering-hint-bottom {
  font-size: 0.95rem;
  color: #999;
  margin-top: 1rem;
  text-align: center;
}

/* ===== 答案反馈 ===== */
.answer-feedback {
  background: white;
  border-radius: 20px;
  padding: 2rem;
  box-shadow: 0 15px 40px rgba(0, 0, 0, 0.1);
  margin-bottom: 2rem;
  animation: slideInUp 0.5s ease;
}

.answer-feedback.correct {
  border: 3px solid #10b981;
  background: linear-gradient(135deg, rgba(52, 211, 153, 0.1), rgba(16, 185, 129, 0.05));
}

.answer-feedback.wrong {
  border: 3px solid #ef4444;
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.05));
}

.feedback-icon {
  font-size: 4rem;
  text-align: center;
  margin-bottom: 1rem;
  animation: bounceIn 0.5s ease;
}

@keyframes bounceIn {
  0% { transform: scale(0); }
  50% { transform: scale(1.2); }
  100% { transform: scale(1); }
}

.feedback-title {
  font-size: 1.5rem;
  font-weight: 700;
  text-align: center;
  margin-bottom: 1rem;
}

.answer-feedback.correct .feedback-title {
  color: #10b981;
}

.answer-feedback.wrong .feedback-title {
  color: #ef4444;
}

.explanation {
  background: rgba(102, 126, 234, 0.05);
  padding: 1.5rem;
  border-radius: 15px;
  margin: 1rem 0;
  border-left: 4px solid #667eea;
}

.explanation-title {
  font-weight: 700;
  color: #667eea;
  margin-bottom: 0.8rem;
  font-size: 1.1rem;
}

.explanation-content {
  color: #555;
  line-height: 1.8;
  font-size: 1rem;
}

.btn-next {
  width: 100%;
  padding: 1rem;
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: white;
  border: none;
  border-radius: 15px;
  cursor: pointer;
  font-weight: 700;
  font-size: 1.1rem;
  margin-top: 1rem;
  transition: all 0.3s ease;
}

.btn-next:hover {
  transform: translateY(-2px);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
}

/* ===== Toast 通知 ===== */
.toast {
  position: fixed;
  top: 20px;
  right: 20px;
  z-index: 300;
  padding: 1rem 1.5rem;
  border-radius: 10px;
  color: white;
  font-weight: 600;
  animation: slideInRight 0.3s ease;
}

@keyframes slideInRight {
  from {
    transform: translateX(400px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 1;
  }
}

.toast-success {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
  box-shadow: 0 10px 30px rgba(79, 172, 254, 0.3);
}

.toast-error {
  background: linear-gradient(135deg, #f5576c, #f093fb);
  box-shadow: 0 10px 30px rgba(245, 87, 108, 0.3);
}

.toast-info {
  background: linear-gradient(135deg, #667eea, #764ba2);
  box-shadow: 0 10px 30px rgba(102, 126, 234, 0.3);
}

/* ===== 响应式 ===== */
@media (max-width: 768px) {
  .navbar {
    flex-direction: column;
    gap: 1rem;
    padding: 1rem;
  }

  .navbar-menu {
    flex-direction: column;
    width: 100%;
  }

  .nav-btn {
    width: 100%;
  }

  .navbar-brand h1 {
    font-size: 1.5rem;
  }

  .welcome-title {
    font-size: 2rem;
  }

  .levels-container {
    grid-template-columns: 1fr;
  }

  .welcome-actions {
    flex-direction: column;
  }

  .btn-primary,
  .btn-secondary {
    width: 100%;
  }

  .modal-content {
    padding: 1.5rem;
  }
}
</style>

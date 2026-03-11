<template>
  <div class="app">
    <!-- 全局消息通知 -->
    <transition name="toast">
      <div v-if="successMessage" class="toast toast-success">
        ✓ {{ successMessage }}
      </div>
    </transition>
    <transition name="toast">
      <div v-if="errorMessage && !showLogin && !showRegister" class="toast toast-error">
        ✗ {{ errorMessage }}
      </div>
    </transition>

    <!-- 导航栏 -->
    <nav class="navbar">
      <div class="nav-content">
        <div class="nav-left">
          <span class="logo">🍌</span>
          <h1 class="title">香蕉大冒险</h1>
        </div>
        <div class="nav-right">
          <template v-if="isAuthenticated">
            <span class="user-info">
              <img :src="userAvatar" class="avatar" alt="avatar">
              <span class="username">{{ userName }}</span>
              <span class="coins">🍌 {{ bananaCoins }}</span>
            </span>
            <button @click="onLogout" class="nav-btn">退出</button>
          </template>
          <template v-else>
            <button @click="showLogin = true" class="nav-btn">登录</button>
            <button @click="showRegister = true" class="nav-btn btn-primary">注册</button>
          </template>
        </div>
      </div>
    </nav>

    <!-- 健康检查条 -->
    <section class="health">
      <strong>后端状态：</strong>
      <span>{{ healthStatus }}</span>
      <button class="nav-btn" style="margin-left:10px" @click="checkHealth" :disabled="healthLoading">
        {{ healthLoading ? '检测中...' : '重新检测' }}
      </button>
    </section>

    <!-- 登录模态框 -->
    <div v-if="showLogin" class="modal" @click.self="showLogin = false">
      <div class="modal-content">
        <div class="modal-header">
          <h2>🍌 用户登录</h2>
          <button class="close-btn" @click="showLogin = false">✕</button>
        </div>
        <div v-if="errorMessage" class="error-msg">{{ errorMessage }}</div>
        <form @submit.prevent="handleLogin">
          <div class="form-group">
            <label>用户名</label>
            <input v-model="loginForm.username" type="text" placeholder="请输入用户名" required :disabled="loading">
          </div>
          <div class="form-group">
            <label>密码</label>
            <input v-model="loginForm.password" type="password" placeholder="请输入密码" required :disabled="loading">
          </div>
          <div class="tips">
            💡 测试账号：admin / admin123 或 demo / demo123
          </div>
          <div class="modal-actions">
            <button type="button" @click="showLogin = false" :disabled="loading">取消</button>
            <button type="submit" class="btn-primary" :disabled="loading">
              {{ loading ? '登录中...' : '登录' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 注册模态框 -->
    <div v-if="showRegister" class="modal" @click.self="showRegister = false">
      <div class="modal-content">
        <div class="modal-header">
          <h2>🎮 用户注册</h2>
          <button class="close-btn" @click="showRegister = false">✕</button>
        </div>
        <div v-if="errorMessage" class="error-msg">{{ errorMessage }}</div>
        <div v-if="successMessage" class="success-msg">{{ successMessage }}</div>
        <form @submit.prevent="handleRegister">
          <div class="form-group">
            <label>用户名 *</label>
            <input v-model="registerForm.username" type="text" placeholder="请输入用户名" required :disabled="loading" minlength="3">
          </div>
          <div class="form-group">
            <label>邮箱 *</label>
            <input v-model="registerForm.email" type="email" placeholder="请输入邮箱" required :disabled="loading">
          </div>
          <div class="form-group">
            <label>密码 *</label>
            <input v-model="registerForm.password" type="password" placeholder="至少6位" required :disabled="loading" minlength="6">
          </div>
          <div class="form-group">
            <label>昵称（可选）</label>
            <input v-model="registerForm.nickname" type="text" placeholder="显示名称" :disabled="loading">
          </div>
          <div class="modal-actions">
            <button type="button" @click="showRegister = false" :disabled="loading">取消</button>
            <button type="submit" class="btn-primary" :disabled="loading">
              {{ loading ? '注册中...' : '注册' }}
            </button>
          </div>
        </form>
      </div>
    </div>

    <!-- 主内容 -->
    <main class="main-content">
      <div v-if="isAuthenticated" class="dashboard">
        <div class="welcome">
          <h2>欢迎回来，{{ userName }}！</h2>
          <p>继续你的灵长类动物探索之旅吧！</p>
        </div>
        
        <div class="user-stats">
          <div class="stat-card">
            <div class="stat-icon">🍌</div>
            <div class="stat-info">
              <h3>香蕉币</h3>
              <p class="stat-value">{{ bananaCoins }}</p>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">🎮</div>
            <div class="stat-info">
              <h3>已解锁关卡</h3>
              <p class="stat-value">{{ unlockedLevels.length }}</p>
            </div>
          </div>
          <div class="stat-card">
            <div class="stat-icon">🏆</div>
            <div class="stat-info">
              <h3>成就</h3>
              <p class="stat-value">{{ achievementsCount }}</p>
            </div>
          </div>
        </div>
      </div>
      <div v-else class="welcome-guest">
        <h2>欢迎来到香蕉大冒险！</h2>
        <p>探索灵长类动物的奇妙世界</p>
        <button @click="showLogin = true" class="start-btn">开始冒险</button>
      </div>
    </main>
  </div>
</template>

<script>
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import { useUserStore } from './store/index'
import api, { apiClient } from './services/api'

export default {
  name: 'App',
  setup() {
    const store = useUserStore()
    const showLogin = ref(false)
    const showRegister = ref(false)
    const loading = ref(false)
    const healthStatus = ref('')
    const healthLoading = ref(false)
    const errorMessage = ref('')
    const successMessage = ref('')

    const loginForm = reactive({ username: '', password: '' })
    const registerForm = reactive({ username: '', email: '', password: '', nickname: '' })

    const isAuthenticated = computed(() => store.isAuthenticated)
    const userName = computed(() => store.userName)
    const userAvatar = computed(() => store.userAvatar)
    const bananaCoins = computed(() => store.bananaCoins)
    const unlockedLevels = computed(() => store.unlockedLevels)
    const achievementsCount = computed(() => (store.user?.achievements?.length || 0))

    const handleLogin = async () => {
      errorMessage.value = ''
      loading.value = true
      try {
        const res = await store.login({ ...loginForm })
        if (res.success) {
          showLogin.value = false
          loginForm.username = ''
          loginForm.password = ''
          successMessage.value = `欢迎回来，${store.userName}！`
          setTimeout(() => { successMessage.value = '' }, 3000)
        } else {
          errorMessage.value = res.error || '登录失败，请检查用户名和密码'
        }
      } catch (e) {
        errorMessage.value = '网络错误，请稍后重试'
      } finally {
        loading.value = false
      }
    }

    const handleRegister = async () => {
      errorMessage.value = ''
      successMessage.value = ''
      loading.value = true
      try {
        const res = await store.register({ ...registerForm })
        if (res.success) {
          successMessage.value = '注册成功！正在登录...'
          setTimeout(() => {
            showRegister.value = false
            registerForm.username = ''
            registerForm.email = ''
            registerForm.password = ''
            registerForm.nickname = ''
            successMessage.value = ''
          }, 1500)
        } else {
          errorMessage.value = res.error || '注册失败，请检查输入信息'
        }
      } catch (e) {
        errorMessage.value = '网络错误，请稍后重试'
      } finally {
        loading.value = false
      }
    }

    const onLogout = () => {
      if (confirm('确定要退出登录吗？')) {
        store.logout()
        successMessage.value = '已退出登录'
        setTimeout(() => { successMessage.value = '' }, 2000)
      }
    }

    const checkHealth = async () => {
      healthLoading.value = true
      healthStatus.value = '检测中...'
      try {
        const { data } = await apiClient.get('/health')
        healthStatus.value = `后端可用：${data.status} @ ${data.timestamp}`
      } catch (e) {
        healthStatus.value = '后端不可用，请检查 5000 端口服务'
      } finally {
        healthLoading.value = false
      }
    }

    onMounted(async () => {
      // 尝试恢复登录
      const saved = localStorage.getItem('user_info')
      const token = localStorage.getItem('access_token')
      if (saved && token && !store.isAuthenticated) {
        // 若后端提供 profile，可进一步校验
        try { await store.fetchProfile() } catch {}
      }
      checkHealth()
      // 监听未认证事件，显示登录模态，并在卸载时移除监听
      const _unauthHandler = () => { showLogin.value = true }
      window.addEventListener('unauthorized', _unauthHandler)
      onUnmounted(() => {
        try { window.removeEventListener('unauthorized', _unauthHandler) } catch (e) {}
      })
    })

    return {
      // 状态
      isAuthenticated,
      userName,
      userAvatar,
      bananaCoins,
      unlockedLevels,
      achievementsCount,
      // 窗口/表单
      showLogin,
      showRegister,
      loading,
      loginForm,
      registerForm,
      // 事件
      handleLogin,
      handleRegister,
      onLogout,
      // 健康检查
      healthStatus,
      healthLoading,
      checkHealth,
      // 消息
      errorMessage,
      successMessage
    }
  }
}
</script>

<style scoped>
/* 页面美化样式 */
.app {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.navbar {
  position: sticky;
  top: 0;
  backdrop-filter: blur(8px);
  background: rgba(0,0,0,0.25);
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.nav-content {
  max-width: 1100px;
  margin: 0 auto;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 16px;
}

.nav-left { display: flex; align-items: center; gap: 10px; }
.logo { font-size: 1.6rem; }
.title { font-size: 1.2rem; margin: 0; }

.nav-right .nav-btn {
  margin-left: 10px;
  padding: 8px 14px;
  border-radius: 8px;
  border: 1px solid rgba(255,255,255,0.25);
  background: rgba(255,255,255,0.1);
  color: #fff;
  cursor: pointer;
}
.nav-right .btn-primary { background: #22c55e; border-color: #22c55e; }

.user-info {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-right: 15px;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #f0f0f0;
}

.coins {
  color: #e67e22;
  font-weight: bold;
}

.modal {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.modal-content {
  background: white;
  padding: 0;
  border-radius: 15px;
  min-width: 420px;
  max-width: 500px;
  box-shadow: 0 10px 40px rgba(0,0,0,0.3);
  animation: slideUp 0.3s ease;
  color: #333;
}

@keyframes slideUp {
  from { transform: translateY(30px); opacity: 0; }
  to { transform: translateY(0); opacity: 1; }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 20px 25px;
  border-bottom: 1px solid #eee;
}

.modal-header h2 {
  margin: 0;
  font-size: 1.4rem;
  color: #667eea;
}

.close-btn {
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  color: #999;
  padding: 0;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  transition: all 0.2s;
}

.close-btn:hover {
  background: #f0f0f0;
  color: #333;
}

.modal-content form {
  padding: 25px;
}

.form-group {
  margin-bottom: 18px;
}

.form-group label {
  display: block;
  margin-bottom: 6px;
  font-weight: 600;
  font-size: 0.9rem;
  color: #555;
}

.form-group input {
  width: 100%;
  padding: 12px 14px;
  border: 2px solid #e0e0e0;
  border-radius: 8px;
  font-size: 0.95rem;
  transition: all 0.2s;
  box-sizing: border-box;
}

.form-group input:focus {
  outline: none;
  border-color: #667eea;
  box-shadow: 0 0 0 3px rgba(102,126,234,0.1);
}

.form-group input:disabled {
  background: #f5f5f5;
  cursor: not-allowed;
  color: #999;
}

.tips {
  background: #fff9e6;
  border-left: 3px solid #ffc107;
  padding: 10px 12px;
  margin: 15px 0;
  font-size: 0.85rem;
  color: #856404;
  border-radius: 4px;
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 25px;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
}

.modal-actions button {
  padding: 10px 20px;
  border-radius: 8px;
  border: none;
  font-size: 0.95rem;
  cursor: pointer;
  transition: all 0.2s;
  font-weight: 500;
}

.modal-actions button[type="button"] {
  background: #f5f5f5;
  color: #666;
}

.modal-actions button[type="button"]:hover:not(:disabled) {
  background: #e0e0e0;
}

.modal-actions button.btn-primary,
.modal-actions button[type="submit"] {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.modal-actions button.btn-primary:hover:not(:disabled),
.modal-actions button[type="submit"]:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(102,126,234,0.4);
}

.modal-actions button:disabled {
  opacity: 0.6;
  cursor: not-allowed;
  transform: none !important;
}

.dashboard {
  padding: 30px 16px;
  max-width: 1100px;
  margin: 0 auto;
}

.user-stats {
  display: flex;
  gap: 20px;
  margin-top: 30px;
}

.stat-card {
  flex: 1;
  background: rgba(255,255,255,0.15);
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 5px 20px rgba(0,0,0,0.15);
  display: flex;
  align-items: center;
  gap: 15px;
}

.stat-icon {
  font-size: 2rem;
}

.stat-value {
  font-size: 1.5rem;
  font-weight: bold;
  color: #fff;
}

.welcome-guest { text-align: center; padding: 80px 16px; }
.start-btn { padding: 12px 18px; border-radius: 10px; background: #22c55e; border: none; color: #fff; cursor: pointer; }

.error-msg,
.success-msg {
  padding: 12px 25px;
  margin: 0;
  font-size: 0.9rem;
  border-bottom: 1px solid #eee;
  animation: slideDown 0.3s ease;
}

@keyframes slideDown {
  from { opacity: 0; transform: translateY(-10px); }
  to { opacity: 1; transform: translateY(0); }
}

.error-msg {
  background: #fee;
  color: #c33;
  border-left: 4px solid #c33;
}

.success-msg {
  background: #efe;
  color: #2a7;
  border-left: 4px solid #2a7;
}

.health {
  margin: 20px auto 0;
  max-width: 1100px;
  background: rgba(255,255,255,0.1);
  border-radius: 10px;
  padding: 12px 16px;
}

/* 全局通知Toast */
.toast {
  position: fixed;
  top: 80px;
  right: 20px;
  padding: 14px 20px;
  border-radius: 8px;
  font-size: 0.95rem;
  font-weight: 500;
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
  z-index: 2000;
  min-width: 250px;
  animation: slideInRight 0.3s ease;
}

@keyframes slideInRight {
  from { transform: translateX(400px); opacity: 0; }
  to { transform: translateX(0); opacity: 1; }
}

.toast-success {
  background: #22c55e;
  color: white;
}

.toast-error {
  background: #ef4444;
  color: white;
}

.toast-enter-active,
.toast-leave-active {
  transition: all 0.3s ease;
}

.toast-enter-from,
.toast-leave-to {
  transform: translateX(400px);
  opacity: 0;
}
</style>
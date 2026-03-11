import axios from 'axios'

// 优先使用 Vite 环境变量，其次使用运行时环境变量，再退回到开发代理 '/api'，最后默认本地后端
let API_URL = '/api'
try {
  // 使用 Function 包裹 import.meta 的访问，避免某些解析器在静态分析时报错
  const meta = typeof Function !== 'undefined' ? Function('return (typeof import.meta !== "undefined" ? import.meta : undefined)')() : undefined
  if (meta && meta.env && meta.env.VITE_API_URL) {
    API_URL = meta.env.VITE_API_URL
  } else if (typeof process !== 'undefined' && process.env && process.env.VITE_API_URL) {
    API_URL = process.env.VITE_API_URL
  }
} catch (e) {
  // 保持默认 '/api'
}

// 如果开发时想直连本地后端，可在 frontend/.env 中设置 VITE_API_URL=http://localhost:5000/api

const api = axios.create({
  baseURL: API_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

api.interceptors.request.use(
  config => {
    try {
      const token = typeof window !== 'undefined' ? localStorage.getItem('access_token') : null
      config.headers = config.headers || {}
      if (token) {
        config.headers.Authorization = `Bearer ${token}`
      }
    } catch (e) {}
    return config
  },
  error => Promise.reject(error)
)

api.interceptors.response.use(
  response => response.data,
  error => {
    const status = error.response?.status
    const data = error.response?.data
    if (status === 401) {
      try {
        if (typeof window !== 'undefined') {
          localStorage.removeItem('access_token')
          localStorage.removeItem('user_info')
          // 不在拦截器中直接重定向到 /login，避免导航到不存在路由导致页面无响应。
          // 由组件根据需要显示登录模态或刷新页面。
          window.dispatchEvent(new CustomEvent('unauthorized'))
        }
      } catch (e) {}
    }

    const err = new Error(data?.message || error.message || '请求失败')
    err.status = status
    err.data = data
    err.response = error.response
    return Promise.reject(err)
  }
)

export const apiClient = api

export default {
  http: api,
  auth: {
    login: credentials => api.post('/auth/login', credentials),
    register: userData => api.post('/auth/register', userData),
    getProfile: () => api.get('/users/profile')
  },
  knowledgeGraph: {
    getGraph: () => api.get('/knowledge/graph'),
    searchNode: keyword => api.get(`/knowledge/graph/search?q=${encodeURIComponent(keyword)}`),
    getNodeDetail: id => api.get(`/knowledge/graph/nodes/${id}`),
    getNodeQuestions: id => api.get(`/knowledge/graph/nodes/${id}/questions`),
    getPath: (source, target) => api.get(`/knowledge/graph/path?source=${encodeURIComponent(source)}&target=${encodeURIComponent(target)}`)
  },
  game: {
    getLevels: () => api.get('/game/levels'),
    getLevel: levelId => api.get(`/game/levels/${levelId}`),
    startLevel: levelId => api.post(`/game/levels/${levelId}/start`),
    completeLevel: levelId => api.post(`/game/levels/${levelId}/complete`)
  },
  user: {
    updateProfile: data => api.put('/users/profile', data),
    getAchievements: () => api.get('/users/achievements'),
    getPurchasedAvatars: () => api.get('/users/purchased-avatars'),
    // legacy helpers
    getShopItems: () => api.get('/game/shop/avatars'),
    purchaseAvatar: avatarId => api.post(`/game/shop/avatars/${avatarId}/purchase`)
  }
}
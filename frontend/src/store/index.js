import { defineStore } from 'pinia'
import api from '../services/api'

export const useUserStore = defineStore('user', {
  state: () => ({
    user: null,
    isAuthenticated: false,
    loading: false
  }),
  
  actions: {
    async login(credentials) {
      this.loading = true
      try {
        const response = await api.auth.login(credentials)
        this.user = response.user
        this.isAuthenticated = true
        localStorage.setItem('access_token', response.token)
        localStorage.setItem('user_info', JSON.stringify(response.user))
        return { success: true, data: response }
      } catch (error) {
        return { success: false, error: error.response?.data?.message || '登录失败' }
      } finally {
        this.loading = false
      }
    },
    
    async register(userData) {
      this.loading = true
      try {
        const response = await api.auth.register(userData)
        this.user = response.user
        this.isAuthenticated = true
        localStorage.setItem('access_token', response.token)
        localStorage.setItem('user_info', JSON.stringify(response.user))
        return { success: true, data: response }
      } catch (error) {
        return { success: false, error: error.response?.data?.message || '注册失败' }
      } finally {
        this.loading = false
      }
    },
    
    async fetchProfile() {
      try {
        const response = await api.auth.getProfile()
        this.user = response.user
        this.isAuthenticated = true
        return { success: true, data: response }
      } catch (error) {
        this.logout()
        return { success: false, error: error.response?.data?.message || '获取用户信息失败' }
      }
    },
    
    logout() {
      this.user = null
      this.isAuthenticated = false
      localStorage.removeItem('access_token')
      localStorage.removeItem('user_info')
    },
    
    updateUser(data) {
      if (this.user) {
        this.user = { ...this.user, ...data }
        localStorage.setItem('user_info', JSON.stringify(this.user))
      }
    }
  },
  
  getters: {
    userName: (state) => state.user?.nickname || state.user?.username || '用户',
    userAvatar: (state) => state.user?.avatar || 'default.png',
    bananaCoins: (state) => state.user?.banana_coins || 0,
    unlockedLevels: (state) => state.user?.unlocked_levels || [1]
  }
})
import { defineStore } from 'pinia'
import { api } from '@/api'

function readUser() {
  try {
    return JSON.parse(localStorage.getItem('pt_user') || 'null')
  } catch (e) {
    return null
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem('pt_token') || '',
    user: readUser()
  }),
  getters: {
    isLogin: (state) => !!state.user,
    isAdmin: (state) => !!(state.user && state.user.role === 'ADMIN')
  },
  actions: {
    setAuth(token, user) {
      this.token = token || ''
      this.user = user || null
      localStorage.setItem('pt_token', this.token)
      localStorage.setItem('pt_user', JSON.stringify(this.user))
    },
    clearAuth() {
      this.token = ''
      this.user = null
      localStorage.removeItem('pt_token')
      localStorage.removeItem('pt_user')
    },
    async login(payload) {
      const res = await api.login(payload)
      this.setAuth(res.token, res.user)
      return res
    },
    async register(payload) {
      const res = await api.register(payload)
      this.setAuth(res.token, res.user)
      return res
    },
    async logout() {
      try {
        if (this.token) await api.logout()
      } catch (e) {
        /* 后端不可用时也清掉本地登录态 */
      }
      this.clearAuth()
    }
  }
})
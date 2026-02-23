import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { User, TokenResponse } from '@/api/types/user'
import { userApi } from '@/api/user'

export const useAuthStore = defineStore('auth', () => {
  // JWT Token (优先级更高)
  const token = ref<string>('')
  // API Key (向后兼容)
  const apiKey = ref<string>('')
  // 当前用户
  const currentUser = ref<User | null>(null)

  const isAuthenticated = computed(() => !!token.value || !!apiKey.value)
  const isJwtAuthenticated = computed(() => !!token.value)

  // Token 操作
  function setToken(tokenValue: string, user: User) {
    token.value = tokenValue
    currentUser.value = user
    localStorage.setItem('sprite_jwt_token', tokenValue)
    localStorage.setItem('sprite_current_user', JSON.stringify(user))
  }

  function clearToken() {
    token.value = ''
    currentUser.value = null
    localStorage.removeItem('sprite_jwt_token')
    localStorage.removeItem('sprite_current_user')
  }

  // API Key 操作 (向后兼容)
  function setApiKey(key: string) {
    apiKey.value = key
    localStorage.setItem('sprite_api_key', key)
  }

  function clearApiKey() {
    apiKey.value = ''
    localStorage.removeItem('sprite_api_key')
  }

  function loadApiKey() {
    const stored = localStorage.getItem('sprite_api_key')
    if (stored) {
      apiKey.value = stored
    }
  }

  // 初始化加载
  function loadAuth() {
    // 优先加载 JWT Token
    const storedToken = localStorage.getItem('sprite_jwt_token')
    const storedUser = localStorage.getItem('sprite_current_user')
    if (storedToken && storedUser) {
      try {
        token.value = storedToken
        currentUser.value = JSON.parse(storedUser)
      } catch (e) {
        console.error('Failed to parse stored user data', e)
        clearToken()
      }
    }
    // 如果没有 JWT Token，加载 API Key
    if (!token.value) {
      loadApiKey()
    }
  }

  // 登录
  async function login(username: string, password: string): Promise<TokenResponse> {
    const response = await userApi.login({ username, password })
    setToken(response.access_token, response.user)
    return response
  }

  // 注册
  async function register(username: string, email: string, password: string, displayName?: string): Promise<TokenResponse> {
    const response = await userApi.register({
      username,
      email,
      password,
      display_name: displayName || null
    })
    setToken(response.access_token, response.user)
    return response
  }

  // 登出
  function logout() {
    clearToken()
    clearApiKey()
  }

  // 刷新当前用户信息
  async function refreshCurrentUser() {
    if (!token.value) return
    try {
      const user = await userApi.getMe()
      currentUser.value = user
      localStorage.setItem('sprite_current_user', JSON.stringify(user))
    } catch (error) {
      console.error('Failed to refresh current user', error)
      clearToken()
    }
  }

  // 更新用户信息
  async function updateProfile(data: { display_name?: string; bio?: string; avatar_url?: string }) {
    if (!token.value || !currentUser.value) return
    try {
      const updatedUser = await userApi.updateMe(data)
      currentUser.value = updatedUser
      localStorage.setItem('sprite_current_user', JSON.stringify(updatedUser))
      return updatedUser
    } catch (error) {
      console.error('Failed to update profile', error)
      throw error
    }
  }

  // 初始化时加载
  loadAuth()

  return {
    // State
    token,
    apiKey,
    currentUser,
    // Computed
    isAuthenticated,
    isJwtAuthenticated,
    // Actions
    setToken,
    clearToken,
    setApiKey,
    clearApiKey,
    loadAuth,
    login,
    register,
    logout,
    refreshCurrentUser,
    updateProfile
  }
})

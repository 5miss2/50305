import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { login, getUserInfo, refreshToken } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
  const token = ref(localStorage.getItem('token') || '')
  const refreshTokenValue = ref(localStorage.getItem('refreshToken') || '')
  const userInfo = ref(null)

  const isLoggedIn = computed(() => !!token.value)
  const role = computed(() => userInfo.value?.role || '')
  const username = computed(() => userInfo.value?.real_name || userInfo.value?.username || '')

  function setToken(newToken, newRefreshToken) {
    token.value = newToken
    refreshTokenValue.value = newRefreshToken
    localStorage.setItem('token', newToken)
    localStorage.setItem('refreshToken', newRefreshToken)
  }

  function clearToken() {
    token.value = ''
    refreshTokenValue.value = ''
    userInfo.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
  }

  async function loginAction(loginForm) {
    try {
      const res = await login(loginForm)
      setToken(res.access_token, res.refresh_token)
      userInfo.value = res.user
      return res
    } catch (error) {
      throw error
    }
  }

  async function fetchUserInfo() {
    try {
      const res = await getUserInfo()
      userInfo.value = res
      return res
    } catch (error) {
      clearToken()
      throw error
    }
  }

  async function refreshTokenAction() {
    try {
      const res = await refreshToken()
      setToken(res.access_token, refreshTokenValue.value)
      return res
    } catch (error) {
      clearToken()
      throw error
    }
  }

  function logout() {
    clearToken()
  }

  return {
    token,
    refreshTokenValue,
    userInfo,
    isLoggedIn,
    role,
    username,
    setToken,
    clearToken,
    loginAction,
    fetchUserInfo,
    refreshTokenAction,
    logout
  }
})


import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { userApi } from '@/api'
import { setStorage, getStorage, removeStorage } from '@/utils/storage'

export const useUserStore = defineStore('user', () => {
  const user = ref(getStorage('user') || null)
  const token = ref(getStorage('token') || null)

  const isAuthenticated = computed(() => !!token.value)

  async function login(loginData) {
    try {
      const res = await userApi.login(loginData)
      token.value = res.access_token
      setStorage('token', res.access_token)

      await fetchUserInfo()

      return { success: true }
    } catch (error) {
      return { success: false, error }
    }
  }

  async function register(registerData) {
    try {
      const res = await userApi.register(registerData)
      return { success: true, data: res }
    } catch (error) {
      return { success: false, error }
    }
  }

  async function fetchUserInfo() {
    try {
      const res = await userApi.getMe()
      user.value = res
      setStorage('user', res)
      return res
    } catch (error) {
      logout()
      throw error
    }
  }

  function logout() {
    user.value = null
    token.value = null
    removeStorage('user')
    removeStorage('token')
  }

  async function updateUserInfo(updateData) {
    try {
      const res = await userApi.updateMe(updateData)
      user.value = res
      setStorage('user', res)
      return { success: true }
    } catch (error) {
      return { success: false, error }
    }
  }

  return {
    user,
    token,
    isAuthenticated,
    login,
    register,
    logout,
    fetchUserInfo,
    updateUserInfo
  }
})

import { computed, ref } from 'vue'
import { defineStore } from 'pinia'

import { authService } from '@/services/authService'
import type { MockUser } from '@/types/app'

export const useAuthStore = defineStore('auth', () => {
  const currentUser = ref<MockUser | null>(null)
  const token = ref<string | null>(localStorage.getItem('token'))

  const isAuthenticated = computed(() => Boolean(token.value))

  async function hydrate() {
    if (!token.value) {
      currentUser.value = null
      return
    }

    try {
      currentUser.value = await authService.getCurrentUser()
    } catch {
      currentUser.value = null
      token.value = null
      localStorage.removeItem('token')
      localStorage.removeItem('mock-user-id')
    }
  }

  async function login(payload: { userId: string; account: string; password: string }) {
    const loginResult = await authService.login(payload)
    currentUser.value = loginResult.user
    token.value = loginResult.token
    localStorage.setItem('token', token.value)
    localStorage.setItem('mock-user-id', loginResult.user.id)
    return loginResult.user
  }

  function logout() {
    currentUser.value = null
    token.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('mock-user-id')
  }

  return {
    currentUser,
    token,
    isAuthenticated,
    hydrate,
    login,
    logout,
  }
})

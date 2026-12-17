import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { ApiError } from '@/api/client'
import * as api from '@/api/endpoints'
import type { LoginIn, RegisterFormData, User } from '@/types/api'

export const useAuthStore = defineStore('auth', () => {
  const user = ref<User | null>(null)
  const error = ref<string | null>(null)
  let loading: Promise<void> | null = null

  const isHomeowner = computed(() => user.value?.role === 'homeowner')
  const isInstaller = computed(() => user.value?.role === 'installer')

  function init(): Promise<void> {
    loading ??= (async () => {
      try {
        user.value = await api.me()
        error.value = null
      } catch (e) {
        user.value = null
        if (e instanceof ApiError && e.status === 401) {
          error.value = null
        } else {
          error.value = e instanceof Error ? e.message : String(e)
          loading = null
        }
      }
    })()
    return loading
  }

  async function login(data: LoginIn) {
    user.value = await api.login(data)
    error.value = null
    return user.value
  }

  async function register(data: RegisterFormData) {
    user.value = await api.register(data)
    error.value = null
    return user.value
  }

  async function logout() {
    try {
      await api.logout()
    } finally {
      user.value = null
    }
  }

  function clear() {
    user.value = null
  }

  return { user, error, isHomeowner, isInstaller, init, login, register, logout, clear }
})

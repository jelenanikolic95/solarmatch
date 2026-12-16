import { computed, ref } from 'vue'
import { defineStore } from 'pinia'
import { setCurrentUserId } from '@/api/client'
import { devUsers } from '@/api/endpoints'
import type { User } from '@/types/api'

const STORAGE_KEY = 'solarmatch.devUserId'

export const useSessionStore = defineStore('session', () => {
  const users = ref<User[]>([])
  const userId = ref<number | null>(null)
  const error = ref<string | null>(null)
  let loading: Promise<void> | null = null

  const user = computed(() => users.value.find((u) => u.id === userId.value) ?? null)
  const isHomeowner = computed(() => user.value?.role === 'homeowner')
  const isInstaller = computed(() => user.value?.role === 'installer')

  function select(id: number | null) {
    userId.value = id
    setCurrentUserId(id)
    if (id === null) localStorage.removeItem(STORAGE_KEY)
    else localStorage.setItem(STORAGE_KEY, String(id))
  }

  function init(): Promise<void> {
    loading ??= (async () => {
      try {
        users.value = await devUsers()
        error.value = null
        const saved = Number(localStorage.getItem(STORAGE_KEY))
        select(users.value.some((u) => u.id === saved) ? saved : null)
      } catch (e) {
        error.value = e instanceof Error ? e.message : String(e)
        loading = null
      }
    })()
    return loading
  }

  return { users, user, userId, error, isHomeowner, isInstaller, select, init }
})

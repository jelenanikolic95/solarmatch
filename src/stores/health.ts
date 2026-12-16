import { ref } from 'vue'
import { defineStore } from 'pinia'
import { apiGet } from '@/api/client'

export const useHealthStore = defineStore('health', () => {
  const status = ref<Record<string, unknown> | null>(null)
  const error = ref<string | null>(null)
  const loading = ref(false)

  async function check() {
    loading.value = true
    error.value = null
    try {
      status.value = await apiGet<Record<string, unknown>>('/health')
    } catch (e) {
      status.value = null
      error.value = e instanceof Error ? e.message : String(e)
    } finally {
      loading.value = false
    }
  }

  return { status, error, loading, check }
})

<script setup lang="ts">
import { ref, useTemplateRef } from 'vue'
import { ApiError } from '@/api/client'
import { withdrawQuote } from '@/api/endpoints'
import BaseDialog from '@/components/BaseDialog.vue'
import { kw, money } from '@/lib/format'
import type { InstallerQuote, Quote } from '@/types/api'

const emit = defineEmits<{
  withdrawn: [quote: InstallerQuote]
  stale: []
}>()

const dialog = useTemplateRef('dialog')
const quote = ref<Quote | null>(null)
const busy = ref(false)
const error = ref<string | null>(null)

function open(q: Quote) {
  quote.value = q
  error.value = null
  dialog.value?.open()
}

async function confirm() {
  if (!quote.value) return
  busy.value = true
  error.value = null
  try {
    const updated = await withdrawQuote(quote.value.id)
    dialog.value?.close()
    emit('withdrawn', updated)
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
    if (e instanceof ApiError && e.status === 409) emit('stale')
  } finally {
    busy.value = false
  }
}

defineExpose({ open })
</script>

<template>
  <BaseDialog ref="dialog" title="Withdraw this quote?" @submit="confirm" @close="quote = null">
    <template v-if="quote">
      <p class="summary">
        {{ money(quote.total_price) }} · {{ kw(quote.system_size_kw) }} · ${{
          quote.price_per_watt
        }}/W · {{ quote.warranty_years }}-year warranty
      </p>
      <p class="muted">
        The homeowner will no longer see it. You can still send a new quote while the project is
        open.
      </p>
      <p class="muted small">This can't be undone.</p>
      <p v-if="error" class="alert alert-error" role="alert">{{ error }}</p>
    </template>

    <template #actions>
      <button type="button" class="btn btn-ghost" @click="dialog?.close()">Keep quote</button>
      <button type="submit" class="btn btn-danger" :disabled="busy">
        {{ busy ? 'Withdrawing…' : 'Yes, withdraw' }}
      </button>
    </template>
  </BaseDialog>
</template>

<style scoped>
p.muted {
  margin: 0;
}

p.small {
  margin-top: 0.6rem;
}
</style>

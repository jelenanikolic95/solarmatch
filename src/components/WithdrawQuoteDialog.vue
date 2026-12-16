<script setup lang="ts">
import { ref, useTemplateRef } from 'vue'
import { ApiError } from '@/api/client'
import { withdrawQuote } from '@/api/endpoints'
import { kw, money } from '@/lib/format'
import type { InstallerQuote, Quote } from '@/types/api'

const emit = defineEmits<{
  withdrawn: [quote: InstallerQuote]
  stale: []
}>()

const dialog = useTemplateRef<HTMLDialogElement>('dialog')
const quote = ref<Quote | null>(null)
const busy = ref(false)
const error = ref<string | null>(null)

function open(q: Quote) {
  quote.value = q
  error.value = null
  dialog.value?.showModal()
}

function close() {
  dialog.value?.close()
}

async function confirm() {
  if (!quote.value) return
  busy.value = true
  error.value = null
  try {
    const updated = await withdrawQuote(quote.value.id)
    close()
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
  <dialog ref="dialog" class="confirm" aria-labelledby="withdraw-title" @close="quote = null">
    <form v-if="quote" method="dialog" @submit.prevent="confirm">
      <h2 id="withdraw-title">Withdraw this quote?</h2>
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
      <div class="dialog-actions">
        <button type="button" class="btn btn-ghost" @click="close">Keep quote</button>
        <button type="submit" class="btn btn-danger" :disabled="busy">
          {{ busy ? 'Withdrawing…' : 'Yes, withdraw' }}
        </button>
      </div>
    </form>
  </dialog>
</template>

<style scoped>
.confirm {
  width: min(460px, 100% - 2rem);
  border: 0;
  border-radius: var(--radius);
  padding: 1.6rem 1.6rem 1.4rem;
  box-shadow: var(--shadow-lift);
  color: var(--ink);
}

.confirm::backdrop {
  background: rgb(19 32 58 / 55%);
  backdrop-filter: blur(2px);
}

h2 {
  font-size: 1.35rem;
}

.summary {
  margin: 0.9rem 0;
  padding: 0.85rem 1rem;
  background: var(--cream);
  border-radius: var(--radius-sm);
}

p.muted {
  margin: 0;
}

.small {
  font-size: 0.85rem;
  margin-top: 0.6rem !important;
}

.alert {
  margin: 0.9rem 0 0;
}

.dialog-actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.25rem;
}
</style>

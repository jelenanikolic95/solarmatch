<script setup lang="ts">
import { computed, ref, useTemplateRef } from 'vue'
import { ApiError } from '@/api/client'
import { acceptQuote } from '@/api/endpoints'
import BaseDialog from '@/components/BaseDialog.vue'
import { kw, money } from '@/lib/format'
import type { HomeownerQuote } from '@/types/api'

const props = defineProps<{ pendingCount: number }>()
const emit = defineEmits<{
  accepted: []
  changed: [before: HomeownerQuote]
  stale: []
}>()

const dialog = useTemplateRef('dialog')
const quote = ref<HomeownerQuote | null>(null)
const busy = ref(false)
const error = ref<string | null>(null)

const othersToDecline = computed(() => Math.max(props.pendingCount - 1, 0))

function open(q: HomeownerQuote) {
  quote.value = q
  error.value = null
  dialog.value?.open()
}

async function confirm() {
  if (!quote.value) return
  const seen = quote.value
  busy.value = true
  error.value = null
  try {
    await acceptQuote(seen.id, seen.updated_at)
    dialog.value?.close()
    emit('accepted')
  } catch (e) {
    if (e instanceof ApiError && e.code === 'quote_changed') {
      dialog.value?.close()
      emit('changed', seen)
      return
    }
    error.value = e instanceof Error ? e.message : String(e)
    if (e instanceof ApiError && e.status === 409) emit('stale')
  } finally {
    busy.value = false
  }
}

defineExpose({ open })
</script>

<template>
  <BaseDialog ref="dialog" title="Accept this quote?" @submit="confirm" @close="quote = null">
    <template v-if="quote">
      <p class="summary">
        <strong>{{ quote.installer.name }}</strong
        ><br />
        {{ money(quote.total_price) }} · {{ kw(quote.system_size_kw) }} · ${{
          quote.price_per_watt
        }}/W · {{ quote.warranty_years }}-year warranty
      </p>
      <ul class="consequences">
        <li>Your project will be <strong>closed</strong> to new quotes.</li>
        <li v-if="othersToDecline">
          The other <strong>{{ othersToDecline }}</strong> pending quote{{
            othersToDecline === 1 ? '' : 's'
          }}
          will be <strong>declined</strong>.
        </li>
        <li>{{ quote.installer.name }} will see your street address.</li>
      </ul>
      <p class="muted small">This can't be undone.</p>
      <p v-if="error" class="alert alert-error" role="alert">{{ error }}</p>
    </template>

    <template #actions>
      <button type="button" class="btn btn-ghost" @click="dialog?.close()">Cancel</button>
      <button type="submit" class="btn btn-leaf" :disabled="busy">
        {{ busy ? 'Accepting…' : 'Yes, accept quote' }}
      </button>
    </template>
  </BaseDialog>
</template>

<style scoped>
.consequences {
  margin: 0;
  padding-left: 1.2rem;
  display: grid;
  gap: 0.35rem;
}
</style>

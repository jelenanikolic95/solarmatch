<script setup lang="ts">
import { computed, ref, useTemplateRef } from 'vue'
import BaseDialog from '@/components/BaseDialog.vue'
import { count, kw, kwh, money } from '@/lib/format'
import type { HomeownerQuote } from '@/types/api'

const emit = defineEmits<{ accept: [quote: HomeownerQuote] }>()

const dialog = useTemplateRef('dialog')
const change = ref<{ before: HomeownerQuote; after: HomeownerQuote } | null>(null)

const rows = computed(() => {
  if (!change.value) return []
  const { before: b, after: a } = change.value
  const fields: { label: string; show: (q: HomeownerQuote) => string }[] = [
    { label: 'Total price', show: (q) => money(q.total_price) },
    { label: 'Price per watt', show: (q) => `$${q.price_per_watt}/W` },
    { label: 'System size', show: (q) => kw(q.system_size_kw) },
    { label: 'Panels', show: (q) => `${count(q.panel_count)} × ${q.panel_manufacturer}` },
    { label: 'Warranty', show: (q) => `${q.warranty_years} yrs` },
    { label: 'Est. production', show: (q) => `${kwh(q.annual_production_kwh)}/yr` },
    { label: 'Message', show: (q) => q.message ?? '—' },
  ]
  return fields.map(({ label, show }) => {
    const before = show(b)
    const after = show(a)
    return { label, before, after, changed: before !== after }
  })
})

function open(before: HomeownerQuote, after: HomeownerQuote) {
  change.value = { before, after }
  dialog.value?.open()
}

function acceptNew() {
  const quote = change.value?.after
  dialog.value?.close()
  if (quote) emit('accept', quote)
}

defineExpose({ open })
</script>

<template>
  <BaseDialog ref="dialog" title="This quote just changed" @close="change = null">
    <template v-if="change">
      <p class="muted">
        <strong>{{ change.after.installer.name }}</strong> updated their quote after you opened this
        page, so nothing was accepted. Please review the new values.
      </p>
      <table class="diff">
        <thead>
          <tr>
            <th scope="col"><span class="sr-only">Field</span></th>
            <th scope="col">Before</th>
            <th scope="col">Now</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="r in rows" :key="r.label" :class="{ changed: r.changed }">
            <th scope="row">{{ r.label }}</th>
            <td class="before">{{ r.before }}</td>
            <td class="after">{{ r.after }}</td>
          </tr>
        </tbody>
      </table>
    </template>

    <template #actions>
      <button type="button" class="btn btn-ghost" @click="dialog?.close()">Back to quotes</button>
      <button type="button" class="btn btn-sun" @click="acceptNew">Accept new quote…</button>
    </template>
  </BaseDialog>
</template>

<style scoped>
.diff {
  width: 100%;
  margin-top: 1rem;
  border-collapse: collapse;
  font-size: 0.92rem;
}

.diff th,
.diff td {
  padding: 0.45rem 0.5rem;
  text-align: left;
  border-bottom: 1px solid var(--line);
  vertical-align: top;
}

.diff thead th {
  color: var(--ink-faint);
  font-size: 0.75rem;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.diff tbody th {
  color: var(--ink-soft);
  font-weight: 600;
  white-space: nowrap;
}

.diff td {
  color: var(--ink-faint);
}

.diff tr.changed {
  background: #fff4d6;
}

.diff tr.changed .before {
  text-decoration: line-through;
}

.diff tr.changed .after {
  color: var(--ink);
  font-weight: 750;
}
</style>

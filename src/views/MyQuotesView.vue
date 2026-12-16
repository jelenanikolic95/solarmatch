<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { RouterLink } from 'vue-router'
import { myQuotes } from '@/api/endpoints'
import EmptyState from '@/components/EmptyState.vue'
import QuoteCard from '@/components/QuoteCard.vue'
import { US_STATES } from '@/lib/usStates'
import type { InstallerQuote, QuoteStatus } from '@/types/api'

const quotes = ref<InstallerQuote[]>([])
const loading = ref(true)
const error = ref<string | null>(null)

const totals = computed(() => {
  const t: Record<QuoteStatus, number> = { pending: 0, accepted: 0, declined: 0, withdrawn: 0 }
  for (const q of quotes.value) t[q.status]++
  return t
})

onMounted(async () => {
  try {
    quotes.value = await myQuotes()
  } catch (e) {
    error.value = e instanceof Error ? e.message : String(e)
  } finally {
    loading.value = false
  }
})
</script>

<template>
  <main class="container page">
    <div class="page-head">
      <div>
        <p class="eyebrow">Installer</p>
        <h1>My quotes</h1>
        <p class="lede">Every quote you've sent and where it stands.</p>
      </div>
      <RouterLink :to="{ name: 'browse' }" class="btn btn-sun">Find projects</RouterLink>
    </div>

    <p v-if="error" class="alert alert-error" role="alert">{{ error }}</p>

    <div v-if="loading" class="grid">
      <div v-for="n in 3" :key="n" class="skeleton" style="height: 230px" />
    </div>

    <EmptyState
      v-else-if="!error && quotes.length === 0"
      title="No quotes yet"
      text="Browse open projects and send your first quote."
    >
      <RouterLink :to="{ name: 'browse' }" class="btn btn-sun">Browse open projects</RouterLink>
    </EmptyState>

    <template v-else>
      <dl class="summary">
        <div class="card">
          <dt>Pending</dt>
          <dd>{{ totals.pending }}</dd>
        </div>
        <div class="card">
          <dt>Accepted</dt>
          <dd class="good">{{ totals.accepted }}</dd>
        </div>
        <div class="card">
          <dt>Declined</dt>
          <dd>{{ totals.declined }}</dd>
        </div>
        <div class="card">
          <dt>Withdrawn</dt>
          <dd>{{ totals.withdrawn }}</dd>
        </div>
      </dl>

      <div class="grid">
        <QuoteCard v-for="q in quotes" :key="q.id" :quote="q">
          <RouterLink :to="{ name: 'project', params: { id: q.house.id } }" class="project-link">
            {{ US_STATES[q.house.state] ?? q.house.state }} · ZIP {{ q.house.zip_code }} →
          </RouterLink>
        </QuoteCard>
      </div>
    </template>
  </main>
</template>

<style scoped>
.summary {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1rem;
  margin: 0 0 1.75rem;
}

@media (max-width: 640px) {
  .summary {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

.summary .card {
  padding: 0.9rem 1.1rem;
  box-shadow: none;
}

.summary dt {
  color: var(--ink-faint);
  font-size: 0.78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.summary dd {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.7rem;
  font-weight: 800;
}

.summary .good {
  color: var(--leaf);
}

.project-link {
  font-weight: 650;
  text-decoration: none;
  font-size: 0.92rem;
}

.project-link:hover {
  text-decoration: underline;
}
</style>

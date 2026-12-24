<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { openHouses } from '@/api/endpoints'
import AddressLocked from '@/components/AddressLocked.vue'
import EmptyState from '@/components/EmptyState.vue'
import HouseIcon from '@/components/HouseIcon.vue'
import { ROOF_LABELS, money, relativeDate } from '@/lib/format'
import { STATE_OPTIONS, US_STATES } from '@/lib/usStates'
import type { PublicHouse } from '@/types/api'

const route = useRoute()
const router = useRouter()

const PAGE_SIZE = 6

const state = ref(typeof route.query.state === 'string' ? route.query.state : '')
const page = ref(Math.max(1, Number(route.query.page) || 1))
const houses = ref<PublicHouse[]>([])
const total = ref(0)
const loading = ref(true)
const error = ref<string | null>(null)
const pageCount = computed(() => Math.max(1, Math.ceil(total.value / PAGE_SIZE)))

let latestRequest = 0

async function load() {
  const request = ++latestRequest
  loading.value = true
  error.value = null
  try {
    const result = await openHouses(state.value || undefined, page.value, PAGE_SIZE)
    if (request !== latestRequest) return
    houses.value = result.items
    total.value = result.total
    if (result.items.length === 0 && result.total > 0 && page.value > 1) {
      page.value = pageCount.value
    }
  } catch (e) {
    if (request === latestRequest) error.value = e instanceof Error ? e.message : String(e)
  } finally {
    if (request === latestRequest) loading.value = false
  }
}

watch(state, () => {
  page.value = 1
})

watch(
  [state, page],
  ([s, p]) => {
    router.replace({
      query: { ...(s ? { state: s } : {}), ...(p > 1 ? { page: String(p) } : {}) },
    })
    load()
  },
  { immediate: true },
)

function goTo(p: number) {
  page.value = p
  window.scrollTo({ top: 0, behavior: 'smooth' })
}
</script>

<template>
  <main class="container page">
    <div class="page-head">
      <div>
        <p class="eyebrow">Installer</p>
        <h1>Open projects</h1>
        <p class="lede">Homes looking for solar right now. Send as many quotes as you like.</p>
      </div>

      <div class="field filter">
        <label for="state-filter">State</label>
        <select id="state-filter" v-model="state" class="input">
          <option value="">All states</option>
          <option v-for="s in STATE_OPTIONS" :key="s.code" :value="s.code">
            {{ s.name }} ({{ s.code }})
          </option>
        </select>
      </div>
    </div>

    <p v-if="error" class="alert alert-error" role="alert">{{ error }}</p>

    <div v-if="loading" class="grid">
      <div v-for="n in 6" :key="n" class="skeleton" style="height: 250px" />
    </div>

    <EmptyState
      v-else-if="!error && houses.length === 0"
      :title="state ? `No open projects in ${US_STATES[state] ?? state}` : 'No open projects yet'"
      :text="
        state
          ? 'Try another state, or check back soon.'
          : 'Check back soon — new homes are posted every day.'
      "
    >
      <button v-if="state" type="button" class="btn btn-ghost" @click="state = ''">
        Show all states
      </button>
    </EmptyState>

    <template v-else>
      <p class="muted count" aria-live="polite">
        {{ total }} open project{{ total === 1 ? '' : 's' }}
        <template v-if="state"> in {{ US_STATES[state] ?? state }}</template>
      </p>
      <div class="grid">
        <article v-for="h in houses" :key="h.id" class="card project">
          <div class="top">
            <HouseIcon :roof="h.roof_type" />
            <div>
              <h2>{{ US_STATES[h.state] ?? h.state }}</h2>
              <p class="zip">ZIP {{ h.zip_code }}</p>
            </div>
          </div>

          <dl class="stat-row">
            <div class="stat">
              <dt>Monthly bill</dt>
              <dd>{{ money(h.avg_monthly_bill) }}</dd>
            </div>
            <div class="stat">
              <dt>Roof</dt>
              <dd>{{ ROOF_LABELS[h.roof_type] }}</dd>
            </div>
          </dl>

          <p v-if="h.note" class="note">“{{ h.note }}”</p>
          <AddressLocked />

          <div class="foot">
            <span class="when">Posted {{ relativeDate(h.created_at) }}</span>
            <RouterLink :to="{ name: 'project', params: { id: h.id } }" class="btn btn-sun btn-sm">
              Send a quote
            </RouterLink>
          </div>
        </article>
      </div>

      <nav v-if="pageCount > 1" class="pagination" aria-label="Pages">
        <button
          type="button"
          class="btn btn-ghost btn-sm"
          :disabled="page <= 1 || loading"
          @click="goTo(page - 1)"
        >
          ← Previous
        </button>
        <span class="muted">Page {{ page }} of {{ pageCount }}</span>
        <button
          type="button"
          class="btn btn-ghost btn-sm"
          :disabled="page >= pageCount || loading"
          @click="goTo(page + 1)"
        >
          Next →
        </button>
      </nav>
    </template>
  </main>
</template>

<style scoped>
.filter {
  min-width: 15rem;
}

.count {
  margin: -0.75rem 0 1rem;
  font-size: 0.92rem;
}

.project {
  padding: 1.3rem 1.4rem 1.2rem;
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  transition:
    transform 0.15s ease,
    box-shadow 0.15s ease;
}

.project:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-lift);
}

.top {
  display: flex;
  gap: 0.9rem;
  align-items: center;
}

h2 {
  font-size: 1.15rem;
}

.zip {
  margin: 0;
  color: var(--ink-soft);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.note {
  margin: 0;
  color: var(--ink-soft);
  font-style: italic;
  font-size: 0.92rem;
}

.foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: auto;
  padding-top: 0.85rem;
  border-top: 1px solid var(--line);
}

.when {
  color: var(--ink-faint);
  font-size: 0.82rem;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  margin-top: 2rem;
  font-size: 0.92rem;
}
</style>

<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { RouterLink, useRoute } from 'vue-router'
import { myHouses } from '@/api/endpoints'
import EmptyState from '@/components/EmptyState.vue'
import HouseIcon from '@/components/HouseIcon.vue'
import { HOUSE_STATUS_LABELS, ROOF_LABELS, money, relativeDate } from '@/lib/format'
import { US_STATES } from '@/lib/usStates'
import type { OwnerHouse } from '@/types/api'

const route = useRoute()
const houses = ref<OwnerHouse[]>([])
const loading = ref(true)
const error = ref<string | null>(null)
const justCreated = Number(route.query.created) || null

onMounted(async () => {
  try {
    houses.value = await myHouses()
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
        <p class="eyebrow">Homeowner</p>
        <h1>My homes</h1>
        <p class="lede">Each home is a project installers can send quotes on.</p>
      </div>
      <RouterLink :to="{ name: 'new-house' }" class="btn btn-sun">+ Add a home</RouterLink>
    </div>

    <p v-if="justCreated" class="alert alert-success" role="status" style="margin-bottom: 1.25rem">
      Your home is posted. Installers in your state can now send you quotes.
    </p>
    <p v-if="error" class="alert alert-error" role="alert">{{ error }}</p>

    <div v-if="loading" class="grid">
      <div v-for="n in 3" :key="n" class="skeleton" style="height: 220px" />
    </div>

    <EmptyState
      v-else-if="!error && houses.length === 0"
      title="No homes yet"
      text="Add your home to start receiving solar quotes from installers in your state."
    >
      <RouterLink :to="{ name: 'new-house' }" class="btn btn-sun">Add your first home</RouterLink>
    </EmptyState>

    <div v-else class="grid">
      <article
        v-for="h in houses"
        :key="h.id"
        class="card house"
        :class="{ highlight: h.id === justCreated }"
      >
        <div class="top">
          <HouseIcon :roof="h.roof_type" />
          <span class="badge" :class="`badge-${h.status}`">{{
            HOUSE_STATUS_LABELS[h.status]
          }}</span>
        </div>
        <h2>{{ h.street_address }}</h2>
        <p class="muted place">{{ US_STATES[h.state] ?? h.state }} · {{ h.zip_code }}</p>

        <dl class="stat-row">
          <div class="stat">
            <dt>Monthly bill</dt>
            <dd>{{ money(h.avg_monthly_bill) }}</dd>
          </div>
          <div class="stat">
            <dt>Roof</dt>
            <dd>{{ ROOF_LABELS[h.roof_type] }}</dd>
          </div>
          <div class="stat">
            <dt>Quotes</dt>
            <dd>{{ h.quote_count }}</dd>
          </div>
        </dl>

        <p v-if="h.note" class="note">“{{ h.note }}”</p>
        <div class="foot">
          <span class="when">Posted {{ relativeDate(h.created_at) }}</span>
          <RouterLink
            :to="{ name: 'house', params: { id: h.id } }"
            class="btn btn-sm"
            :class="h.quote_count && h.status === 'open' ? 'btn-sun' : 'btn-ghost'"
          >
            {{
              h.status === 'closed'
                ? 'View result'
                : h.quote_count
                  ? `Compare ${h.quote_count} quote${h.quote_count === 1 ? '' : 's'}`
                  : 'View'
            }}
          </RouterLink>
        </div>
      </article>
    </div>
  </main>
</template>

<style scoped>
.house {
  padding: 1.35rem 1.4rem 1.2rem;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.house.highlight {
  border-color: var(--sun);
  box-shadow:
    0 0 0 3px rgb(255 183 3 / 25%),
    var(--shadow);
}

.top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

h2 {
  font-size: 1.15rem;
}

.place {
  margin: -0.3rem 0 0.4rem;
}

.note {
  margin: 0.25rem 0 0;
  color: var(--ink-soft);
  font-style: italic;
  font-size: 0.92rem;
}

.foot {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  margin-top: auto;
  padding-top: 0.85rem;
  border-top: 1px solid var(--line);
}

.when {
  color: var(--ink-faint);
  font-size: 0.82rem;
}
</style>

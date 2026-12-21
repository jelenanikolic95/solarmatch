<script setup lang="ts">
import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { houseQuotes, myHouse } from '@/api/endpoints'
import AcceptQuoteDialog from '@/components/AcceptQuoteDialog.vue'
import HouseIcon from '@/components/HouseIcon.vue'
import QuoteChangedDialog from '@/components/QuoteChangedDialog.vue'
import QuoteCompareTable from '@/components/QuoteCompareTable.vue'
import QuoteSortPicker from '@/components/QuoteSortPicker.vue'
import { HOUSE_STATUS_LABELS, ROOF_LABELS, money } from '@/lib/format'
import { isQuoteSort } from '@/lib/quoteSorts'
import { US_STATES } from '@/lib/usStates'
import type { HomeownerQuote, OwnerHouse, QuoteSort } from '@/types/api'

const props = defineProps<{ id: number }>()
const route = useRoute()
const router = useRouter()

const sort = ref<QuoteSort>(isQuoteSort(route.query.sort) ? route.query.sort : 'total_price')
const house = ref<OwnerHouse | null>(null)
const quotes = ref<HomeownerQuote[]>([])
const loadError = ref<string | null>(null)
const quotesError = ref<string | null>(null)
const loadingQuotes = ref(false)
const justAccepted = ref(false)

const pending = computed(() => quotes.value.filter((q) => q.status === 'pending'))
const accepted = computed(() => quotes.value.find((q) => q.status === 'accepted') ?? null)
const canAccept = computed(() => house.value?.status === 'open')

let latestRequest = 0

async function loadQuotes() {
  const request = ++latestRequest
  loadingQuotes.value = true
  try {
    const result = await houseQuotes(props.id, sort.value)
    if (request !== latestRequest) return
    quotes.value = result
    quotesError.value = null
  } catch (e) {
    if (request !== latestRequest) return
    quotesError.value = e instanceof Error ? e.message : String(e)
  } finally {
    if (request === latestRequest) loadingQuotes.value = false
  }
}

async function reload() {
  try {
    house.value = await myHouse(props.id)
  } catch (e) {
    quotesError.value = e instanceof Error ? e.message : String(e)
    return
  }
  await loadQuotes()
}

onMounted(async () => {
  try {
    house.value = await myHouse(props.id)
  } catch (e) {
    loadError.value =
      e instanceof ApiError && e.status === 404
        ? 'This home was not found.'
        : e instanceof Error
          ? e.message
          : String(e)
    return
  }
  await loadQuotes()
})

watch(sort, (value) => {
  router.replace({ query: { ...route.query, sort: value } })
  loadQuotes()
})

const acceptDialog = useTemplateRef('acceptDialog')
const changedDialog = useTemplateRef('changedDialog')

async function onAccepted() {
  justAccepted.value = true
  await reload()
}

async function onChanged(before: HomeownerQuote) {
  await loadQuotes()
  const after = quotes.value.find((q) => q.id === before.id)
  if (after?.status === 'pending') changedDialog.value?.open(before, after)
}
</script>

<template>
  <main class="container page">
    <RouterLink :to="{ name: 'my-houses' }" class="back-link">← My homes</RouterLink>

    <p v-if="loadError" class="alert alert-error" role="alert">{{ loadError }}</p>

    <template v-else-if="house">
      <section class="house card">
        <HouseIcon :roof="house.roof_type" :size="88" />
        <div class="house-main">
          <p class="eyebrow">Compare quotes</p>
          <h1>{{ house.street_address }}</h1>
          <p class="muted">
            {{ US_STATES[house.state] ?? house.state }} · {{ house.zip_code }} ·
            {{ ROOF_LABELS[house.roof_type] }} roof · {{ money(house.avg_monthly_bill) }}/mo
          </p>
        </div>
        <span class="badge" :class="`badge-${house.status}`">
          {{ HOUSE_STATUS_LABELS[house.status] }}
        </span>
      </section>

      <p v-if="justAccepted && accepted" class="alert alert-success" role="status">
        🎉 You accepted {{ accepted.installer.name }}'s quote. The project is now closed, and
        {{ accepted.installer.name }} can see your street address to get in touch.
      </p>
      <p v-else-if="accepted" class="alert alert-success" role="status">
        You accepted {{ accepted.installer.name }}'s quote of {{ money(accepted.total_price) }}.
      </p>

      <p v-if="quotesError" class="alert alert-error" role="alert">
        Couldn't load the latest quotes: {{ quotesError }}
        <button type="button" class="btn btn-ghost btn-sm" @click="reload">Try again</button>
      </p>

      <div v-if="quotes.length || loadingQuotes" class="toolbar">
        <p class="muted">
          {{ quotes.length }} quote{{ quotes.length === 1 ? '' : 's' }}
          <template v-if="canAccept && pending.length">
            · pick the one you like and accept it</template
          >
        </p>
        <QuoteSortPicker v-model="sort" />
      </div>

      <div v-if="!quotes.length && !loadingQuotes && !quotesError" class="empty card">
        <h2>No quotes yet</h2>
        <p class="muted">
          Installers in {{ US_STATES[house.state] ?? house.state }} can see your home now. You'll be
          able to compare their quotes here.
        </p>
      </div>

      <QuoteCompareTable
        v-else-if="quotes.length || loadingQuotes"
        v-model:sort="sort"
        :quotes="quotes"
        :can-accept="canAccept"
        :dim="loadingQuotes"
        @accept="acceptDialog?.open($event)"
      />
    </template>

    <div v-else class="skeleton" style="height: 420px" />

    <AcceptQuoteDialog
      ref="acceptDialog"
      :pending-count="pending.length"
      @accepted="onAccepted"
      @changed="onChanged"
      @stale="reload"
    />
    <QuoteChangedDialog ref="changedDialog" @accept="acceptDialog?.open($event)" />
  </main>
</template>

<style scoped>
.house {
  display: flex;
  align-items: center;
  gap: 1.25rem;
  padding: 1.25rem 1.5rem;
  margin-bottom: 1.25rem;
  background:
    radial-gradient(500px 200px at 100% 0%, rgb(255 183 3 / 16%), transparent 70%), var(--card);
}

.house-main {
  flex: 1;
  min-width: 0;
}

.house h1 {
  font-size: clamp(1.4rem, 2.4vw, 1.8rem);
}

.house p.muted {
  margin: 0.25rem 0 0;
}

@media (max-width: 640px) {
  .house {
    flex-wrap: wrap;
    gap: 0.75rem;
  }

  .house > .house-icon {
    display: none;
  }

  .house-main {
    flex-basis: 100%;
  }
}

.alert {
  margin: 0 0 1.25rem;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
  margin-bottom: 1rem;
}

.toolbar p {
  margin: 0;
}

.empty {
  padding: 2.5rem 1.5rem;
  text-align: center;
  border-style: dashed;
  box-shadow: none;
  background: rgb(255 255 255 / 60%);
}

.empty h2 {
  font-size: 1.2rem;
}

.empty p {
  margin: 0.5rem auto 0;
  max-width: 48ch;
}
</style>

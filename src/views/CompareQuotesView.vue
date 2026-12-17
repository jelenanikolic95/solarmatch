<script setup lang="ts">
import { computed, onMounted, ref, useTemplateRef, watch } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { acceptQuote, houseQuotes, myHouse } from '@/api/endpoints'
import HouseIcon from '@/components/HouseIcon.vue'
import {
  HOUSE_STATUS_LABELS,
  QUOTE_STATUS_LABELS,
  ROOF_LABELS,
  count,
  kw,
  kwh,
  money,
  relativeDate,
} from '@/lib/format'
import { US_STATES } from '@/lib/usStates'
import type { HomeownerQuote, OwnerHouse, QuoteSort } from '@/types/api'

const props = defineProps<{ id: number }>()
const route = useRoute()
const router = useRouter()

const SORTS: { value: QuoteSort; label: string; short: string; hint: string }[] = [
  { value: 'total_price', label: 'Total price', short: 'Total price', hint: 'Lowest first' },
  { value: 'price_per_watt', label: 'Price per watt', short: '$/W', hint: 'Lowest first' },
  { value: 'warranty', label: 'Warranty', short: 'Warranty', hint: 'Longest first' },
]
const isSort = (v: unknown): v is QuoteSort => SORTS.some((s) => s.value === v)

const sort = ref<QuoteSort>(isSort(route.query.sort) ? route.query.sort : 'total_price')
const house = ref<OwnerHouse | null>(null)
const quotes = ref<HomeownerQuote[]>([])
const loadError = ref<string | null>(null)
const loadingQuotes = ref(false)

const pending = computed(() => quotes.value.filter((q) => q.status === 'pending'))
const accepted = computed(() => quotes.value.find((q) => q.status === 'accepted') ?? null)
const canAccept = computed(() => house.value?.status === 'open')

const best = computed(() => {
  const list = quotes.value
  if (list.length < 2) return { price: null, ppw: null, warranty: null }
  const min = (f: (q: HomeownerQuote) => number) => Math.min(...list.map(f))
  const max = (f: (q: HomeownerQuote) => number) => Math.max(...list.map(f))
  return {
    price: min((q) => Number(q.total_price)),
    ppw: min((q) => Number(q.price_per_watt)),
    warranty: max((q) => q.warranty_years),
  }
})

async function loadQuotes() {
  loadingQuotes.value = true
  try {
    quotes.value = await houseQuotes(props.id, sort.value)
  } catch (e) {
    loadError.value = e instanceof Error ? e.message : String(e)
  } finally {
    loadingQuotes.value = false
  }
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

const dialog = useTemplateRef<HTMLDialogElement>('dialog')
const toAccept = ref<HomeownerQuote | null>(null)
const accepting = ref(false)
const acceptError = ref<string | null>(null)
const justAccepted = ref(false)

const othersToDecline = computed(() =>
  toAccept.value ? pending.value.filter((q) => q.id !== toAccept.value!.id).length : 0,
)

function askAccept(quote: HomeownerQuote) {
  toAccept.value = quote
  acceptError.value = null
  dialog.value?.showModal()
}

function closeDialog() {
  dialog.value?.close()
}

async function confirmAccept() {
  if (!toAccept.value) return
  accepting.value = true
  acceptError.value = null
  try {
    await acceptQuote(toAccept.value.id, toAccept.value.updated_at)
    closeDialog()
    justAccepted.value = true
    house.value = await myHouse(props.id)
    await loadQuotes()
  } catch (e) {
    if (e instanceof ApiError && e.code === 'quote_changed') {
      await showChanged(toAccept.value)
      return
    }
    acceptError.value = e instanceof Error ? e.message : String(e)
    if (e instanceof ApiError && e.status === 409) {
      house.value = await myHouse(props.id)
      await loadQuotes()
    }
  } finally {
    accepting.value = false
  }
}

const changedDialog = useTemplateRef<HTMLDialogElement>('changedDialog')
const changed = ref<{ before: HomeownerQuote; after: HomeownerQuote } | null>(null)

const changedRows = computed(() => {
  if (!changed.value) return []
  const { before: b, after: a } = changed.value
  const rows = [
    { label: 'Total price', before: money(b.total_price), after: money(a.total_price) },
    { label: 'Price per watt', before: `$${b.price_per_watt}/W`, after: `$${a.price_per_watt}/W` },
    { label: 'System size', before: kw(b.system_size_kw), after: kw(a.system_size_kw) },
    {
      label: 'Panels',
      before: `${count(b.panel_count)} × ${b.panel_manufacturer}`,
      after: `${count(a.panel_count)} × ${a.panel_manufacturer}`,
    },
    { label: 'Warranty', before: `${b.warranty_years} yrs`, after: `${a.warranty_years} yrs` },
    {
      label: 'Est. production',
      before: `${kwh(b.annual_production_kwh)}/yr`,
      after: `${kwh(a.annual_production_kwh)}/yr`,
    },
    { label: 'Message', before: b.message ?? '—', after: a.message ?? '—' },
  ]
  return rows.map((r) => ({ ...r, changed: r.before !== r.after }))
})

async function showChanged(before: HomeownerQuote) {
  closeDialog()
  await loadQuotes()
  const after = quotes.value.find((q) => q.id === before.id)
  if (!after || after.status !== 'pending') return
  changed.value = { before, after }
  changedDialog.value?.showModal()
}

function acceptUpdated() {
  const quote = changed.value?.after
  changedDialog.value?.close()
  if (quote) askAccept(quote)
}
</script>

<template>
  <main class="container page">
    <RouterLink :to="{ name: 'my-houses' }" class="back">← My homes</RouterLink>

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

      <div v-if="quotes.length || loadingQuotes" class="toolbar">
        <p class="muted">
          {{ quotes.length }} quote{{ quotes.length === 1 ? '' : 's' }}
          <template v-if="canAccept && pending.length">
            · pick the one you like and accept it</template
          >
        </p>
        <div class="sort" role="radiogroup" aria-label="Sort quotes by">
          <span class="sort-label">Sort by</span>
          <label v-for="s in SORTS" :key="s.value" :title="s.hint">
            <input v-model="sort" type="radio" name="sort" :value="s.value" />
            <span>{{ s.label }}</span>
          </label>
        </div>
      </div>

      <div v-if="!quotes.length && !loadingQuotes" class="empty card">
        <h2>No quotes yet</h2>
        <p class="muted">
          Installers in {{ US_STATES[house.state] ?? house.state }} can see your home now. You'll be
          able to compare their quotes here.
        </p>
      </div>

      <div v-else class="compare-wrap" :class="{ dim: loadingQuotes }">
        <table class="compare">
          <thead>
            <tr>
              <th scope="col" class="c-rank"><span class="sr-only">Rank</span></th>
              <th scope="col">Installer</th>
              <th
                v-for="s in SORTS"
                :key="s.value"
                scope="col"
                class="num"
                :aria-sort="
                  sort === s.value
                    ? s.value === 'warranty'
                      ? 'descending'
                      : 'ascending'
                    : undefined
                "
              >
                <button
                  type="button"
                  class="th-sort"
                  :class="{ active: sort === s.value }"
                  :title="`Sort by ${s.label.toLowerCase()} (${s.hint.toLowerCase()})`"
                  @click="sort = s.value"
                >
                  {{ s.short
                  }}<span class="arrow" aria-hidden="true">{{ sort === s.value ? '↓' : '↕' }}</span>
                </button>
              </th>
              <th scope="col">System</th>
              <th scope="col" class="num">Est. production</th>
              <th scope="col">Status</th>
              <th scope="col" class="c-action"><span class="sr-only">Action</span></th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(q, i) in quotes" :key="q.id" :class="`is-${q.status}`">
              <td class="c-rank">{{ i + 1 }}</td>
              <td class="c-installer">
                <span class="installer">{{ q.installer.name }}</span>
                <span v-if="q.message" class="msg" :title="q.message">“{{ q.message }}”</span>
                <span class="when"
                  >Received {{ relativeDate(q.created_at)
                  }}<template v-if="q.status === 'pending' && q.updated_at !== q.created_at">
                    · edited {{ relativeDate(q.updated_at) }}</template
                  ></span
                >
              </td>
              <td data-label="Total price" class="num" :class="{ sorted: sort === 'total_price' }">
                <span class="big">{{ money(q.total_price) }}</span>
                <span v-if="Number(q.total_price) === best.price" class="best">Lowest</span>
              </td>
              <td
                data-label="Price per watt"
                class="num"
                :class="{ sorted: sort === 'price_per_watt' }"
              >
                <span class="ppw">${{ q.price_per_watt }}<small>/W</small></span>
                <span v-if="Number(q.price_per_watt) === best.ppw" class="best">Lowest</span>
              </td>
              <td data-label="Warranty" class="num" :class="{ sorted: sort === 'warranty' }">
                <span class="strong">{{ q.warranty_years }} yrs</span>
                <span v-if="q.warranty_years === best.warranty" class="best">Longest</span>
              </td>
              <td data-label="System">
                <span class="strong">{{ kw(q.system_size_kw) }}</span>
                <span class="sub">{{ count(q.panel_count) }} × {{ q.panel_manufacturer }}</span>
              </td>
              <td data-label="Est. production" class="num">
                {{ kwh(q.annual_production_kwh) }}<span class="sub">per year</span>
              </td>
              <td data-label="Status">
                <span class="badge" :class="`badge-${q.status}`">
                  {{ QUOTE_STATUS_LABELS[q.status] }}
                </span>
              </td>
              <td class="c-action">
                <button
                  v-if="canAccept && q.status === 'pending'"
                  type="button"
                  class="btn btn-sun btn-sm"
                  @click="askAccept(q)"
                >
                  Accept
                </button>
                <span v-else-if="q.status === 'accepted'" class="winner">✓ Chosen</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <div v-else class="skeleton" style="height: 420px" />

    <dialog ref="dialog" class="confirm" aria-labelledby="confirm-title" @close="toAccept = null">
      <form v-if="toAccept" method="dialog" @submit.prevent="confirmAccept">
        <h2 id="confirm-title">Accept this quote?</h2>
        <p class="summary">
          <strong>{{ toAccept.installer.name }}</strong
          ><br />
          {{ money(toAccept.total_price) }} · {{ kw(toAccept.system_size_kw) }} · ${{
            toAccept.price_per_watt
          }}/W · {{ toAccept.warranty_years }}-year warranty
        </p>
        <ul class="consequences">
          <li>Your project will be <strong>closed</strong> to new quotes.</li>
          <li v-if="othersToDecline">
            The other <strong>{{ othersToDecline }}</strong> pending quote{{
              othersToDecline === 1 ? '' : 's'
            }}
            will be <strong>declined</strong>.
          </li>
          <li>{{ toAccept.installer.name }} will see your street address.</li>
        </ul>
        <p class="muted small">This can't be undone.</p>
        <p v-if="acceptError" class="alert alert-error" role="alert">{{ acceptError }}</p>
        <div class="dialog-actions">
          <button type="button" class="btn btn-ghost" @click="closeDialog">Cancel</button>
          <button type="submit" class="btn btn-leaf" :disabled="accepting">
            {{ accepting ? 'Accepting…' : 'Yes, accept quote' }}
          </button>
        </div>
      </form>
    </dialog>

    <dialog
      ref="changedDialog"
      class="confirm"
      aria-labelledby="changed-title"
      @close="changed = null"
    >
      <div v-if="changed">
        <h2 id="changed-title">This quote just changed</h2>
        <p class="muted">
          <strong>{{ changed.after.installer.name }}</strong> updated their quote after you opened
          this page, so nothing was accepted. Please review the new values.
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
            <tr v-for="r in changedRows" :key="r.label" :class="{ changed: r.changed }">
              <th scope="row">{{ r.label }}</th>
              <td class="before">{{ r.before }}</td>
              <td class="after">{{ r.after }}</td>
            </tr>
          </tbody>
        </table>
        <div class="dialog-actions">
          <button type="button" class="btn btn-ghost" @click="changedDialog?.close()">
            Back to quotes
          </button>
          <button type="button" class="btn btn-sun" @click="acceptUpdated">
            Accept new quote…
          </button>
        </div>
      </div>
    </dialog>
  </main>
</template>

<style scoped>
.back {
  display: inline-block;
  margin-bottom: 1.25rem;
  color: var(--ink-soft);
  text-decoration: none;
  font-weight: 600;
}

.back:hover {
  color: var(--sun-deep);
}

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

.sort {
  display: inline-flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.25rem;
  padding: 0.3rem;
  background: var(--sand);
  border-radius: 999px;
}

.sort-label {
  padding: 0 0.5rem 0 0.6rem;
  color: var(--ink-soft);
  font-size: 0.85rem;
  font-weight: 650;
}

.sort label {
  position: relative;
  cursor: pointer;
}

.sort input {
  position: absolute;
  opacity: 0;
}

.sort label span {
  display: block;
  white-space: nowrap;
  padding: 0.45rem 0.95rem;
  border-radius: 999px;
  font-size: 0.9rem;
  font-weight: 650;
  color: var(--ink-soft);
  transition:
    background 0.15s,
    color 0.15s;
}

.sort label:hover span {
  color: var(--ink);
}

.sort input:checked + span {
  background: var(--night);
  color: #fff;
}

.sort input:focus-visible + span {
  outline: 3px solid var(--sun);
  outline-offset: 2px;
}

.compare-wrap {
  overflow-x: auto;
  border: 1px solid var(--line);
  border-radius: var(--radius);
  background: var(--card);
  box-shadow: var(--shadow);
  transition: opacity 0.15s;
}

.compare-wrap.dim {
  opacity: 0.55;
}

.compare {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
}

.compare th,
.compare td {
  padding: 0.9rem 0.9rem;
  border-bottom: 1px solid var(--line);
  text-align: left;
  vertical-align: middle;
}

.compare thead th {
  background: #fffdf8;
  color: var(--ink-soft);
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  white-space: nowrap;
}

.compare tbody tr:last-child td {
  border-bottom: 0;
}

.compare tbody tr {
  transition: background 0.15s;
}

.compare tbody tr:hover td {
  background-color: #fffaf0;
}

.th-sort {
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  border: 0;
  background: none;
  padding: 0.2rem 0.3rem;
  margin: -0.2rem -0.3rem;
  border-radius: 6px;
  font: inherit;
  color: inherit;
  letter-spacing: inherit;
  text-transform: inherit;
  cursor: pointer;
}

.th-sort:hover {
  color: var(--ink);
  background: var(--sand);
}

.th-sort.active {
  color: var(--sun-deep);
}

.th-sort .arrow {
  font-size: 0.9em;
  opacity: 0.55;
}

.th-sort.active .arrow {
  opacity: 1;
}

.c-rank {
  width: 2.5rem;
  color: var(--ink-faint);
  font-weight: 700;
  text-align: center !important;
}

.c-installer {
  min-width: 190px;
  max-width: 280px;
}

.c-installer > span,
.compare .sub {
  display: block;
}

.installer {
  font-family: var(--font-display);
  font-weight: 750;
}

.msg {
  margin-top: 0.15rem;
  color: var(--ink-soft);
  font-style: italic;
  font-size: 0.85rem;
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.when {
  margin-top: 0.15rem;
  color: var(--ink-faint);
  font-size: 0.78rem;
}

.compare .sub {
  color: var(--ink-faint);
  font-size: 0.8rem;
  white-space: nowrap;
}

td.sorted {
  background-color: #fffaf0;
}

.big {
  font-family: var(--font-display);
  font-size: 1.1rem;
  font-weight: 800;
  white-space: nowrap;
}

.ppw,
.strong {
  font-weight: 750;
  white-space: nowrap;
}

.ppw small {
  font-weight: 600;
  color: var(--ink-soft);
}

.best {
  display: table;
  margin-top: 0.25rem;
  padding: 0.05rem 0.5rem;
  border-radius: 999px;
  background: var(--leaf-bg);
  color: var(--leaf);
  font-size: 0.7rem;
  font-weight: 750;
}

.c-action {
  text-align: right !important;
  white-space: nowrap;
}

tr.is-accepted td {
  background-color: #eefaf4 !important;
}

tr.is-accepted td:first-child {
  box-shadow: inset 4px 0 0 var(--leaf);
}

tr.is-declined td {
  color: var(--ink-faint);
}

tr.is-declined .big,
tr.is-declined .ppw,
tr.is-declined .strong,
tr.is-declined .installer {
  color: var(--ink-faint);
}

.winner {
  color: var(--leaf);
  font-weight: 750;
}

@media (max-width: 760px) {
  .sort-label {
    display: none;
  }

  .compare-wrap {
    overflow: visible;
  }

  .compare thead {
    display: none;
  }

  .compare,
  .compare tbody {
    display: block;
  }

  .compare tbody tr {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 0.75rem 1rem;
    padding: 1rem 1.1rem;
    border-bottom: 1px solid var(--line);
  }

  .compare tbody tr:last-child {
    border-bottom: 0;
  }

  .compare tbody td {
    display: block;
    padding: 0;
    border: 0;
    background: none;
  }

  .compare tbody tr.is-accepted {
    background: #eefaf4;
    box-shadow: inset 4px 0 0 var(--leaf);
  }

  .compare tbody tr.is-accepted td:first-child {
    box-shadow: none;
  }

  .compare td[data-label]::before {
    content: attr(data-label);
    display: block;
    color: var(--ink-faint);
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
  }

  .c-rank {
    display: none !important;
  }

  .c-installer {
    grid-column: 1 / -1;
    max-width: none;
  }

  .c-action {
    grid-column: 1 / -1;
    text-align: left !important;
  }

  .c-action:empty {
    display: none !important;
  }

  .c-action .btn {
    width: 100%;
  }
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

.confirm h2 {
  font-size: 1.35rem;
}

.summary {
  margin: 0.9rem 0;
  padding: 0.85rem 1rem;
  background: var(--cream);
  border-radius: var(--radius-sm);
  line-height: 1.6;
}

.consequences {
  margin: 0;
  padding-left: 1.2rem;
  display: grid;
  gap: 0.35rem;
}

.small {
  font-size: 0.85rem;
  margin: 0.75rem 0 0;
}

.confirm .alert {
  margin: 0.9rem 0 0;
}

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

.dialog-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.25rem;
}

@media (max-width: 480px) {
  .dialog-actions .btn {
    flex: 1 1 auto;
  }
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
  white-space: nowrap;
}
</style>

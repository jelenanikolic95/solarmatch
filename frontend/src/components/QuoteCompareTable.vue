<script setup lang="ts">
import { computed } from 'vue'
import { QUOTE_STATUS_LABELS, count, kw, kwh, money, relativeDate } from '@/lib/format'
import { QUOTE_SORTS } from '@/lib/quoteSorts'
import type { HomeownerQuote, QuoteSort } from '@/types/api'

const props = defineProps<{ quotes: HomeownerQuote[]; canAccept: boolean; dim?: boolean }>()
const sort = defineModel<QuoteSort>('sort', { required: true })
const emit = defineEmits<{ accept: [quote: HomeownerQuote] }>()

const best = computed(() => {
  const list = props.quotes.filter((q) => q.status === 'pending')
  if (list.length < 2) return { price: null, ppw: null, warranty: null }
  const min = (f: (q: HomeownerQuote) => number) => Math.min(...list.map(f))
  const max = (f: (q: HomeownerQuote) => number) => Math.max(...list.map(f))
  return {
    price: min((q) => Number(q.total_price)),
    ppw: min((q) => Number(q.price_per_watt)),
    warranty: max((q) => q.warranty_years),
  }
})

const ariaSort = (value: QuoteSort) =>
  sort.value === value ? (value === 'warranty' ? 'descending' : 'ascending') : undefined
</script>

<template>
  <div class="compare-wrap" :class="{ dim }">
    <table class="compare">
      <thead>
        <tr>
          <th scope="col" class="c-rank"><span class="sr-only">Rank</span></th>
          <th scope="col">Installer</th>
          <th
            v-for="s in QUOTE_SORTS"
            :key="s.value"
            scope="col"
            class="num"
            :aria-sort="ariaSort(s.value)"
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
            <span v-if="q.status === 'pending' && Number(q.total_price) === best.price" class="best"
              >Lowest</span
            >
          </td>
          <td
            data-label="Price per watt"
            class="num"
            :class="{ sorted: sort === 'price_per_watt' }"
          >
            <span class="ppw">${{ q.price_per_watt }}<small>/W</small></span>
            <span
              v-if="q.status === 'pending' && Number(q.price_per_watt) === best.ppw"
              class="best"
              >Lowest</span
            >
          </td>
          <td data-label="Warranty" class="num" :class="{ sorted: sort === 'warranty' }">
            <span class="strong">{{ q.warranty_years }} yrs</span>
            <span v-if="q.status === 'pending' && q.warranty_years === best.warranty" class="best"
              >Longest</span
            >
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
              @click="emit('accept', q)"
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

<style scoped>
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

  .compare tbody tr.is-accepted td {
    background-color: transparent !important;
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
</style>

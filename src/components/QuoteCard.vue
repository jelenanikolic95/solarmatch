<script setup lang="ts">
import { computed } from 'vue'
import { QUOTE_STATUS_LABELS, count, kw, kwh, money, relativeDate } from '@/lib/format'
import type { Quote } from '@/types/api'

const props = defineProps<{ quote: Quote; highlight?: boolean }>()

const edited = computed(
  () => props.quote.status === 'pending' && props.quote.updated_at !== props.quote.created_at,
)
</script>

<template>
  <article class="card quote" :class="{ highlight }">
    <header>
      <div>
        <p class="price">{{ money(quote.total_price) }}</p>
        <p class="ppw">
          <strong>${{ quote.price_per_watt }}</strong
          >/W · {{ kw(quote.system_size_kw) }}
        </p>
      </div>
      <span class="badge" :class="`badge-${quote.status}`">{{
        QUOTE_STATUS_LABELS[quote.status]
      }}</span>
    </header>
    <dl class="stat-row">
      <div class="stat">
        <dt>Panels</dt>
        <dd>{{ count(quote.panel_count) }} × {{ quote.panel_manufacturer }}</dd>
      </div>
      <div class="stat">
        <dt>Warranty</dt>
        <dd>{{ quote.warranty_years }} yrs</dd>
      </div>
      <div class="stat">
        <dt>Est. production</dt>
        <dd>{{ kwh(quote.annual_production_kwh) }}/yr</dd>
      </div>
    </dl>
    <p v-if="quote.message" class="message">“{{ quote.message }}”</p>
    <slot />
    <footer>
      <p class="when">
        Sent {{ relativeDate(quote.created_at)
        }}<template v-if="edited"> · edited {{ relativeDate(quote.updated_at) }}</template>
      </p>
      <div v-if="$slots.actions" class="actions"><slot name="actions" /></div>
    </footer>
  </article>
</template>

<style scoped>
.quote {
  padding: 1.2rem 1.3rem;
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
}

.quote.highlight {
  border-color: var(--sun);
  box-shadow:
    0 0 0 3px rgb(255 183 3 / 25%),
    var(--shadow);
}

header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 1rem;
}

.price {
  margin: 0;
  font-family: var(--font-display);
  font-size: 1.45rem;
  font-weight: 800;
  font-variant-numeric: tabular-nums;
}

.ppw {
  margin: 0;
  color: var(--ink-soft);
  font-size: 0.9rem;
}

.ppw strong {
  color: var(--sun-deep);
}

.message {
  margin: 0;
  color: var(--ink-soft);
  font-style: italic;
  font-size: 0.92rem;
}

footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.75rem;
  flex-wrap: wrap;
}

.actions {
  display: flex;
  gap: 0.5rem;
}

.when {
  margin: 0;
  color: var(--ink-faint);
  font-size: 0.8rem;
}
</style>

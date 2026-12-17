<script setup lang="ts">
import { QUOTE_SORTS } from '@/lib/quoteSorts'
import type { QuoteSort } from '@/types/api'

const sort = defineModel<QuoteSort>({ required: true })
</script>

<template>
  <div class="sort" role="radiogroup" aria-label="Sort quotes by">
    <span class="sort-label">Sort by</span>
    <label v-for="s in QUOTE_SORTS" :key="s.value" :title="s.hint">
      <input v-model="sort" type="radio" name="sort" :value="s.value" />
      <span>{{ s.label }}</span>
    </label>
  </div>
</template>

<style scoped>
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

@media (max-width: 760px) {
  .sort-label {
    display: none;
  }
}
</style>

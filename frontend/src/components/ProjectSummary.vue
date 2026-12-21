<script setup lang="ts">
import AddressLocked from '@/components/AddressLocked.vue'
import HouseIcon from '@/components/HouseIcon.vue'
import { HOUSE_STATUS_LABELS, ROOF_LABELS, money, relativeDate } from '@/lib/format'
import { US_STATES } from '@/lib/usStates'
import type { PublicHouse } from '@/types/api'

defineProps<{ house: PublicHouse }>()
</script>

<template>
  <aside class="card card-pad project">
    <HouseIcon :roof="house.roof_type" :size="96" />
    <div>
      <p class="eyebrow">Project #{{ house.id }}</p>
      <h1>{{ US_STATES[house.state] ?? house.state }} · {{ house.zip_code }}</h1>
    </div>
    <span class="badge" :class="`badge-${house.status}`">{{
      HOUSE_STATUS_LABELS[house.status]
    }}</span>

    <p v-if="house.street_address" class="address">📍 {{ house.street_address }}</p>
    <AddressLocked v-else />

    <dl class="facts">
      <div class="stat">
        <dt>Avg. monthly bill</dt>
        <dd>{{ money(house.avg_monthly_bill) }}</dd>
      </div>
      <div class="stat">
        <dt>Roof type</dt>
        <dd>{{ ROOF_LABELS[house.roof_type] }}</dd>
      </div>
      <div class="stat">
        <dt>Posted</dt>
        <dd>{{ relativeDate(house.created_at) }}</dd>
      </div>
    </dl>
    <blockquote v-if="house.note" class="note">{{ house.note }}</blockquote>
  </aside>
</template>

<style scoped>
.project {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  position: sticky;
  top: 88px;
  background:
    radial-gradient(400px 200px at 100% 0%, rgb(255 183 3 / 16%), transparent 70%), var(--card);
}

@media (max-width: 900px) {
  .project {
    position: static;
  }
}

.project h1 {
  font-size: 1.45rem;
}

.project .badge {
  align-self: flex-start;
}

.address {
  margin: 0;
  font-weight: 650;
}

.facts {
  display: grid;
  gap: 0.75rem;
  margin: 0.25rem 0 0;
  padding-top: 0.85rem;
  border-top: 1px solid var(--line);
}

.note {
  margin: 0;
  padding: 0.75rem 0.9rem;
  background: var(--cream);
  border-left: 3px solid var(--sun);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  color: var(--ink-soft);
  font-style: italic;
}
</style>

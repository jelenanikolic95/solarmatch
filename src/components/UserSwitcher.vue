<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'
import { useSessionStore } from '@/stores/session'

const session = useSessionStore()
const router = useRouter()

const homeowners = computed(() => session.users.filter((u) => u.role === 'homeowner'))
const installers = computed(() => session.users.filter((u) => u.role === 'installer'))

function onChange(event: Event) {
  const value = (event.target as HTMLSelectElement).value
  session.select(value ? Number(value) : null)
  router.push({ name: 'home' })
}
</script>

<template>
  <label class="switcher" title="Demo sign-in — real login comes later">
    <span class="tag">Demo</span>
    <select :value="session.userId ?? ''" aria-label="Sign in as demo user" @change="onChange">
      <option value="">Choose a user…</option>
      <optgroup label="Homeowners">
        <option v-for="u in homeowners" :key="u.id" :value="u.id">{{ u.name }}</option>
      </optgroup>
      <optgroup label="Installers">
        <option v-for="u in installers" :key="u.id" :value="u.id">{{ u.name }}</option>
      </optgroup>
    </select>
  </label>
</template>

<style scoped>
.switcher {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  background: rgb(255 255 255 / 8%);
  border: 1px solid rgb(255 255 255 / 14%);
  border-radius: 999px;
  padding: 0.3rem 0.4rem 0.3rem 0.35rem;
}

.tag {
  background: var(--sun);
  color: var(--night);
  font-size: 0.68rem;
  font-weight: 800;
  letter-spacing: 0.06em;
  text-transform: uppercase;
  padding: 0.15rem 0.5rem;
  border-radius: 999px;
}

select {
  appearance: none;
  background: transparent
    url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='10' height='6'%3E%3Cpath d='M1 1l4 4 4-4' stroke='%23fff' stroke-width='1.6' fill='none'/%3E%3C/svg%3E")
    no-repeat right 0.5rem center;
  border: 0;
  color: #fff;
  font: inherit;
  font-weight: 600;
  font-size: 0.9rem;
  padding: 0.15rem 1.6rem 0.15rem 0.2rem;
  cursor: pointer;
  max-width: 13rem;
}

select option,
select optgroup {
  color: var(--ink);
}
</style>

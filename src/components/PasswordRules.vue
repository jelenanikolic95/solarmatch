<script setup lang="ts">
import { computed } from 'vue'
import { passwordRules } from '@/lib/password'

const props = defineProps<{ password: string }>()

const rules = computed(() => passwordRules(props.password))
</script>

<template>
  <ul class="rules" aria-label="Password requirements">
    <li v-for="rule in rules" :key="rule.label" :class="{ ok: rule.ok }">
      <span class="mark" aria-hidden="true">{{ rule.ok ? '✓' : '○' }}</span>
      {{ rule.label }}
      <span class="sr-only">{{ rule.ok ? '(done)' : '(missing)' }}</span>
    </li>
  </ul>
</template>

<style scoped>
.rules {
  list-style: none;
  margin: 0.5rem 0 0;
  padding: 0;
  display: flex;
  flex-wrap: wrap;
  gap: 0.35rem 1rem;
  font-size: 0.85rem;
  color: var(--ink-faint);
}

.rules li {
  display: inline-flex;
  align-items: center;
  gap: 0.35rem;
  transition: color 0.15s;
}

.rules li.ok {
  color: var(--leaf);
  font-weight: 600;
}

.mark {
  width: 1em;
  text-align: center;
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  overflow: hidden;
  clip: rect(0 0 0 0);
}
</style>

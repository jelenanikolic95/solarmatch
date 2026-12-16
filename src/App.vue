<script setup lang="ts">
import { RouterView } from 'vue-router'
import AppHeader from '@/components/AppHeader.vue'
import { useSessionStore } from '@/stores/session'

const session = useSessionStore()
</script>

<template>
  <AppHeader />
  <div v-if="session.error" class="container" style="padding-top: 1.5rem">
    <p class="alert alert-error" role="alert">
      {{ session.error }} Start it with <code>uv run uvicorn app.main:app --reload</code> and
      refresh.
    </p>
  </div>
  <RouterView />
  <footer class="footer">
    <div class="container">SolarMatch · Compare solar quotes, side by side.</div>
  </footer>
</template>

<style scoped>
.footer {
  border-top: 1px solid var(--line);
  color: var(--ink-faint);
  font-size: 0.85rem;
  padding-block: 1.5rem;
}
</style>

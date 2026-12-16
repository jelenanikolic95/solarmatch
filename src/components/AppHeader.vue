<script setup lang="ts">
import { RouterLink } from 'vue-router'
import { useSessionStore } from '@/stores/session'
import SunLogo from './SunLogo.vue'
import UserSwitcher from './UserSwitcher.vue'

const session = useSessionStore()
</script>

<template>
  <header class="app-header">
    <div class="container bar">
      <RouterLink to="/" class="brand">
        <SunLogo />
        <span>Solar<strong>Match</strong></span>
      </RouterLink>

      <nav aria-label="Main">
        <template v-if="session.isHomeowner">
          <RouterLink :to="{ name: 'my-houses' }">My homes</RouterLink>
          <RouterLink :to="{ name: 'new-house' }">Add a home</RouterLink>
        </template>
        <template v-else-if="session.isInstaller">
          <RouterLink :to="{ name: 'browse' }">Open projects</RouterLink>
          <RouterLink :to="{ name: 'my-quotes' }">My quotes</RouterLink>
        </template>
      </nav>

      <UserSwitcher />
    </div>
  </header>
</template>

<style scoped>
.app-header {
  background: var(--night);
  color: #fff;
  position: sticky;
  top: 0;
  z-index: 10;
  box-shadow: 0 1px 0 rgb(255 255 255 / 6%);
}

.bar {
  display: flex;
  align-items: center;
  gap: 1.5rem;
  min-height: 64px;
  flex-wrap: wrap;
  padding-block: 0.5rem;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 0.55rem;
  color: #fff;
  text-decoration: none;
  font-family: var(--font-display);
  font-size: 1.2rem;
  letter-spacing: -0.01em;
}

.brand strong {
  color: var(--sun);
}

nav {
  display: flex;
  gap: 0.25rem;
  margin-right: auto;
}

nav a {
  color: rgb(255 255 255 / 75%);
  text-decoration: none;
  font-weight: 600;
  font-size: 0.95rem;
  padding: 0.45rem 0.85rem;
  border-radius: 999px;
  transition:
    color 0.15s,
    background 0.15s;
}

nav a:hover {
  color: #fff;
  background: rgb(255 255 255 / 8%);
}

nav a.router-link-exact-active {
  color: var(--night);
  background: var(--sun);
}
</style>

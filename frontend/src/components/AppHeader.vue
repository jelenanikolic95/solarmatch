<script setup lang="ts">
import { ref } from 'vue'
import { RouterLink, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import SunLogo from './SunLogo.vue'

const auth = useAuthStore()
const router = useRouter()
const loggingOut = ref(false)

async function logout() {
  loggingOut.value = true
  try {
    await auth.logout()
  } finally {
    loggingOut.value = false
    router.push({ name: 'home' })
  }
}
</script>

<template>
  <header class="app-header">
    <div class="container bar">
      <RouterLink to="/" class="brand">
        <SunLogo />
        <span>Solar<strong>Match</strong></span>
      </RouterLink>

      <nav aria-label="Main">
        <template v-if="auth.isHomeowner">
          <RouterLink :to="{ name: 'my-houses' }">My homes</RouterLink>
          <RouterLink :to="{ name: 'new-house' }">Add a home</RouterLink>
        </template>
        <template v-else-if="auth.isInstaller">
          <RouterLink :to="{ name: 'browse' }">Open projects</RouterLink>
          <RouterLink :to="{ name: 'my-quotes' }">My quotes</RouterLink>
        </template>
      </nav>

      <div v-if="auth.user" class="account">
        <span class="who">
          <strong>{{ auth.user.name }}</strong>
          <small>{{ auth.user.role === 'homeowner' ? 'Homeowner' : 'Installer' }}</small>
        </span>
        <button type="button" class="btn btn-sm btn-header" :disabled="loggingOut" @click="logout">
          {{ loggingOut ? 'Logging out…' : 'Log out' }}
        </button>
      </div>
      <div v-else class="account">
        <RouterLink :to="{ name: 'login' }" class="btn btn-sm btn-header">Log in</RouterLink>
        <RouterLink :to="{ name: 'register' }" class="btn btn-sm btn-sun">Sign up</RouterLink>
      </div>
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

.account {
  display: flex;
  align-items: center;
  gap: 0.75rem;
}

.who {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  line-height: 1.2;
  font-size: 0.9rem;
}

.who small {
  color: rgb(255 255 255 / 60%);
  font-size: 0.78rem;
}

.btn-header {
  background: transparent;
  color: #fff;
  border: 1.5px solid rgb(255 255 255 / 25%);
}

.btn-header:hover:not(:disabled) {
  background: rgb(255 255 255 / 10%);
}
</style>

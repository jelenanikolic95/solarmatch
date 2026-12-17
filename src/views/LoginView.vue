<script setup lang="ts">
import { reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import SunLogo from '@/components/SunLogo.vue'
import { landingFor } from '@/router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const form = reactive({ email: '', password: '' })
const errors = ref<Record<string, string>>({})
const formError = ref<string | null>(null)
const saving = ref(false)
const showPassword = ref(false)

async function submit() {
  errors.value = {}
  formError.value = null
  saving.value = true
  try {
    await auth.login(form)
    router.replace(landingFor(auth.user!.role, route.query.redirect))
  } catch (e) {
    if (e instanceof ApiError) {
      errors.value = e.fieldErrors
      formError.value = Object.keys(e.fieldErrors).length
        ? 'Please fill in both fields.'
        : e.message
    } else {
      formError.value = String(e)
    }
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <main class="container page auth-page">
    <form class="card card-pad auth-card" novalidate @submit.prevent="submit">
      <SunLogo class="logo" />
      <h1>Welcome back</h1>
      <p class="muted sub">Log in to see your homes, projects and quotes.</p>

      <p v-if="route.query.expired" class="alert alert-info" role="status">
        Your session ended. Please log in again.
      </p>

      <div class="field">
        <label for="email">Email</label>
        <input
          id="email"
          v-model="form.email"
          class="input"
          type="email"
          autocomplete="email"
          inputmode="email"
          autofocus
          :aria-invalid="!!errors.email"
        />
        <span v-if="errors.email" class="error">{{ errors.email }}</span>
      </div>

      <div class="field">
        <label for="password">Password</label>
        <div class="password">
          <input
            id="password"
            v-model="form.password"
            class="input"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="current-password"
            :aria-invalid="!!errors.password"
          />
          <button
            type="button"
            class="toggle"
            :aria-pressed="showPassword"
            @click="showPassword = !showPassword"
          >
            {{ showPassword ? 'Hide' : 'Show' }}
          </button>
        </div>
        <span v-if="errors.password" class="error">{{ errors.password }}</span>
      </div>

      <p v-if="formError" class="alert alert-error" role="alert">{{ formError }}</p>

      <button type="submit" class="btn btn-sun submit" :disabled="saving">
        {{ saving ? 'Logging in…' : 'Log in' }}
      </button>

      <p class="switch muted">
        New to SolarMatch?
        <RouterLink :to="{ name: 'register', query: route.query.redirect ? { redirect: route.query.redirect } : {} }">
          Create an account
        </RouterLink>
      </p>
    </form>
  </main>
</template>

<style scoped>
.auth-page {
  display: flex;
  justify-content: center;
}

.auth-card {
  width: min(440px, 100%);
  display: flex;
  flex-direction: column;
  gap: 1.1rem;
}

.logo {
  width: 40px;
  height: 40px;
}

h1 {
  font-size: 1.7rem;
}

.sub {
  margin: -0.6rem 0 0.2rem;
}

.alert {
  margin: 0;
}

.password {
  position: relative;
}

.password .input {
  padding-right: 4.5rem;
}

.toggle {
  position: absolute;
  right: 0.4rem;
  top: 50%;
  transform: translateY(-50%);
  border: 0;
  background: transparent;
  color: var(--ink-soft);
  font: inherit;
  font-size: 0.85rem;
  font-weight: 650;
  padding: 0.35rem 0.6rem;
  border-radius: var(--radius-sm);
  cursor: pointer;
}

.toggle:hover {
  background: var(--sand);
}

.submit {
  justify-content: center;
  margin-top: 0.3rem;
}

.switch {
  margin: 0;
  text-align: center;
  font-size: 0.92rem;
}

.switch a {
  font-weight: 650;
}
</style>

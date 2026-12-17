<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import HouseIcon from '@/components/HouseIcon.vue'
import PasswordRules from '@/components/PasswordRules.vue'
import SunLogo from '@/components/SunLogo.vue'
import { landingFor } from '@/router'
import { useAuthStore } from '@/stores/auth'
import type { RegisterIn } from '@/types/api'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const form = reactive<RegisterIn>({ name: '', email: '', password: '', role: '' })
const errors = ref<Record<string, string>>({})
const formError = ref<string | null>(null)
const emailTaken = ref(false)
const saving = ref(false)
const showPassword = ref(false)

const nameLabel = computed(() => (form.role === 'installer' ? 'Company name' : 'Your name'))

async function submit() {
  errors.value = {}
  formError.value = null
  emailTaken.value = false
  saving.value = true
  try {
    await auth.register(form)
    router.replace(landingFor(auth.user!.role, route.query.redirect))
  } catch (e) {
    if (e instanceof ApiError) {
      if (e.code === 'email_taken') {
        emailTaken.value = true
        errors.value = { email: e.message }
      } else {
        errors.value = e.fieldErrors
        formError.value = Object.keys(e.fieldErrors).length
          ? 'Please fix the highlighted fields.'
          : e.message
      }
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
      <h1>Create your account</h1>
      <p class="muted sub">Free for homeowners and installers.</p>

      <fieldset class="field">
        <legend>I'm a…</legend>
        <div class="roles">
          <label class="role">
            <input v-model="form.role" type="radio" name="role" value="homeowner" />
            <HouseIcon roof="asphalt_shingle" :size="48" />
            <span>
              <strong>Homeowner</strong>
              <small>Get quotes for my home</small>
            </span>
          </label>
          <label class="role">
            <input v-model="form.role" type="radio" name="role" value="installer" />
            <HouseIcon roof="flat" :size="48" />
            <span>
              <strong>Installer</strong>
              <small>Send quotes to homeowners</small>
            </span>
          </label>
        </div>
        <span v-if="errors.role" class="error">Please choose one.</span>
      </fieldset>

      <div class="field">
        <label for="name">{{ nameLabel }}</label>
        <input
          id="name"
          v-model="form.name"
          class="input"
          :autocomplete="form.role === 'installer' ? 'organization' : 'name'"
          :aria-invalid="!!errors.name"
        />
        <span v-if="errors.name" class="error">{{ errors.name }}</span>
      </div>

      <div class="field">
        <label for="email">Email</label>
        <input
          id="email"
          v-model="form.email"
          class="input"
          type="email"
          autocomplete="email"
          inputmode="email"
          :aria-invalid="!!errors.email"
        />
        <span v-if="errors.email" class="error">
          {{ errors.email }}
          <RouterLink v-if="emailTaken" :to="{ name: 'login' }">Log in instead</RouterLink>
        </span>
      </div>

      <div class="field">
        <label for="password">Password</label>
        <div class="password">
          <input
            id="password"
            v-model="form.password"
            class="input"
            :type="showPassword ? 'text' : 'password'"
            autocomplete="new-password"
            aria-describedby="password-rules"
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
        <PasswordRules id="password-rules" :password="form.password" />
        <span v-if="errors.password" class="error">{{ errors.password }}</span>
      </div>

      <p v-if="formError" class="alert alert-error" role="alert">{{ formError }}</p>

      <button type="submit" class="btn btn-sun submit" :disabled="saving">
        {{ saving ? 'Creating account…' : 'Create account' }}
      </button>

      <p class="switch muted">
        Already have an account?
        <RouterLink :to="{ name: 'login', query: route.query.redirect ? { redirect: route.query.redirect } : {} }">
          Log in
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
  width: min(480px, 100%);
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

fieldset {
  border: 0;
  margin: 0;
  padding: 0;
}

legend {
  font-weight: 650;
  margin-bottom: 0.45rem;
}

.roles {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 0.75rem;
}

@media (max-width: 420px) {
  .roles {
    grid-template-columns: 1fr;
  }
}

.role {
  position: relative;
  display: flex;
  align-items: center;
  gap: 0.6rem;
  padding: 0.7rem 0.8rem;
  border: 1.5px solid var(--line);
  border-radius: var(--radius-sm);
  background: #fff;
  cursor: pointer;
  transition:
    border-color 0.15s,
    background 0.15s;
}

.role input {
  position: absolute;
  opacity: 0;
}

.role:hover {
  background: var(--cream);
}

.role:has(input:checked) {
  border-color: var(--sun-deep);
  background: #fff6e2;
  box-shadow: 0 0 0 3px rgb(255 183 3 / 22%);
}

.role:has(input:focus-visible) {
  outline: 3px solid var(--sun);
  outline-offset: 2px;
}

.role span {
  display: flex;
  flex-direction: column;
  line-height: 1.3;
}

.role small {
  color: var(--ink-soft);
  font-size: 0.82rem;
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

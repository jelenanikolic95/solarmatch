<script setup lang="ts">
import { computed, reactive, ref } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import AuthCard from '@/components/AuthCard.vue'
import HouseIcon from '@/components/HouseIcon.vue'
import PasswordInput from '@/components/PasswordInput.vue'
import PasswordRules from '@/components/PasswordRules.vue'
import { useFormSubmit } from '@/composables/useFormSubmit'
import { landingFor } from '@/router'
import { useAuthStore } from '@/stores/auth'
import type { RegisterFormData } from '@/types/api'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const form = reactive<RegisterFormData>({ name: '', email: '', password: '', role: '' })
const { errors, formError, saving, submit } = useFormSubmit()
const emailTaken = ref(false)

const nameLabel = computed(() => (form.role === 'installer' ? 'Company name' : 'Your name'))

async function register() {
  emailTaken.value = false
  const user = await submit(
    () => auth.register(form),
    (e) => {
      if (e.code !== 'email_taken') return
      emailTaken.value = true
      errors.value = { email: e.message }
      formError.value = null
    },
  )
  if (user) router.replace(landingFor(user.role, route.query.redirect))
}
</script>

<template>
  <AuthCard
    title="Create your account"
    subtitle="Free for homeowners and installers."
    submit-label="Create account"
    busy-label="Creating account…"
    width="480px"
    :busy="saving"
    :form-error="formError"
    @submit="register"
  >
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
      <PasswordInput
        id="password"
        v-model="form.password"
        autocomplete="new-password"
        aria-describedby="password-rules"
        :aria-invalid="!!errors.password"
      />
      <PasswordRules id="password-rules" :password="form.password" />
      <span v-if="errors.password" class="error">{{ errors.password }}</span>
    </div>

    <template #footer>
      Already have an account?
      <RouterLink
        :to="{
          name: 'login',
          query: route.query.redirect ? { redirect: route.query.redirect } : {},
        }"
      >
        Log in
      </RouterLink>
    </template>
  </AuthCard>
</template>

<style scoped>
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
</style>

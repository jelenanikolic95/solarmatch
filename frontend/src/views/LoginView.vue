<script setup lang="ts">
import { reactive } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import AuthCard from '@/components/AuthCard.vue'
import PasswordInput from '@/components/PasswordInput.vue'
import { useFormSubmit } from '@/composables/useFormSubmit'
import { landingFor } from '@/router'
import { useAuthStore } from '@/stores/auth'

const auth = useAuthStore()
const route = useRoute()
const router = useRouter()

const form = reactive({ email: '', password: '' })
const { errors, formError, saving, submit } = useFormSubmit('Please fill in both fields.')

async function login() {
  const user = await submit(() => auth.login(form))
  if (user) router.replace(landingFor(user.role, route.query.redirect))
}
</script>

<template>
  <AuthCard
    title="Welcome back"
    subtitle="Log in to see your homes, projects and quotes."
    submit-label="Log in"
    busy-label="Logging in…"
    :busy="saving"
    :form-error="formError"
    @submit="login"
  >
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
      <PasswordInput
        id="password"
        v-model="form.password"
        autocomplete="current-password"
        :aria-invalid="!!errors.password"
      />
      <span v-if="errors.password" class="error">{{ errors.password }}</span>
    </div>

    <template #footer>
      New to SolarMatch?
      <RouterLink
        :to="{
          name: 'register',
          query: route.query.redirect ? { redirect: route.query.redirect } : {},
        }"
      >
        Create an account
      </RouterLink>
    </template>
  </AuthCard>
</template>

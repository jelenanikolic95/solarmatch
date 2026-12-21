<script setup lang="ts">
import SunLogo from '@/components/SunLogo.vue'

withDefaults(
  defineProps<{
    title: string
    subtitle: string
    submitLabel: string
    busyLabel: string
    busy: boolean
    formError: string | null
    width?: string
  }>(),
  { width: '440px' },
)
const emit = defineEmits<{ submit: [] }>()
</script>

<template>
  <main class="container page auth-page">
    <form
      class="card card-pad auth-card"
      :style="{ width: `min(${width}, 100%)` }"
      novalidate
      @submit.prevent="emit('submit')"
    >
      <SunLogo class="logo" />
      <h1>{{ title }}</h1>
      <p class="muted sub">{{ subtitle }}</p>

      <slot />

      <p v-if="formError" class="alert alert-error" role="alert">{{ formError }}</p>

      <button type="submit" class="btn btn-sun submit" :disabled="busy">
        {{ busy ? busyLabel : submitLabel }}
      </button>

      <p class="switch muted">
        <slot name="footer" />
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

.alert,
:slotted(.alert) {
  margin: 0;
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

.switch :slotted(a) {
  font-weight: 650;
}
</style>

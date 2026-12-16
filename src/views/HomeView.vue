<script setup lang="ts">
import { onMounted } from 'vue'
import { useHealthStore } from '@/stores/health'

const health = useHealthStore()

onMounted(() => health.check())
</script>

<template>
  <main>
    <h1>SolarMatch</h1>

    <section>
      <h2>Backend status</h2>
      <p v-if="health.loading">Provera…</p>
      <p v-else-if="health.error">Backend nije dostupan: {{ health.error }}</p>
      <pre v-else-if="health.status">{{ health.status }}</pre>
      <button :disabled="health.loading" @click="health.check()">Proveri ponovo</button>
    </section>
  </main>
</template>

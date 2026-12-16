<script setup lang="ts">
import HouseIcon from './HouseIcon.vue'

defineProps<{ title: string; text?: string }>()
</script>

<template>
  <div class="empty card">
    <HouseIcon roof="asphalt_shingle" :size="96" />
    <h2>{{ title }}</h2>
    <p v-if="text" class="muted">{{ text }}</p>
    <slot />
  </div>
</template>

<style scoped>
.empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  text-align: center;
  gap: 0.6rem;
  padding: 3rem 1.5rem;
  border-style: dashed;
  box-shadow: none;
  background: rgb(255 255 255 / 60%);
}

.empty h2 {
  font-size: 1.25rem;
}

.empty p {
  margin: 0 0 0.5rem;
  max-width: 44ch;
}
</style>

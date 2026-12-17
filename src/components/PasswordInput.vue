<script setup lang="ts">
import { ref } from 'vue'

defineOptions({ inheritAttrs: false })

const password = defineModel<string>({ required: true })
const visible = ref(false)
</script>

<template>
  <div class="password">
    <input v-bind="$attrs" v-model="password" class="input" :type="visible ? 'text' : 'password'" />
    <button type="button" class="toggle" :aria-pressed="visible" @click="visible = !visible">
      {{ visible ? 'Hide' : 'Show' }}
    </button>
  </div>
</template>

<style scoped>
.password {
  position: relative;
}

.input {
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
</style>

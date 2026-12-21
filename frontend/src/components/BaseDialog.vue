<script setup lang="ts">
import { useId, useTemplateRef } from 'vue'

defineProps<{ title: string }>()
const emit = defineEmits<{ submit: []; close: [] }>()

const dialog = useTemplateRef<HTMLDialogElement>('dialog')
const titleId = useId()

defineExpose({
  open: () => dialog.value?.showModal(),
  close: () => dialog.value?.close(),
})
</script>

<template>
  <dialog ref="dialog" class="dialog" :aria-labelledby="titleId" @close="emit('close')">
    <form method="dialog" @submit.prevent="emit('submit')">
      <h2 :id="titleId">{{ title }}</h2>
      <slot />
      <div class="dialog-actions">
        <slot name="actions" />
      </div>
    </form>
  </dialog>
</template>

<style scoped>
.dialog {
  width: min(460px, 100% - 2rem);
  border: 0;
  border-radius: var(--radius);
  padding: 1.6rem 1.6rem 1.4rem;
  box-shadow: var(--shadow-lift);
  color: var(--ink);
}

.dialog::backdrop {
  background: rgb(19 32 58 / 55%);
  backdrop-filter: blur(2px);
}

h2 {
  font-size: 1.35rem;
}

:slotted(.summary) {
  margin: 0.9rem 0;
  padding: 0.85rem 1rem;
  background: var(--cream);
  border-radius: var(--radius-sm);
  line-height: 1.6;
}

:slotted(.small) {
  font-size: 0.85rem;
  margin: 0.75rem 0 0;
}

:slotted(.alert) {
  margin: 0.9rem 0 0;
}

.dialog-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.25rem;
}

@media (max-width: 480px) {
  .dialog-actions :slotted(.btn) {
    flex: 1 1 auto;
  }
}
</style>

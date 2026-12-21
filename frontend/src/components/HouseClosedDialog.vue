<script setup lang="ts">
import { useTemplateRef } from 'vue'
import BaseDialog from '@/components/BaseDialog.vue'

const emit = defineEmits<{ ok: [] }>()

const dialog = useTemplateRef('dialog')

defineExpose({ open: () => dialog.value?.open() })
</script>

<template>
  <BaseDialog
    ref="dialog"
    title="This house is no longer available"
    @submit="dialog?.close()"
    @close="emit('ok')"
  >
    <p class="muted">
      The homeowner has accepted another quote, so this project no longer takes new quotes. Your
      quote was not sent.
    </p>

    <template #actions>
      <button type="submit" class="btn btn-sun">OK</button>
    </template>
  </BaseDialog>
</template>

<style scoped>
p.muted {
  margin: 0;
}
</style>

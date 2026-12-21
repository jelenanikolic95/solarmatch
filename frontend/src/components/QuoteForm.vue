<script setup lang="ts">
import { nextTick, reactive, useTemplateRef, watch } from 'vue'
import { submitQuote, updateQuote } from '@/api/endpoints'
import { useFormSubmit } from '@/composables/useFormSubmit'
import type { Quote, QuoteFormData } from '@/types/api'

const props = defineProps<{ houseId: number; editing: Quote | null; success: string | null }>()
const emit = defineEmits<{
  saved: [quote: Quote, wasEdit: boolean]
  cancel: []
  conflict: [message: string]
}>()

const emptyForm = (): QuoteFormData => ({
  system_size_kw: '',
  total_price: '',
  panel_manufacturer: '',
  panel_count: null,
  warranty_years: null,
  annual_production_kwh: null,
  message: '',
})
const form = reactive<QuoteFormData>(emptyForm())
const { errors, formError, saving, submit, reset } = useFormSubmit()
const formEl = useTemplateRef('formEl')

const trimZeros = (value: string) => value.replace(/\.0+$|(\.\d*?)0+$/, '$1')

watch(
  () => props.editing,
  async (q) => {
    reset()
    if (!q) {
      Object.assign(form, emptyForm())
      return
    }
    Object.assign(form, {
      system_size_kw: trimZeros(q.system_size_kw),
      total_price: trimZeros(q.total_price),
      panel_manufacturer: q.panel_manufacturer,
      panel_count: q.panel_count,
      warranty_years: q.warranty_years,
      annual_production_kwh: q.annual_production_kwh,
      message: q.message ?? '',
    })
    await nextTick()
    formEl.value?.scrollIntoView({ behavior: 'smooth', block: 'start' })
    formEl.value?.querySelector('input')?.focus({ preventScroll: true })
  },
  { immediate: true },
)

async function save() {
  const editing = props.editing
  const quote = await submit(
    () => (editing ? updateQuote(editing.id, form) : submitQuote(props.houseId, form)),
    (e) => {
      if (e.status === 409) emit('conflict', e.message)
    },
  )
  if (!quote) return
  if (!editing) Object.assign(form, emptyForm())
  emit('saved', quote, !!editing)
}
</script>

<template>
  <form
    ref="formEl"
    class="card card-pad"
    :class="{ editing: editing !== null }"
    novalidate
    @submit.prevent="save"
  >
    <template v-if="editing !== null">
      <h2>Edit quote</h2>
      <p class="muted sub">
        You can change a quote until the homeowner decides. They'll see the new values right away.
      </p>
    </template>
    <template v-else>
      <h2>Send a quote</h2>
      <p class="muted sub">
        Want to offer alternatives? Send another quote with a different system after this one.
      </p>
    </template>

    <div class="form-grid">
      <div class="field">
        <label for="size">System size</label>
        <div class="affix suffix">
          <input
            id="size"
            v-model="form.system_size_kw"
            class="input"
            inputmode="decimal"
            placeholder="7.5"
            :aria-invalid="!!errors.system_size_kw"
          />
          <span>kW</span>
        </div>
        <span v-if="errors.system_size_kw" class="error">{{ errors.system_size_kw }}</span>
      </div>

      <div class="field">
        <label for="price">Total price</label>
        <div class="affix">
          <span>$</span>
          <input
            id="price"
            v-model="form.total_price"
            class="input"
            inputmode="decimal"
            placeholder="21000"
            :aria-invalid="!!errors.total_price"
          />
        </div>
        <span v-if="errors.total_price" class="error">{{ errors.total_price }}</span>
      </div>

      <div class="field">
        <label for="maker">Panel manufacturer</label>
        <input
          id="maker"
          v-model="form.panel_manufacturer"
          class="input"
          placeholder="REC, Qcells, SunPower…"
          :aria-invalid="!!errors.panel_manufacturer"
        />
        <span v-if="errors.panel_manufacturer" class="error">{{ errors.panel_manufacturer }}</span>
      </div>

      <div class="field">
        <label for="panels">Number of panels</label>
        <input
          id="panels"
          v-model="form.panel_count"
          type="number"
          min="1"
          step="1"
          class="input"
          placeholder="18"
          :aria-invalid="!!errors.panel_count"
        />
        <span v-if="errors.panel_count" class="error">{{ errors.panel_count }}</span>
      </div>

      <div class="field">
        <label for="warranty">Warranty</label>
        <div class="affix suffix">
          <input
            id="warranty"
            v-model="form.warranty_years"
            type="number"
            min="1"
            step="1"
            class="input"
            placeholder="25"
            :aria-invalid="!!errors.warranty_years"
          />
          <span>years</span>
        </div>
        <span v-if="errors.warranty_years" class="error">{{ errors.warranty_years }}</span>
      </div>

      <div class="field">
        <label for="production">Est. annual production</label>
        <div class="affix suffix">
          <input
            id="production"
            v-model="form.annual_production_kwh"
            type="number"
            min="1"
            step="1"
            class="input"
            placeholder="10500"
            :aria-invalid="!!errors.annual_production_kwh"
          />
          <span>kWh</span>
        </div>
        <span v-if="errors.annual_production_kwh" class="error">{{
          errors.annual_production_kwh
        }}</span>
      </div>

      <div class="field span-2">
        <label for="message">Message <span class="optional">(optional)</span></label>
        <textarea
          id="message"
          v-model="form.message"
          class="input"
          maxlength="2000"
          placeholder="Timeline, financing options, what's included…"
        />
      </div>
    </div>

    <p v-if="formError" class="alert alert-error" role="alert" style="margin-top: 1.25rem">
      {{ formError }}
    </p>
    <p
      v-if="success && !saving && !formError"
      class="alert alert-success"
      role="status"
      style="margin-top: 1.25rem"
    >
      {{ success }}
    </p>

    <div class="form-actions">
      <button
        v-if="editing !== null"
        type="button"
        class="btn btn-ghost"
        :disabled="saving"
        @click="emit('cancel')"
      >
        Cancel
      </button>
      <button type="submit" class="btn btn-sun" :disabled="saving">
        <template v-if="editing !== null">{{ saving ? 'Saving…' : 'Save changes' }}</template>
        <template v-else>{{ saving ? 'Sending…' : 'Send quote' }}</template>
      </button>
    </div>
  </form>
</template>

<style scoped>
h2 {
  font-size: 1.3rem;
}

.sub {
  margin: 0.35rem 0 1.4rem;
}

form {
  scroll-margin-top: 96px;
}

form.editing {
  border-color: var(--sun);
  box-shadow:
    0 0 0 3px rgb(255 183 3 / 25%),
    var(--shadow);
}
</style>

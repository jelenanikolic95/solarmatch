<script setup lang="ts">
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { createHouse } from '@/api/endpoints'
import HouseIcon from '@/components/HouseIcon.vue'
import { ROOF_LABELS } from '@/lib/format'
import { STATE_OPTIONS } from '@/lib/usStates'
import type { HouseCreate, RoofType } from '@/types/api'

const router = useRouter()

const form = reactive<HouseCreate>({
  street_address: '',
  zip_code: '',
  state: '',
  avg_monthly_bill: '',
  roof_type: '',
  note: '',
})
const errors = ref<Record<string, string>>({})
const formError = ref<string | null>(null)
const saving = ref(false)

const roofTypes = Object.keys(ROOF_LABELS) as RoofType[]

async function submit() {
  errors.value = {}
  formError.value = null
  saving.value = true
  try {
    const house = await createHouse(form)
    router.push({ name: 'my-houses', query: { created: house.id } })
  } catch (e) {
    if (e instanceof ApiError) {
      errors.value = e.fieldErrors
      formError.value = Object.keys(e.fieldErrors).length
        ? 'Please fix the highlighted fields.'
        : e.message
    } else {
      formError.value = String(e)
    }
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <main class="container page narrow">
    <div class="page-head">
      <div>
        <p class="eyebrow">Homeowner</p>
        <h1>Add your home</h1>
        <p class="lede">
          Installers will see your ZIP code, state, bill and roof — your street address stays
          private until you accept a quote.
        </p>
      </div>
    </div>

    <form class="card card-pad" novalidate @submit.prevent="submit">
      <div class="form-grid">
        <div class="field span-2">
          <label for="street">Street address</label>
          <input
            id="street"
            v-model="form.street_address"
            class="input"
            autocomplete="street-address"
            placeholder="482 Juniper Lane"
            :aria-invalid="!!errors.street_address"
          />
          <span v-if="errors.street_address" class="error">{{ errors.street_address }}</span>
        </div>

        <div class="field">
          <label for="zip">ZIP code</label>
          <input
            id="zip"
            v-model="form.zip_code"
            class="input"
            inputmode="numeric"
            autocomplete="postal-code"
            maxlength="5"
            placeholder="92101"
            :aria-invalid="!!errors.zip_code"
          />
          <span v-if="errors.zip_code" class="error">{{ errors.zip_code }}</span>
        </div>

        <div class="field">
          <label for="state">State</label>
          <select id="state" v-model="form.state" class="input" :aria-invalid="!!errors.state">
            <option value="" disabled>Select a state</option>
            <option v-for="s in STATE_OPTIONS" :key="s.code" :value="s.code">
              {{ s.name }} ({{ s.code }})
            </option>
          </select>
          <span v-if="errors.state" class="error">{{ errors.state }}</span>
        </div>

        <div class="field span-2">
          <label for="bill">Average monthly electric bill</label>
          <div class="affix" style="max-width: 16rem">
            <span>$</span>
            <input
              id="bill"
              v-model="form.avg_monthly_bill"
              class="input"
              inputmode="decimal"
              placeholder="180.00"
              :aria-invalid="!!errors.avg_monthly_bill"
            />
          </div>
          <span v-if="errors.avg_monthly_bill" class="error">{{ errors.avg_monthly_bill }}</span>
        </div>

        <fieldset class="field span-2 bare">
          <legend class="label">Roof type</legend>
          <div class="roof-options">
            <label v-for="r in roofTypes" :key="r" class="roof-option">
              <input v-model="form.roof_type" type="radio" name="roof" :value="r" />
              <HouseIcon :roof="r" :size="56" />
              {{ ROOF_LABELS[r] }}
            </label>
          </div>
          <span v-if="errors.roof_type" class="error">Please choose a roof type.</span>
        </fieldset>

        <div class="field span-2">
          <label for="note">Note <span class="optional">(optional)</span></label>
          <textarea
            id="note"
            v-model="form.note"
            class="input"
            maxlength="2000"
            placeholder="Anything installers should know — shading, roof age, timeline…"
          />
          <span class="hint"
            >Visible to installers, so please don't include your street address.</span
          >
        </div>
      </div>

      <p v-if="formError" class="alert alert-error" role="alert" style="margin-top: 1.25rem">
        {{ formError }}
      </p>

      <div class="actions">
        <RouterLink :to="{ name: 'my-houses' }" class="btn btn-ghost">Cancel</RouterLink>
        <button type="submit" class="btn btn-sun" :disabled="saving">
          {{ saving ? 'Posting…' : 'Post my home' }}
        </button>
      </div>
    </form>
  </main>
</template>

<style scoped>
.narrow {
  max-width: 760px;
}

.bare {
  border: 0;
  margin: 0;
  padding: 0;
  min-width: 0;
}

.bare legend {
  padding: 0;
  margin-bottom: 0.35rem;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
}
</style>

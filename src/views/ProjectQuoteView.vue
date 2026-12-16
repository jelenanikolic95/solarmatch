<script setup lang="ts">
import { nextTick, onMounted, reactive, ref, useTemplateRef } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { houseForInstaller, myQuotes, submitQuote, updateQuote } from '@/api/endpoints'
import AddressLocked from '@/components/AddressLocked.vue'
import HouseIcon from '@/components/HouseIcon.vue'
import QuoteCard from '@/components/QuoteCard.vue'
import WithdrawQuoteDialog from '@/components/WithdrawQuoteDialog.vue'
import { HOUSE_STATUS_LABELS, ROOF_LABELS, money, relativeDate } from '@/lib/format'
import { US_STATES } from '@/lib/usStates'
import type { PublicHouse, Quote, QuoteCreate } from '@/types/api'

const props = defineProps<{ id: number }>()
const route = useRoute()
const router = useRouter()

const house = ref<PublicHouse | null>(null)
const quotes = ref<Quote[]>([])
const loadError = ref<string | null>(null)

const emptyForm = (): QuoteCreate => ({
  system_size_kw: '',
  total_price: '',
  panel_manufacturer: '',
  panel_count: null,
  warranty_years: null,
  annual_production_kwh: null,
  message: '',
})
const form = reactive<QuoteCreate>(emptyForm())
const errors = ref<Record<string, string>>({})
const formError = ref<string | null>(null)
const saving = ref(false)
const lastQuoteId = ref<number | null>(null)
const success = ref<string | null>(null)
const listNotice = ref<string | null>(null)

const editingId = ref<number | null>(null)
const formEl = useTemplateRef<HTMLFormElement>('formEl')

async function load() {
  const [h, q] = await Promise.all([houseForInstaller(props.id), myQuotes(props.id)])
  house.value = h
  quotes.value = q
}

const trimZeros = (value: string) => value.replace(/\.0+$|(\.\d*?)0+$/, '$1')

async function startEdit(q: Quote) {
  editingId.value = q.id
  errors.value = {}
  formError.value = null
  success.value = null
  listNotice.value = null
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
  formEl.value?.querySelector<HTMLInputElement>('input')?.focus({ preventScroll: true })
}

function cancelEdit() {
  editingId.value = null
  errors.value = {}
  formError.value = null
  Object.assign(form, emptyForm())
  if (route.query.edit) router.replace({ query: {} })
}

function replaceQuote(updated: Quote) {
  quotes.value = quotes.value.map((q) => (q.id === updated.id ? updated : q))
}

const withdrawDialog = useTemplateRef<InstanceType<typeof WithdrawQuoteDialog>>('withdrawDialog')

function onWithdrawn(updated: Quote) {
  replaceQuote(updated)
  if (editingId.value === updated.id) cancelEdit()
  lastQuoteId.value = null
  success.value = null
  listNotice.value = 'Quote withdrawn. The homeowner no longer sees it.'
}

async function reloadAfterConflict() {
  if (editingId.value !== null) cancelEdit()
  await load()
}

onMounted(async () => {
  try {
    await load()
    const editId = Number(route.query.edit)
    const toEdit = quotes.value.find((q) => q.id === editId && q.status === 'pending')
    if (toEdit) await startEdit(toEdit)
  } catch (e) {
    loadError.value =
      e instanceof ApiError && e.status === 404
        ? 'This project is no longer available.'
        : e instanceof Error
          ? e.message
          : String(e)
  }
})

async function submit() {
  errors.value = {}
  formError.value = null
  lastQuoteId.value = null
  success.value = null
  listNotice.value = null
  saving.value = true
  try {
    if (editingId.value !== null) {
      const quote = await updateQuote(editingId.value, form)
      replaceQuote(quote)
      cancelEdit()
      lastQuoteId.value = quote.id
      success.value = 'Changes saved. The homeowner now sees the updated quote.'
    } else {
      const quote = await submitQuote(props.id, form)
      quotes.value = [quote, ...quotes.value]
      lastQuoteId.value = quote.id
      Object.assign(form, emptyForm())
      success.value = "Quote sent! You'll see its status under My quotes."
    }
  } catch (e) {
    if (e instanceof ApiError) {
      errors.value = e.fieldErrors
      formError.value = Object.keys(e.fieldErrors).length
        ? 'Please fix the highlighted fields.'
        : e.message
      if (e.status === 409) {
        listNotice.value = e.message
        await reloadAfterConflict()
      }
    } else {
      formError.value = String(e)
    }
  } finally {
    saving.value = false
  }
}
</script>

<template>
  <main class="container page">
    <RouterLink :to="{ name: 'browse' }" class="back">← Open projects</RouterLink>

    <p v-if="loadError" class="alert alert-error" role="alert">{{ loadError }}</p>

    <div v-else-if="!house" class="layout">
      <div class="skeleton" style="height: 320px" />
      <div class="skeleton" style="height: 520px" />
    </div>

    <div v-else class="layout">
      <aside class="card card-pad project">
        <HouseIcon :roof="house.roof_type" :size="96" />
        <div>
          <p class="eyebrow">Project #{{ house.id }}</p>
          <h1>{{ US_STATES[house.state] ?? house.state }} · {{ house.zip_code }}</h1>
        </div>
        <span class="badge" :class="`badge-${house.status}`">{{
          HOUSE_STATUS_LABELS[house.status]
        }}</span>

        <p v-if="house.street_address" class="address">📍 {{ house.street_address }}</p>
        <AddressLocked v-else />

        <dl class="facts">
          <div class="stat">
            <dt>Avg. monthly bill</dt>
            <dd>{{ money(house.avg_monthly_bill) }}</dd>
          </div>
          <div class="stat">
            <dt>Roof type</dt>
            <dd>{{ ROOF_LABELS[house.roof_type] }}</dd>
          </div>
          <div class="stat">
            <dt>Posted</dt>
            <dd>{{ relativeDate(house.created_at) }}</dd>
          </div>
        </dl>
        <blockquote v-if="house.note" class="note">{{ house.note }}</blockquote>
      </aside>

      <section>
        <form
          v-if="house.status === 'open'"
          ref="formEl"
          class="card card-pad"
          :class="{ editing: editingId !== null }"
          novalidate
          @submit.prevent="submit"
        >
          <template v-if="editingId !== null">
            <h2>Edit quote</h2>
            <p class="muted sub">
              You can change a quote until the homeowner decides. They'll see the new values right
              away.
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
              <span v-if="errors.panel_manufacturer" class="error">{{
                errors.panel_manufacturer
              }}</span>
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
          <p v-if="success" class="alert alert-success" role="status" style="margin-top: 1.25rem">
            {{ success }}
          </p>

          <div class="actions">
            <button
              v-if="editingId !== null"
              type="button"
              class="btn btn-ghost"
              :disabled="saving"
              @click="cancelEdit"
            >
              Cancel
            </button>
            <button type="submit" class="btn btn-sun" :disabled="saving">
              <template v-if="editingId !== null">{{
                saving ? 'Saving…' : 'Save changes'
              }}</template>
              <template v-else>{{ saving ? 'Sending…' : 'Send quote' }}</template>
            </button>
          </div>
        </form>

        <div v-else class="card card-pad closed">
          <h2>This project is closed</h2>
          <p class="muted">The homeowner has accepted a quote, so it no longer takes new ones.</p>
        </div>

        <div v-if="quotes.length" class="mine">
          <h2>Your quotes on this project</h2>
          <p v-if="listNotice" class="alert alert-info" role="status">{{ listNotice }}</p>
          <QuoteCard
            v-for="q in quotes"
            :key="q.id"
            :quote="q"
            :highlight="q.id === lastQuoteId || q.id === editingId"
          >
            <template v-if="q.status === 'pending'" #actions>
              <button
                type="button"
                class="btn btn-ghost btn-sm"
                :disabled="editingId === q.id"
                @click="startEdit(q)"
              >
                {{ editingId === q.id ? 'Editing…' : 'Edit' }}
              </button>
              <button
                type="button"
                class="btn btn-quiet-danger btn-sm"
                @click="withdrawDialog?.open(q)"
              >
                Withdraw
              </button>
            </template>
          </QuoteCard>
        </div>
      </section>
    </div>

    <WithdrawQuoteDialog
      ref="withdrawDialog"
      @withdrawn="onWithdrawn"
      @stale="reloadAfterConflict"
    />
  </main>
</template>

<style scoped>
.back {
  display: inline-block;
  margin-bottom: 1.25rem;
  color: var(--ink-soft);
  text-decoration: none;
  font-weight: 600;
}

.back:hover {
  color: var(--sun-deep);
}

.layout {
  display: grid;
  grid-template-columns: 340px minmax(0, 1fr);
  gap: 1.5rem;
  align-items: start;
}

@media (max-width: 900px) {
  .layout {
    grid-template-columns: 1fr;
  }
}

.project {
  display: flex;
  flex-direction: column;
  gap: 0.85rem;
  position: sticky;
  top: 88px;
  background:
    radial-gradient(400px 200px at 100% 0%, rgb(255 183 3 / 16%), transparent 70%), var(--card);
}

@media (max-width: 900px) {
  .project {
    position: static;
  }
}

.project h1 {
  font-size: 1.45rem;
}

.project .badge {
  align-self: flex-start;
}

.address {
  margin: 0;
  font-weight: 650;
}

.facts {
  display: grid;
  gap: 0.75rem;
  margin: 0.25rem 0 0;
  padding-top: 0.85rem;
  border-top: 1px solid var(--line);
}

.note {
  margin: 0;
  padding: 0.75rem 0.9rem;
  background: var(--cream);
  border-left: 3px solid var(--sun);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
  color: var(--ink-soft);
  font-style: italic;
}

h2 {
  font-size: 1.3rem;
}

.sub {
  margin: 0.35rem 0 1.4rem;
}

.actions {
  display: flex;
  justify-content: flex-end;
  gap: 0.75rem;
  margin-top: 1.5rem;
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

.closed p {
  margin: 0.4rem 0 0;
}

.mine {
  display: flex;
  flex-direction: column;
  gap: 1rem;
  margin-top: 2rem;
}

.mine h2 {
  font-size: 1.1rem;
}
</style>

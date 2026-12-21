<script setup lang="ts">
import { onMounted, ref, useTemplateRef } from 'vue'
import { RouterLink, useRoute, useRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { houseForInstaller, myQuotes } from '@/api/endpoints'
import HouseClosedDialog from '@/components/HouseClosedDialog.vue'
import ProjectSummary from '@/components/ProjectSummary.vue'
import QuoteCard from '@/components/QuoteCard.vue'
import QuoteForm from '@/components/QuoteForm.vue'
import WithdrawQuoteDialog from '@/components/WithdrawQuoteDialog.vue'
import type { PublicHouse, Quote } from '@/types/api'

const props = defineProps<{ id: number }>()
const route = useRoute()
const router = useRouter()

const house = ref<PublicHouse | null>(null)
const quotes = ref<Quote[]>([])
const loadError = ref<string | null>(null)

const editing = ref<Quote | null>(null)
const lastQuoteId = ref<number | null>(null)
const success = ref<string | null>(null)
const listNotice = ref<string | null>(null)
const withdrawDialog = useTemplateRef('withdrawDialog')

async function load() {
  const [h, q] = await Promise.all([houseForInstaller(props.id), myQuotes(props.id)])
  house.value = h
  quotes.value = q
}

const closedDialog = useTemplateRef('closedDialog')

function showClosed() {
  if (editing.value) cancelEdit()
  if (house.value) house.value = { ...house.value, status: 'closed' }
  closedDialog.value?.open()
}

function onClosedOk() {
  router.push({ name: 'browse' })
}

onMounted(async () => {
  try {
    await load()
    const editId = Number(route.query.edit)
    editing.value = quotes.value.find((q) => q.id === editId && q.status === 'pending') ?? null
  } catch (e) {
    loadError.value =
      e instanceof ApiError && e.status === 404
        ? 'This project is no longer available.'
        : e instanceof Error
          ? e.message
          : String(e)
  }
})

function startEdit(q: Quote) {
  editing.value = q
  success.value = null
  listNotice.value = null
}

function cancelEdit() {
  editing.value = null
  if (route.query.edit) router.replace({ query: {} })
}

function replaceQuote(updated: Quote) {
  quotes.value = quotes.value.map((q) => (q.id === updated.id ? updated : q))
}

function onSaved(quote: Quote, wasEdit: boolean) {
  listNotice.value = null
  lastQuoteId.value = quote.id
  if (wasEdit) {
    replaceQuote(quote)
    cancelEdit()
    success.value = 'Changes saved. The homeowner now sees the updated quote.'
  } else {
    quotes.value = [quote, ...quotes.value]
    success.value = "Quote sent! You'll see its status under My quotes."
  }
}

async function onConflict(message: string) {
  lastQuoteId.value = null
  success.value = null
  listNotice.value = message
  await reloadAfterConflict({ fromForm: true })
}

async function reloadAfterConflict({ fromForm = false } = {}) {
  if (editing.value) cancelEdit()
  const wasOpen = fromForm && house.value?.status === 'open'
  try {
    await load()
    if (wasOpen && house.value?.status !== 'open') showClosed()
  } catch (e) {
    if (wasOpen && e instanceof ApiError && e.status === 404) {
      showClosed()
      return
    }
    const reason = e instanceof Error ? e.message : String(e)
    listNotice.value =
      `${listNotice.value ?? ''} Couldn't load the latest state (${reason}). Refresh the page to try again.`.trim()
  }
}

function onWithdrawn(updated: Quote) {
  replaceQuote(updated)
  if (editing.value?.id === updated.id) cancelEdit()
  lastQuoteId.value = null
  success.value = null
  listNotice.value = 'Quote withdrawn. The homeowner no longer sees it.'
}
</script>

<template>
  <main class="container page">
    <RouterLink :to="{ name: 'browse' }" class="back-link">← Open projects</RouterLink>

    <p v-if="loadError" class="alert alert-error" role="alert">{{ loadError }}</p>

    <div v-else-if="!house" class="layout">
      <div class="skeleton" style="height: 320px" />
      <div class="skeleton" style="height: 520px" />
    </div>

    <div v-else class="layout">
      <ProjectSummary :house="house" />

      <section>
        <QuoteForm
          v-if="house.status === 'open'"
          :house-id="house.id"
          :editing="editing"
          :success="success"
          @saved="onSaved"
          @cancel="cancelEdit"
          @conflict="onConflict"
        />

        <div v-else class="card card-pad closed">
          <h2>This project is closed</h2>
          <p class="muted">The homeowner has accepted a quote, so it no longer takes new ones.</p>
        </div>

        <div v-if="quotes.length || listNotice" class="mine">
          <h2 v-if="quotes.length">Your quotes on this project</h2>
          <p v-if="listNotice" class="alert alert-info" role="status">{{ listNotice }}</p>
          <QuoteCard
            v-for="q in quotes"
            :key="q.id"
            :quote="q"
            :highlight="q.id === lastQuoteId || q.id === editing?.id"
          >
            <template v-if="q.status === 'pending'" #actions>
              <button
                type="button"
                class="btn btn-ghost btn-sm"
                :disabled="editing?.id === q.id"
                @click="startEdit(q)"
              >
                {{ editing?.id === q.id ? 'Editing…' : 'Edit' }}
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
      @stale="reloadAfterConflict()"
    />

    <HouseClosedDialog ref="closedDialog" @ok="onClosedOk" />
  </main>
</template>

<style scoped>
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

h2 {
  font-size: 1.3rem;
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

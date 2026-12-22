import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter, type RouteRecordRaw } from 'vue-router'
import { ApiError } from '@/api/client'
import { acceptQuote, houseQuotes, myHouse } from '@/api/endpoints'
import CompareQuotesView from '@/views/CompareQuotesView.vue'
import type { HomeownerQuote, OwnerHouse } from '@/types/api'

vi.mock('@/api/endpoints')

function deferred<T>() {
  let resolve!: (value: T) => void
  let reject!: (reason: unknown) => void
  const promise = new Promise<T>((res, rej) => {
    resolve = res
    reject = rej
  })
  return { promise, resolve, reject }
}

const ownerHouse: OwnerHouse = {
  id: 1,
  street_address: '12 Oak Street',
  zip_code: '94110',
  state: 'CA',
  avg_monthly_bill: '180.00',
  roof_type: 'asphalt_shingle',
  note: null,
  status: 'open',
  created_at: '2026-12-01T10:00:00Z',
  quote_count: 2,
}

const quote = (id: number, installer: string, price: string): HomeownerQuote => ({
  id,
  house_id: 1,
  system_size_kw: '7.50',
  total_price: price,
  price_per_watt: '2.80',
  panel_manufacturer: 'SunCo',
  panel_count: 20,
  warranty_years: 25,
  annual_production_kwh: 10200,
  message: null,
  status: 'pending',
  created_at: '2026-12-02T09:00:00Z',
  updated_at: '2026-12-02T09:00:00Z',
  installer: { id, name: installer },
})
const bright = quote(7, 'Bright Solar', '21000.00')
const sunny = quote(8, 'Sunny Roofs', '19500.00')

const closedOwnerHouse: OwnerHouse = { ...ownerHouse, status: 'closed' }
const afterAccept = [
  { ...bright, status: 'accepted' },
  { ...sunny, status: 'declined' },
] satisfies HomeownerQuote[]

const ALREADY_CLOSED = 'This project is already closed — a quote has been accepted'

async function openTab(
  component: typeof CompareQuotesView,
  path: string,
  routes: RouteRecordRaw[],
) {
  const router = createRouter({ history: createMemoryHistory(), routes })
  router.push(path)
  await router.isReady()
  const wrapper = mount(component, {
    props: { id: 1 },
    global: { plugins: [router] },
    attachTo: document.body,
  })
  await flushPromises()
  return wrapper
}

const ownerRoutes: RouteRecordRaw[] = [
  { path: '/homes', name: 'my-houses', component: { template: '<div />' } },
  { path: '/homes/:id', name: 'house', component: CompareQuotesView },
]
function openDialog(wrapper: VueWrapper, title: string) {
  return wrapper
    .findAll('dialog')
    .find((d) => (d.element as HTMLDialogElement).open && d.find('h2').text() === title)
}

function button(root: Pick<VueWrapper, 'findAll'>, text: string) {
  const b = root.findAll('button').find((el) => el.text() === text)
  expect(b, `button "${text}"`).toBeDefined()
  return b!
}

async function startAccept(tab: VueWrapper, installer: string) {
  const row = tab.findAll('tbody tr').find((r) => r.text().includes(installer))!
  await button(row, 'Accept').trigger('click')
  await button(openDialog(tab, 'Accept this quote?')!, 'Yes, accept quote').trigger('click')
}

const mounted: VueWrapper[] = []

afterEach(() => {
  mounted.splice(0).forEach((w) => w.unmount())
  vi.resetAllMocks()
})

describe('the homeowner accepts in two tabs at the same moment', () => {
  async function twoTabsAccepting(second: string) {
    vi.mocked(myHouse).mockResolvedValue(ownerHouse)
    vi.mocked(houseQuotes).mockResolvedValue([bright, sunny])
    const tabA = await openTab(CompareQuotesView, '/homes/1', ownerRoutes)
    const tabB = await openTab(CompareQuotesView, '/homes/1', ownerRoutes)
    mounted.push(tabA, tabB)

    const answerA = deferred<HomeownerQuote>()
    const answerB = deferred<HomeownerQuote>()
    vi.mocked(acceptQuote).mockReturnValueOnce(answerA.promise).mockReturnValueOnce(answerB.promise)

    await startAccept(tabA, 'Bright Solar')
    await startAccept(tabB, second)
    expect(acceptQuote).toHaveBeenCalledTimes(2)
    expect(
      button(openDialog(tabA, 'Accept this quote?')!, 'Accepting…').attributes(),
    ).toHaveProperty('disabled')

    vi.mocked(myHouse).mockResolvedValue(closedOwnerHouse)
    vi.mocked(houseQuotes).mockResolvedValue(afterAccept)
    return { tabA, tabB, answerA, answerB }
  }

  function expectLoser(tab: VueWrapper) {
    expect(tab.text()).not.toContain('🎉')
    const dialog = openDialog(tab, 'Accept this quote?')!
    expect(dialog.find('[role="alert"]').text()).toBe(ALREADY_CLOSED)
    expect(tab.text()).toContain("You accepted Bright Solar's quote of $21,000.00")
    expect(tab.findAll('tbody button').filter((b) => b.text() === 'Accept')).toHaveLength(0)
    expect(tab.find('.badge').text()).toBe('Closed')
  }

  it('two different quotes: the slower tab learns which quote really won', async () => {
    const { tabA, tabB, answerA, answerB } = await twoTabsAccepting('Sunny Roofs')

    answerB.reject(new ApiError(409, ALREADY_CLOSED))
    await flushPromises()
    answerA.resolve({ ...bright, status: 'accepted' })
    await flushPromises()

    expect(tabA.text()).toContain("🎉 You accepted Bright Solar's quote")
    expectLoser(tabB)
    const sunnyRow = tabB.findAll('tbody tr').find((r) => r.text().includes('Sunny Roofs'))!
    expect(sunnyRow.text()).toContain('Declined')
  })
})

import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { acceptQuote, houseQuotes, myHouse } from '@/api/endpoints'
import CompareQuotesView from '@/views/CompareQuotesView.vue'
import type { HomeownerQuote, OwnerHouse } from '@/types/api'

vi.mock('@/api/endpoints')

const house: OwnerHouse = {
  id: 1,
  street_address: '12 Oak Street',
  zip_code: '94110',
  state: 'CA',
  avg_monthly_bill: '180.00',
  roof_type: 'asphalt_shingle',
  note: null,
  status: 'open',
  created_at: '2026-12-01T10:00:00Z',
  quote_count: 1,
}

const seen: HomeownerQuote = {
  id: 7,
  house_id: 1,
  system_size_kw: '7.50',
  total_price: '21000.00',
  price_per_watt: '2.80',
  panel_manufacturer: 'SunCo',
  panel_count: 20,
  warranty_years: 25,
  annual_production_kwh: 10200,
  message: null,
  status: 'pending',
  created_at: '2026-12-02T09:00:00Z',
  updated_at: '2026-12-02T09:00:00Z',
  installer: { id: 3, name: 'Bright Solar' },
}

const edited: HomeownerQuote = {
  ...seen,
  total_price: '23500.00',
  price_per_watt: '3.13',
  updated_at: '2026-12-02T09:05:00Z',
}

async function mountPage() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/homes', name: 'my-houses', component: { template: '<div />' } },
      { path: '/homes/:id', name: 'house', component: CompareQuotesView },
    ],
  })
  router.push('/homes/1')
  await router.isReady()
  const wrapper = mount(CompareQuotesView, {
    props: { id: 1 },
    global: { plugins: [router] },
    attachTo: document.body,
  })
  await flushPromises()
  return wrapper
}

function openDialog(wrapper: VueWrapper, title: string) {
  return wrapper
    .findAll('dialog')
    .find((d) => (d.element as HTMLDialogElement).open && d.find('h2').text() === title)
}

async function clickButton(root: Pick<VueWrapper, 'findAll'>, text: string) {
  const button = root.findAll('button').find((b) => b.text() === text)
  expect(button, `button "${text}"`).toBeDefined()
  await button!.trigger('click')
  await flushPromises()
}

describe('CompareQuotesView: accepting a quote that changed meanwhile', () => {
  let wrapper: VueWrapper

  beforeEach(() => {
    vi.mocked(myHouse).mockResolvedValue(house)
    vi.mocked(houseQuotes).mockResolvedValueOnce([seen]).mockResolvedValue([edited])
    vi.mocked(acceptQuote).mockRejectedValueOnce(
      new ApiError(
        409,
        'The installer changed this quote after you opened it. Review the new values before accepting.',
        {},
        'quote_changed',
      ),
    )
  })

  afterEach(() => {
    wrapper.unmount()
    vi.resetAllMocks()
  })

  it('shows the old and the new price, and accepts only after a new confirmation', async () => {
    wrapper = await mountPage()

    await clickButton(wrapper, 'Accept')
    const confirm = openDialog(wrapper, 'Accept this quote?')
    expect(confirm).toBeDefined()
    expect(confirm!.text()).toContain('$21,000.00')
    await clickButton(confirm!, 'Yes, accept quote')

    expect(acceptQuote).toHaveBeenCalledTimes(1)
    expect(acceptQuote).toHaveBeenCalledWith(7, seen.updated_at)

    expect(openDialog(wrapper, 'Accept this quote?')).toBeUndefined()
    const changed = openDialog(wrapper, 'This quote just changed')
    expect(changed).toBeDefined()

    const priceRow = changed!.findAll('tbody tr').find((r) => r.find('th').text() === 'Total price')
    expect(priceRow).toBeDefined()
    expect(priceRow!.find('td.before').text()).toBe('$21,000.00')
    expect(priceRow!.find('td.after').text()).toBe('$23,500.00')
    expect(priceRow!.classes()).toContain('changed')
    const row = (label: string) =>
      changed!.findAll('tbody tr').find((r) => r.find('th').text() === label)!
    expect(row('Price per watt').classes()).toContain('changed')
    expect(row('Warranty').classes()).not.toContain('changed')

    expect(wrapper.text()).not.toContain('You accepted')
    expect(acceptQuote).toHaveBeenCalledTimes(1)

    await clickButton(changed!, 'Accept new quote…')
    expect(openDialog(wrapper, 'This quote just changed')).toBeUndefined()
    const reconfirm = openDialog(wrapper, 'Accept this quote?')
    expect(reconfirm).toBeDefined()
    expect(reconfirm!.text()).toContain('$23,500.00')
    expect(acceptQuote).toHaveBeenCalledTimes(1)

    vi.mocked(acceptQuote).mockResolvedValueOnce({ ...edited, status: 'accepted' })
    await clickButton(reconfirm!, 'Yes, accept quote')
    expect(acceptQuote).toHaveBeenCalledTimes(2)
    expect(acceptQuote).toHaveBeenLastCalledWith(7, edited.updated_at)
  })

  it('"Back to quotes" closes the dialog without accepting anything', async () => {
    wrapper = await mountPage()

    await clickButton(wrapper, 'Accept')
    await clickButton(openDialog(wrapper, 'Accept this quote?')!, 'Yes, accept quote')
    const changed = openDialog(wrapper, 'This quote just changed')
    expect(changed).toBeDefined()

    await clickButton(changed!, 'Back to quotes')

    expect(wrapper.findAll('dialog').some((d) => (d.element as HTMLDialogElement).open)).toBe(false)
    expect(acceptQuote).toHaveBeenCalledTimes(1)
    expect(wrapper.find('table').text()).toContain('$23,500')
  })
})

import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter } from 'vue-router'
import { ApiError } from '@/api/client'
import { houseForInstaller, myQuotes, withdrawQuote } from '@/api/endpoints'
import ProjectQuoteView from '@/views/ProjectQuoteView.vue'
import type { InstallerQuote, PublicHouse, QuoteStatus } from '@/types/api'

vi.mock('@/api/endpoints')

const openHouse: PublicHouse = {
  id: 9,
  zip_code: '94110',
  state: 'CA',
  avg_monthly_bill: '180.00',
  roof_type: 'metal',
  note: null,
  status: 'open',
  created_at: '2026-12-01T10:00:00Z',
  street_address: null,
}
const closedHouse: PublicHouse = { ...openHouse, status: 'closed' }

const myQuote = (status: QuoteStatus) =>
  ({
    id: 30,
    house_id: 9,
    system_size_kw: '7.50',
    total_price: '21000.00',
    price_per_watt: '2.80',
    panel_manufacturer: 'SunPower',
    panel_count: 18,
    warranty_years: 25,
    annual_production_kwh: 10500,
    message: null,
    status,
    created_at: '2026-12-02T09:00:00Z',
    updated_at: '2026-12-02T09:00:00Z',
  }) as InstallerQuote

async function mountPage() {
  const router = createRouter({
    history: createMemoryHistory(),
    routes: [
      { path: '/projects', name: 'browse', component: { template: '<div />' } },
      { path: '/projects/:id', name: 'project', component: ProjectQuoteView },
      { path: '/quotes', name: 'my-quotes', component: { template: '<div />' } },
    ],
  })
  router.push('/projects/9')
  await router.isReady()
  const wrapper = mount(ProjectQuoteView, {
    props: { id: 9 },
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

const withdrawButtons = (wrapper: VueWrapper) =>
  wrapper.findAll('button').filter((b) => b.text() === 'Withdraw')

describe('withdrawing a quote on a closed house', () => {
  let wrapper: VueWrapper

  afterEach(() => {
    wrapper.unmount()
    vi.resetAllMocks()
  })

  it.each(['declined', 'accepted'] as const)(
    'the house is already closed (my quote %s): no Withdraw button, nothing sent',
    async (status) => {
      vi.mocked(houseForInstaller).mockResolvedValue(closedHouse)
      vi.mocked(myQuotes).mockResolvedValue([myQuote(status)])

      wrapper = await mountPage()

      expect(wrapper.text()).toContain('This project is closed')
      expect(wrapper.text()).toContain('Your quotes on this project')
      expect(withdrawButtons(wrapper)).toHaveLength(0)
      expect(withdrawQuote).not.toHaveBeenCalled()
    },
  )

  it('the house closes while the page is open: the withdraw is refused and the page catches up', async () => {
    vi.mocked(houseForInstaller).mockResolvedValue(openHouse)
    vi.mocked(myQuotes).mockResolvedValue([myQuote('pending')])
    wrapper = await mountPage()
    expect(withdrawButtons(wrapper)).toHaveLength(1)

    vi.mocked(houseForInstaller).mockResolvedValue(closedHouse)
    vi.mocked(myQuotes).mockResolvedValue([myQuote('declined')])
    vi.mocked(withdrawQuote).mockRejectedValue(
      new ApiError(409, 'Only pending quotes can be withdrawn (this one is declined)'),
    )

    await withdrawButtons(wrapper)[0]!.trigger('click')
    const dialog = openDialog(wrapper, 'Withdraw this quote?')!
    await dialog
      .findAll('button')
      .find((b) => b.text() === 'Yes, withdraw')!
      .trigger('click')
    await flushPromises()

    expect(withdrawQuote).toHaveBeenCalledOnce()
    expect(dialog.find('[role="alert"]').text()).toBe(
      'Only pending quotes can be withdrawn (this one is declined)',
    )
    expect(wrapper.text()).not.toContain('Quote withdrawn')
    expect(wrapper.text()).toContain('This project is closed')
    expect(wrapper.find('.badge-declined').exists()).toBe(true)
    expect(withdrawButtons(wrapper)).toHaveLength(0)
    expect(openDialog(wrapper, 'This house is no longer available')).toBeUndefined()
  })
})

import { flushPromises, mount, type VueWrapper } from '@vue/test-utils'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { createMemoryHistory, createRouter, type Router } from 'vue-router'
import { ApiError } from '@/api/client'
import { houseForInstaller, myQuotes, submitQuote } from '@/api/endpoints'
import QuoteForm from '@/components/QuoteForm.vue'
import ProjectQuoteView from '@/views/ProjectQuoteView.vue'
import type { PublicHouse, Quote } from '@/types/api'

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

const houseClosed409 = new ApiError(409, 'This project is closed and no longer accepts quotes')

const POPUP_TITLE = 'This house is no longer available'

async function mountPage(): Promise<{ wrapper: VueWrapper; router: Router }> {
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
  return { wrapper, router }
}

function popup(wrapper: VueWrapper) {
  return wrapper
    .findAll('dialog')
    .find((d) => (d.element as HTMLDialogElement).open && d.find('h2').text() === POPUP_TITLE)
}

async function writeAndSendQuote(wrapper: VueWrapper) {
  await wrapper.find('#size').setValue('7.5')
  await wrapper.find('#price').setValue('21000')
  await wrapper.find('#maker').setValue('SunPower')
  await wrapper.find('#panels').setValue('18')
  await wrapper.find('#warranty').setValue('25')
  await wrapper.find('#production').setValue('10500')
  await wrapper.find('form').trigger('submit')
  await flushPromises()
}

function expectFormClosedAndPopup(wrapper: VueWrapper) {
  expect(wrapper.findComponent(QuoteForm).exists()).toBe(false)
  expect(wrapper.find('#price').exists()).toBe(false)
  expect(wrapper.text()).toContain('This project is closed')
  expect(popup(wrapper)).toBeDefined()
  expect(popup(wrapper)!.text()).toContain('Your quote was not sent')
}

describe('ProjectQuoteView: the project closed while the installer wrote a quote', () => {
  let wrapper: VueWrapper
  let router: Router

  beforeEach(async () => {
    vi.mocked(houseForInstaller).mockResolvedValue(openHouse)
    vi.mocked(myQuotes).mockResolvedValue([])
    ;({ wrapper, router } = await mountPage())
  })

  afterEach(() => {
    wrapper.unmount()
    vi.resetAllMocks()
  })

  it('submit gets 409, the form closes and the popup shows; OK goes to open projects', async () => {
    expect(wrapper.findComponent(QuoteForm).exists()).toBe(true)
    vi.mocked(submitQuote).mockRejectedValue(houseClosed409)
    vi.mocked(houseForInstaller).mockResolvedValue(closedHouse)

    await writeAndSendQuote(wrapper)

    expect(submitQuote).toHaveBeenCalledOnce()
    expectFormClosedAndPopup(wrapper)

    const ok = popup(wrapper)!
      .findAll('button')
      .find((b) => b.text() === 'OK')
    await ok!.trigger('click')
    await flushPromises()
    expect(router.currentRoute.value.name).toBe('browse')
  })

  it('also when the project is no longer visible to this installer (reload gives 404)', async () => {
    vi.mocked(submitQuote).mockRejectedValue(houseClosed409)
    vi.mocked(houseForInstaller).mockRejectedValue(new ApiError(404, 'Project not found'))

    await writeAndSendQuote(wrapper)

    expectFormClosedAndPopup(wrapper)
  })

  it('no popup while the project is still open: the quote is sent', async () => {
    vi.mocked(submitQuote).mockResolvedValue({ id: 1, house_id: 9, status: 'pending' } as Quote)

    await writeAndSendQuote(wrapper)

    expect(popup(wrapper)).toBeUndefined()
    expect(wrapper.findComponent(QuoteForm).exists()).toBe(true)
    expect(wrapper.text()).toContain('Quote sent!')
  })
})

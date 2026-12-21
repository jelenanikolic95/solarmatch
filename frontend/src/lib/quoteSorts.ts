import type { QuoteSort } from '@/types/api'

export const QUOTE_SORTS: { value: QuoteSort; label: string; short: string; hint: string }[] = [
  { value: 'total_price', label: 'Total price', short: 'Total price', hint: 'Lowest first' },
  { value: 'price_per_watt', label: 'Price per watt', short: '$/W', hint: 'Lowest first' },
  { value: 'warranty', label: 'Warranty', short: 'Warranty', hint: 'Longest first' },
]

export const isQuoteSort = (v: unknown): v is QuoteSort => QUOTE_SORTS.some((s) => s.value === v)

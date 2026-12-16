import type { HouseStatus, QuoteStatus, RoofType } from '@/types/api'

const usd = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' })
const usdWhole = new Intl.NumberFormat('en-US', {
  style: 'currency',
  currency: 'USD',
  maximumFractionDigits: 0,
})
const num = new Intl.NumberFormat('en-US')

export const money = (value: string) => usd.format(Number(value))
export const moneyWhole = (value: string) => usdWhole.format(Number(value))
export const kw = (value: string) => `${Number(value).toLocaleString('en-US')} kW`
export const kwh = (value: number) => `${num.format(value)} kWh`
export const count = (value: number) => num.format(value)

export const ROOF_LABELS: Record<RoofType, string> = {
  asphalt_shingle: 'Asphalt shingle',
  metal: 'Metal',
  tile: 'Tile',
  flat: 'Flat',
}

export const HOUSE_STATUS_LABELS: Record<HouseStatus, string> = {
  open: 'Open for quotes',
  closed: 'Closed',
}

export const QUOTE_STATUS_LABELS: Record<QuoteStatus, string> = {
  pending: 'Pending',
  accepted: 'Accepted',
  declined: 'Declined',
  withdrawn: 'Withdrawn',
}

export function relativeDate(iso: string) {
  const days = Math.floor((Date.now() - new Date(iso).getTime()) / 86_400_000)
  if (days <= 0) return 'today'
  if (days === 1) return 'yesterday'
  if (days < 30) return `${days} days ago`
  return new Date(iso).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    year: 'numeric',
  })
}

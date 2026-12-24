import type { components } from './schema'

type Schemas = components['schemas']

export type UserRole = Schemas['UserRole']
export type RoofType = Schemas['RoofType']
export type HouseStatus = Schemas['HouseStatus']
export type QuoteStatus = Schemas['QuoteStatus']
export type QuoteSort = Schemas['QuoteSort']

export type User = Schemas['UserOut']
export type LoginIn = Schemas['LoginIn']

export type OwnerHouse = Schemas['HouseOwnerOut']
export type PublicHouse = Schemas['HousePublicOut']
export interface PublicHousePage {
  items: PublicHouse[]
  total: number
  page: number
  page_size: number
}
export type HouseSummary = Schemas['HouseSummary']

export type Quote = Schemas['QuoteOut']
export type InstallerQuote = Schemas['InstallerQuoteOut']
export type HomeownerQuote = Schemas['HomeownerQuoteOut']

type SameKeys<A, B> = [Exclude<keyof A, keyof B> | Exclude<keyof B, keyof A>] extends [never]
  ? true
  : false
type Assert<T extends true> = T

export interface RegisterFormData {
  name: string
  email: string
  password: string
  role: UserRole | ''
}
export type RegisterFormMatchesApi = Assert<SameKeys<RegisterFormData, Schemas['RegisterIn']>>

export interface HouseFormData {
  street_address: string
  zip_code: string
  state: string
  avg_monthly_bill: string
  roof_type: RoofType | ''
  note: string
}
export type HouseFormMatchesApi = Assert<SameKeys<HouseFormData, Schemas['HouseCreate']>>

export interface QuoteFormData {
  system_size_kw: string
  total_price: string
  panel_manufacturer: string
  panel_count: number | null
  warranty_years: number | null
  annual_production_kwh: number | null
  message: string
}
export type QuoteFormMatchesApi = Assert<SameKeys<QuoteFormData, Schemas['QuoteCreate']>>

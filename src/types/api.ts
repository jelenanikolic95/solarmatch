export type UserRole = 'homeowner' | 'installer'
export type RoofType = 'asphalt_shingle' | 'metal' | 'tile' | 'flat'
export type HouseStatus = 'open' | 'closed'
export type QuoteStatus = 'pending' | 'accepted' | 'declined' | 'withdrawn'
export type QuoteSort = 'total_price' | 'price_per_watt' | 'warranty'

export interface User {
  id: number
  email: string
  name: string
  role: UserRole
}

export interface RegisterIn {
  name: string
  email: string
  password: string
  role: UserRole | ''
}

export interface LoginIn {
  email: string
  password: string
}

export interface HouseCreate {
  street_address: string
  zip_code: string
  state: string
  avg_monthly_bill: string
  roof_type: RoofType | ''
  note: string
}

export interface OwnerHouse {
  id: number
  street_address: string
  zip_code: string
  state: string
  avg_monthly_bill: string
  roof_type: RoofType
  note: string | null
  status: HouseStatus
  created_at: string
  quote_count: number
}

export interface PublicHouse {
  id: number
  zip_code: string
  state: string
  avg_monthly_bill: string
  roof_type: RoofType
  note: string | null
  status: HouseStatus
  created_at: string
  street_address: string | null
}

export interface HouseSummary {
  id: number
  zip_code: string
  state: string
  status: HouseStatus
}

export interface QuoteCreate {
  system_size_kw: string
  total_price: string
  panel_manufacturer: string
  panel_count: number | null
  warranty_years: number | null
  annual_production_kwh: number | null
  message: string
}

export interface Quote {
  id: number
  house_id: number
  system_size_kw: string
  total_price: string
  price_per_watt: string
  panel_manufacturer: string
  panel_count: number
  warranty_years: number
  annual_production_kwh: number
  message: string | null
  status: QuoteStatus
  created_at: string
  updated_at: string
}

export interface InstallerQuote extends Quote {
  house: HouseSummary
}

export interface HomeownerQuote extends Quote {
  installer: { id: number; name: string }
}

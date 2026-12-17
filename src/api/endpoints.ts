import { api } from './client'
import type {
  HomeownerQuote,
  HouseCreate,
  InstallerQuote,
  LoginIn,
  OwnerHouse,
  PublicHouse,
  Quote,
  QuoteCreate,
  QuoteSort,
  RegisterIn,
  User,
} from '@/types/api'

export const me = () => api.get<User>('/me')
export const register = (data: RegisterIn) => api.post<User>('/auth/register', data)
export const login = (data: LoginIn) => api.post<User>('/auth/login', data)
export const logout = () => api.post<void>('/auth/logout', {})

export const createHouse = (data: HouseCreate) => api.post<OwnerHouse>('/houses', data)
export const myHouses = () => api.get<OwnerHouse[]>('/houses/mine')
export const myHouse = (id: number) => api.get<OwnerHouse>(`/houses/mine/${id}`)
export const houseQuotes = (id: number, sort: QuoteSort) =>
  api.get<HomeownerQuote[]>(`/houses/${id}/quotes?sort=${sort}`)
export const acceptQuote = (quoteId: number, expectedUpdatedAt: string) =>
  api.post<HomeownerQuote>(`/quotes/${quoteId}/accept`, {
    expected_updated_at: expectedUpdatedAt,
  })

export const openHouses = (state?: string) =>
  api.get<PublicHouse[]>(`/houses/open${state ? `?state=${encodeURIComponent(state)}` : ''}`)
export const houseForInstaller = (id: number) => api.get<PublicHouse>(`/houses/${id}`)
export const submitQuote = (houseId: number, data: QuoteCreate) =>
  api.post<Quote>(`/houses/${houseId}/quotes`, data)
export const myQuotes = (houseId?: number) =>
  api.get<InstallerQuote[]>(`/quotes/mine${houseId ? `?house_id=${houseId}` : ''}`)
export const updateQuote = (quoteId: number, data: QuoteCreate) =>
  api.put<InstallerQuote>(`/quotes/${quoteId}`, data)
export const withdrawQuote = (quoteId: number) =>
  api.post<InstallerQuote>(`/quotes/${quoteId}/withdraw`, {})

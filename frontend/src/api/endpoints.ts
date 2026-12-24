import { api } from './client'
import type {
  HomeownerQuote,
  HouseFormData,
  InstallerQuote,
  LoginIn,
  OwnerHouse,
  PublicHouse,
  PublicHousePage,
  Quote,
  QuoteFormData,
  QuoteSort,
  RegisterFormData,
  User,
} from '@/types/api'

export const me = () => api.get<User>('/me')
export const register = (data: RegisterFormData) => api.post<User>('/auth/register', data)
export const login = (data: LoginIn) => api.post<User>('/auth/login', data)
export const logout = () => api.post<void>('/auth/logout', {})

export const createHouse = (data: HouseFormData) => api.post<OwnerHouse>('/houses', data)
export const myHouses = () => api.get<OwnerHouse[]>('/houses/mine')
export const myHouse = (id: number) => api.get<OwnerHouse>(`/houses/mine/${id}`)
export const houseQuotes = (id: number, sort: QuoteSort) =>
  api.get<HomeownerQuote[]>(`/houses/${id}/quotes?sort=${sort}`)
export const acceptQuote = (quoteId: number, expectedUpdatedAt: string) =>
  api.post<HomeownerQuote>(`/quotes/${quoteId}/accept`, {
    expected_updated_at: expectedUpdatedAt,
  })

export const openHouses = (state: string | undefined, page: number, pageSize: number) => {
  const params = new URLSearchParams({ page: String(page), page_size: String(pageSize) })
  if (state) params.set('state', state)
  return api.get<PublicHousePage>(`/houses/open?${params}`)
}
export const houseForInstaller = (id: number) => api.get<PublicHouse>(`/houses/${id}`)
export const submitQuote = (houseId: number, data: QuoteFormData) =>
  api.post<Quote>(`/houses/${houseId}/quotes`, data)
export const myQuotes = (houseId?: number) =>
  api.get<InstallerQuote[]>(`/quotes/mine${houseId ? `?house_id=${houseId}` : ''}`)
export const updateQuote = (quoteId: number, data: QuoteFormData) =>
  api.put<InstallerQuote>(`/quotes/${quoteId}`, data)
export const withdrawQuote = (quoteId: number) =>
  api.post<InstallerQuote>(`/quotes/${quoteId}/withdraw`, {})

import { api } from './client'
import type {
  HomeownerQuote,
  HouseCreate,
  InstallerQuote,
  OwnerHouse,
  PublicHouse,
  Quote,
  QuoteCreate,
  QuoteSort,
  User,
} from '@/types/api'

export const devUsers = () => api.get<User[]>('/dev/users')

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

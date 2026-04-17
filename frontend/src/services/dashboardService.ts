import api from '@/services/api'

interface ApiEnvelope<T> {
  success: boolean
  data: T
  message?: string
}

export interface DashboardKpi {
  label: string
  value: string
  hint: string
  accent: 'primary' | 'success' | 'warning'
}

export interface DashboardStatusDistributionItem {
  label: string
  count: number
  percentage: number
}

export interface DashboardScoreBand {
  label: string
  count: number
  percentage: number
}

export interface DashboardSummary {
  main_kpi: DashboardKpi
  side_kpis: DashboardKpi[]
  status_distribution: DashboardStatusDistributionItem[]
  review_distribution: DashboardScoreBand[]
}

export interface DashboardTrend {
  label: string
  date: string
  ticket_count: number
  ai_direct_rate: number
}

export interface DashboardCategory {
  label: string
  count: number
  percentage: number
}

export interface DashboardLowConfidenceItem {
  ticket_id: string
  question: string
  confidence: number
  category: string
  status: string
}

export const dashboardService = {
  async getSummary() {
    const response = await api.get<ApiEnvelope<DashboardSummary>>('/dashboard/summary')
    return response.data.data
  },

  async getTrends() {
    const response = await api.get<ApiEnvelope<DashboardTrend[]>>('/dashboard/trends')
    return response.data.data
  },

  async getCategories() {
    const response = await api.get<ApiEnvelope<DashboardCategory[]>>('/dashboard/categories')
    return response.data.data
  },

  async getLowConfidenceItems() {
    const response = await api.get<ApiEnvelope<DashboardLowConfidenceItem[]>>(
      '/dashboard/low-confidence',
    )
    return response.data.data
  },
}

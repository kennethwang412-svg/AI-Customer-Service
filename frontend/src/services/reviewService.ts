import api from '@/services/api'
import type { TicketMessage, TicketTimelineStep } from '@/services/ticketService'

interface ApiEnvelope<T> {
  success: boolean
  data: T
  message?: string
}

export interface ReviewTicketSummary {
  id: string
  title: string
  category: string
  priority: string
  status: string
  resolved_at?: string | null
  updated_at: string
  assigned_agent_name?: string | null
  review_status: '待评分' | '已评分'
  ai_score: number
  final_score?: number | null
}

export interface ReviewSuggestion {
  score: number
  comment: string
  strengths: string[]
  risks: string[]
}

export interface ReviewDetail {
  id: string
  session_id: string
  title: string
  category: string
  priority: string
  status: string
  resolved_at?: string | null
  updated_at: string
  user_name: string
  assigned_agent_name?: string | null
  summary: string
  timeline: TicketTimelineStep[]
  messages: TicketMessage[]
  ai_review: ReviewSuggestion
  final_score?: number | null
  final_comment: string
  reviewer_name?: string | null
  reviewed_at?: string | null
}

export const reviewService = {
  async listTickets() {
    const response = await api.get<ApiEnvelope<ReviewTicketSummary[]>>('/reviews/tickets')
    return response.data.data
  },

  async getTicket(ticketId: string) {
    const response = await api.get<ApiEnvelope<ReviewDetail>>(`/reviews/tickets/${ticketId}`)
    return response.data.data
  },

  async submit(ticketId: string, payload: { final_score: number; final_comment: string }) {
    const response = await api.post<ApiEnvelope<ReviewDetail>>(`/reviews/tickets/${ticketId}`, payload)
    return response.data.data
  },
}

import api from '@/services/api'

interface ApiEnvelope<T> {
  success: boolean
  data: T
  message?: string
}

export interface TicketSummary {
  id: string
  session_id: string
  title: string
  priority: string
  status: string
  updated_at: string
  category: string
  assigned_agent_name?: string | null
}

export interface TicketMessage {
  id: number
  sender: 'user' | 'agent' | 'system'
  message_type: 'reply' | 'event'
  content: string
  created_at: string
}

export interface TicketTimelineStep {
  id: string
  title: string
  time: string
  description: string
  tone: 'default' | 'success' | 'warning'
}

export interface TicketKnowledge {
  title: string
  source_type: string
  snippet: string
  score: number
}

export interface TicketDetail {
  id: string
  session_id: string
  user_name: string
  title: string
  category: string
  priority: string
  status: string
  intent_level1: string
  intent_level2: string
  summary: string
  assigned_agent_name?: string | null
  updated_at: string
  messages: TicketMessage[]
  timeline: TicketTimelineStep[]
  smart_reply: string
  recommended_knowledge: TicketKnowledge[]
}

export interface TransferTicketPayload {
  session_id: string
  latest_question: string
  latest_answer?: string
  intent_level1: string
  intent_level2: string
  category: string
  summary: string
  source_titles: string[]
}

export interface TransferTicketResponse {
  ticket_id: string
  status: string
  title: string
}

export const ticketService = {
  async listTickets() {
    const response = await api.get<ApiEnvelope<TicketSummary[]>>('/tickets')
    return response.data.data
  },

  async getTicket(ticketId: string) {
    const response = await api.get<ApiEnvelope<TicketDetail>>(`/tickets/${ticketId}`)
    return response.data.data
  },

  async transfer(payload: TransferTicketPayload) {
    const response = await api.post<ApiEnvelope<TransferTicketResponse>>('/chat/transfer', payload)
    return response.data.data
  },

  async accept(ticketId: string) {
    const response = await api.post<ApiEnvelope<TicketDetail>>(`/tickets/${ticketId}/accept`)
    return response.data.data
  },

  async updateStatus(ticketId: string, status: string) {
    const response = await api.post<ApiEnvelope<TicketDetail>>(`/tickets/${ticketId}/status`, { status })
    return response.data.data
  },

  async reply(ticketId: string, message: string) {
    const response = await api.post<ApiEnvelope<TicketDetail>>(`/tickets/${ticketId}/reply`, { message })
    return response.data.data
  },
}

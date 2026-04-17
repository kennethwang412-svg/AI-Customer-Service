import api from '@/services/api'

interface ApiEnvelope<T> {
  success: boolean
  data: T
  message?: string
}

export interface SessionSummary {
  id: string
  title: string
  updated_at: string
  message_count: number
}

export interface SessionMessage {
  id: number
  sender: 'user' | 'assistant' | 'agent' | 'system'
  content: string
  meta?: string | null
  created_at: string
}

export interface MemoryProfile {
  name: string
  department: string
  city: string
  job_title: string
  hire_date: string
  common_needs: string[]
  historical_preferences: string[]
}

export interface ShortTermMemoryItem {
  role: string
  content: string
}

export interface IntentResult {
  intent_level1: string
  intent_level2: string
  is_ambiguous: boolean
  clarification_question?: string | null
}

export interface SourceReference {
  source_type: string
  title: string
  snippet: string
  score: number
}

export interface SessionDetail {
  id: string
  title: string
  updated_at: string
  messages: SessionMessage[]
  profile_memory: MemoryProfile
  short_term_memory: ShortTermMemoryItem[]
}

export interface SendMessagePayload {
  session_id: string
  message: string
  clarification_round?: number
}

export interface SendMessageResponse {
  session_id: string
  user_message: SessionMessage
  assistant_message: SessionMessage
  intent: IntentResult
  sources: SourceReference[]
  confidence: number
  strategy: string
  requires_clarification: boolean
  clarification_round: number
  rewritten_query: string
}

export const chatService = {
  async createSession() {
    const response = await api.post<ApiEnvelope<SessionDetail>>('/chat/sessions')
    return response.data.data
  },

  async listSessions() {
    const response = await api.get<ApiEnvelope<SessionSummary[]>>('/chat/sessions')
    return response.data.data
  },

  async getSession(sessionId: string) {
    const response = await api.get<ApiEnvelope<SessionDetail>>(`/chat/sessions/${sessionId}`)
    return response.data.data
  },

  async sendMessage(payload: SendMessagePayload) {
    const response = await api.post<ApiEnvelope<SendMessageResponse>>('/chat/message', payload)
    return response.data.data
  },
}

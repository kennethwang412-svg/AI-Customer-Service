import api from '@/services/api'

interface ApiEnvelope<T> {
  success: boolean
  data: T
  message?: string
}

export interface KnowledgeDocument {
  id: string
  title: string
  status: string
  uploader: string
  uploaded_at: string
  tags: string[]
  chunk_count: number
}

export interface KnowledgeChunk {
  id: number
  chunk_index: number
  content: string
}

export interface KnowledgeDocumentDetail extends KnowledgeDocument {
  source_type: string
  content: string
  chunks: KnowledgeChunk[]
}

export interface KnowledgeStats {
  total: number
  processing: number
  completed: number
  failed: number
}

export interface KnowledgeListResult {
  stats: KnowledgeStats
  documents: KnowledgeDocument[]
}

export const knowledgeService = {
  async listDocuments() {
    const response = await api.get<ApiEnvelope<KnowledgeListResult>>('/knowledge/documents')
    return response.data.data
  },

  async getDocument(documentId: string) {
    const response = await api.get<ApiEnvelope<KnowledgeDocumentDetail>>(
      `/knowledge/documents/${documentId}`,
    )
    return response.data.data
  },

  async uploadDocument(payload: {
    title: string
    content: string
    uploader: string
    tags: string[]
  }) {
    const response = await api.post<ApiEnvelope<KnowledgeDocumentDetail>>('/knowledge/upload', payload)
    return response.data.data
  },
}

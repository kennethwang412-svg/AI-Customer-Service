export type Role = 'employee' | 'agent' | 'quality' | 'admin'

export interface NavItem {
  label: string
  route: string
}

export interface MockUser {
  id: string
  name: string
  role: Role
  roleLabel: string
  department: string
  navItems: NavItem[]
  homeRoute: string
}

export interface ChatMessage {
  id: string
  sender: 'user' | 'assistant' | 'agent' | 'system'
  content: string
  meta?: string
}

export interface TicketSummary {
  id: string
  title: string
  priority: string
  status: string
  updatedAt: string
}

export interface TimelineStep {
  id: string
  title: string
  time: string
  description: string
  tone?: 'default' | 'success' | 'warning'
}

export interface DocumentCardItem {
  id: string
  title: string
  status: string
  uploader: string
  uploadedAt: string
  tags: string[]
  chunkCount: number
}

export interface KPIItem {
  label: string
  value: string
  hint: string
  accent?: 'primary' | 'success' | 'warning'
}

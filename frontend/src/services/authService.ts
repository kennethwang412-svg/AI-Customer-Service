import api from '@/services/api'
import type { MockUser } from '@/types/app'

interface ApiEnvelope<T> {
  success: boolean
  data: T
  message?: string
}

interface LoginResult {
  token: string
  user: MockUser
}

interface BackendNavItem {
  label: string
  route: string
}

interface BackendUser {
  id: string
  name: string
  role: MockUser['role']
  role_label: string
  department: string
  nav_items: BackendNavItem[]
  home_route: string
}

interface BackendLoginResult {
  token: string
  user: BackendUser
}

function mapUser(user: BackendUser): MockUser {
  return {
    id: user.id,
    name: user.name,
    role: user.role,
    roleLabel: user.role_label,
    department: user.department,
    navItems: user.nav_items,
    homeRoute: user.home_route,
  }
}

export const authService = {
  async login(payload: { account: string; password: string; userId?: string }) {
    const response = await api.post<ApiEnvelope<BackendLoginResult>>('/auth/login', {
      account: payload.account,
      password: payload.password,
      user_id: payload.userId ?? null,
    })
    return {
      token: response.data.data.token,
      user: mapUser(response.data.data.user),
    } satisfies LoginResult
  },

  async getCurrentUser() {
    const response = await api.get<ApiEnvelope<BackendUser>>('/auth/me')
    return mapUser(response.data.data)
  },
}

import { createRouter, createWebHistory } from 'vue-router'

import DashboardPage from '@/pages/DashboardPage.vue'
import EmployeeWorkbenchPage from '@/pages/EmployeeWorkbenchPage.vue'
import KnowledgeBasePage from '@/pages/KnowledgeBasePage.vue'
import LoginPage from '@/pages/LoginPage.vue'
import AgentWorkbenchPage from '@/pages/AgentWorkbenchPage.vue'
import NotFoundPage from '@/pages/NotFoundPage.vue'
import QualityReviewPage from '@/pages/QualityReviewPage.vue'
import { useAuthStore } from '@/stores/useAuthStore'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: '/login' },
    { path: '/login', name: 'login', component: LoginPage },
    {
      path: '/employee',
      name: 'employee',
      component: EmployeeWorkbenchPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/agent',
      name: 'agent',
      component: AgentWorkbenchPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/quality',
      name: 'quality',
      component: QualityReviewPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/knowledge',
      name: 'knowledge',
      component: KnowledgeBasePage,
      meta: { requiresAuth: true },
    },
    {
      path: '/dashboard',
      name: 'dashboard',
      component: DashboardPage,
      meta: { requiresAuth: true },
    },
    {
      path: '/:pathMatch(.*)*',
      name: 'not-found',
      component: NotFoundPage,
    },
  ],
})

router.beforeEach(async (to) => {
  const authStore = useAuthStore()
  await authStore.hydrate()

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return '/login'
  }

  if (to.path === '/login' && authStore.isAuthenticated && authStore.currentUser) {
    return authStore.currentUser.homeRoute
  }

  if (to.meta.requiresAuth && authStore.currentUser) {
    const canAccess = authStore.currentUser.navItems.some((item) => item.route === to.path)
    if (!canAccess) {
      return authStore.currentUser.homeRoute
    }
  }

  return true
})

export default router

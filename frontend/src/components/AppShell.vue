<template>
  <div class="app-shell" :class="{ 'is-page-scroll': allowPageScroll }">
    <header class="shell-header">
      <div class="shell-brand">
        <div class="shell-title-wrap">
          <h1 class="shell-title">{{ title }}</h1>
          <p v-if="subtitle" class="shell-subtitle">{{ subtitle }}</p>
        </div>
      </div>
      <div class="shell-user">
        <span class="muted-text">{{ user?.department }}</span>
        <span class="user-chip">{{ user?.roleLabel }} / {{ user?.name }}</span>
        <button class="secondary-button" type="button" @click="handleLogout">退出登录</button>
      </div>
    </header>

    <GlobalNav :nav-items="user?.navItems ?? []" />

    <main class="shell-content" :class="{ 'is-page-scroll': allowPageScroll }">
      <slot />
    </main>
  </div>
</template>

<script setup lang="ts">
import { computed } from 'vue'
import { useRouter } from 'vue-router'

import GlobalNav from '@/components/GlobalNav.vue'
import { useAuthStore } from '@/stores/useAuthStore'

defineProps<{
  title: string
  subtitle?: string
  allowPageScroll?: boolean
}>()

const authStore = useAuthStore()
const router = useRouter()
const user = computed(() => authStore.currentUser)

function handleLogout() {
  authStore.logout()
  router.push('/login')
}
</script>

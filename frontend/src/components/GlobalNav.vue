<template>
  <nav class="global-nav" aria-label="业务导航">
    <RouterLink
      v-for="item in navItems"
      :key="item.route"
      :to="item.route"
      class="nav-pill"
      :class="{ 'is-active': route.path === item.route }"
    >
      {{ item.label }}
    </RouterLink>
  </nav>
</template>

<script setup lang="ts">
import { useRoute } from 'vue-router'

import type { NavItem } from '@/types/app'

defineProps<{
  navItems: NavItem[]
}>()

const route = useRoute()
</script>

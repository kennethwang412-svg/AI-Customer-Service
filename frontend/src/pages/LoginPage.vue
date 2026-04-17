<template>
  <div class="login-page">
    <section class="login-brand">
      <div>
        <p class="mock-chip">企业内部服务台</p>
        <h1 style="margin: 18px 0 12px; font-size: 38px; line-height: 1.25">
          智能客服系统
        </h1>
        <p class="section-subtitle" style="max-width: 580px; font-size: 16px; line-height: 1.8">
          统一承载企业内部 IT 与 HR 员工服务请求，覆盖 AI 智能问答、人工工单协同、知识库治理与数据看板复盘。
        </p>

        <div style="display: grid; gap: 16px; margin-top: 32px">
          <div class="soft-card">
            <h3 class="section-title">核心能力</h3>
            <div class="chip-list">
              <span class="mock-chip">AI 智能问答</span>
              <span class="mock-chip">人工工单协同</span>
              <span class="mock-chip">知识库运营</span>
              <span class="mock-chip">数据看板</span>
            </div>
          </div>

          <div class="soft-card">
            <h3 class="section-title">服务范围</h3>
            <p class="section-subtitle">
              支持 IT 服务台、HR 员工服务台两类场景，当前版本为 Web 管理后台。
            </p>
          </div>
        </div>
      </div>
    </section>

    <section class="login-panel">
      <div class="login-card">
        <p class="mock-chip">欢迎登录企业服务台</p>
        <h2 style="margin: 16px 0 8px; font-size: 28px">登录系统</h2>
        <p class="section-subtitle">根据角色自动进入默认工作台。</p>

        <form style="margin-top: 28px" @submit.prevent="handleSubmit">
          <label class="field-group">
            <span class="field-label">工号 / 邮箱</span>
            <input
              v-model="account"
              class="input-control"
              type="text"
              autocomplete="username"
              placeholder="zhangchen@company.com"
            />
          </label>

          <label class="field-group">
            <span class="field-label">密码</span>
            <input
              v-model="password"
              class="input-control"
              type="password"
              autocomplete="current-password"
              placeholder="输入密码"
            />
          </label>

          <label class="field-group">
            <span class="field-label">登录角色</span>
            <select v-model="selectedUserId" class="select-control">
              <option v-for="user in mockUsers" :key="user.id" :value="user.id">
                {{ user.roleLabel }} / {{ user.name }}
              </option>
            </select>
          </label>

          <div class="soft-card" style="margin: 18px 0 20px">
            <div class="detail-item">
              <span>当前登录用户</span>
              <strong>{{ currentPreview?.name }}</strong>
            </div>
            <div class="detail-item">
              <span>当前角色</span>
              <strong>{{ currentPreview?.roleLabel }}</strong>
            </div>
            <div class="detail-item">
              <span>默认落点</span>
              <strong class="mono-text">{{ currentPreview?.homeRoute }}</strong>
            </div>
          </div>

          <p v-if="errorMessage" style="margin: 0 0 14px; color: var(--color-danger)">
            {{ errorMessage }}
          </p>

          <button class="primary-button" style="width: 100%" type="submit">登录系统</button>
        </form>
      </div>
    </section>
  </div>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { useRouter } from 'vue-router'

import { mockUsers } from '@/mock/data'
import { useAuthStore } from '@/stores/useAuthStore'

const router = useRouter()
const authStore = useAuthStore()

const account = ref('admin@company.com')
const password = ref('password')
const selectedUserId = ref(mockUsers[3].id)
const errorMessage = ref('')

const currentPreview = computed(() =>
  mockUsers.find((user) => user.id === selectedUserId.value) ?? mockUsers[0],
)

watch(
  currentPreview,
  (user) => {
    if (!user) return

    if (user.role === 'employee') account.value = 'employee@company.com'
    if (user.role === 'agent') account.value = 'agent@company.com'
    if (user.role === 'quality') account.value = 'quality@company.com'
    if (user.role === 'admin') account.value = 'admin@company.com'
    password.value = 'password'
  },
  { immediate: true },
)

async function handleSubmit() {
  errorMessage.value = ''

  try {
    const user = await authStore.login({
      userId: selectedUserId.value,
      account: account.value,
      password: password.value,
    })
    router.push(user.homeRoute)
  } catch (error) {
    errorMessage.value = '登录失败，请检查后端服务和账号信息。'
  }
}
</script>

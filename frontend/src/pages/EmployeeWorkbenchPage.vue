<template>
  <AppShell title="员工工作台" subtitle="支持真实会话、消息发送、来源引用与转人工协同处理">
    <div class="workbench-grid" style="grid-template-columns: 260px minmax(0, 1fr) 360px">
      <section class="panel">
        <div class="panel-body">
          <button class="primary-button" type="button" :disabled="isCreatingSession" @click="handleCreateSession">
            {{ isCreatingSession ? '创建中...' : '+ 发起会话' }}
          </button>

          <div class="toolbar-row" style="margin: 16px 0 12px">
            <strong>对话总览</strong>
            <span class="muted-text">真实会话数据</span>
          </div>

          <div class="sidebar-tabs" style="margin-bottom: 12px">
            <button
              type="button"
              class="sidebar-tab"
              :class="{ 'is-active': activeSidebarTab === 'history' }"
              @click="activeSidebarTab = 'history'"
            >
              历史对话
            </button>
            <button
              type="button"
              class="sidebar-tab"
              :class="{ 'is-active': activeSidebarTab === 'submitted' }"
              @click="activeSidebarTab = 'submitted'"
            >
              已提交工单
            </button>
          </div>

          <div class="panel-scroll">
            <template v-if="activeSidebarTab === 'history'">
              <div
                v-for="session in sessions"
                :key="session.id"
                class="soft-card"
                :style="{
                  cursor: 'pointer',
                  borderColor: activeSession?.id === session.id ? 'var(--color-primary)' : 'var(--color-border)',
                  background: activeSession?.id === session.id ? '#f8fbff' : '#fcfdff',
                }"
                @click="handleSelectSession(session.id)"
              >
                <strong style="display: block; margin-bottom: 6px">{{ session.title }}</strong>
                <div class="detail-item">
                  <span class="muted-text">{{ formatDate(session.updated_at) }}</span>
                  <span class="mono-text muted-text">{{ session.message_count }} 条消息</span>
                </div>
              </div>
              <div v-if="!sessions.length" class="soft-card muted-text">暂无历史对话</div>
            </template>

            <template v-else>
              <div
                v-for="ticket in submittedTickets"
                :key="ticket.id"
                class="soft-card employee-submitted-ticket-card"
                :class="{ 'is-active': activeSubmittedTicketId === ticket.id }"
                @click="handleSelectSubmittedTicket(ticket.id, ticket.session_id)"
              >
                <div class="toolbar-row" style="align-items: flex-start; margin-bottom: 8px">
                  <strong class="mono-text">{{ ticket.id }}</strong>
                </div>
                <strong style="display: block; margin-bottom: 6px">{{ ticket.title }}</strong>
                <div style="margin-bottom: 8px">
                  <span class="employee-memory-round-badge employee-submitted-ticket-badge">{{ ticket.status }}</span>
                </div>
                <div class="detail-item">
                  <span class="muted-text">{{ ticket.category }}</span>
                  <span class="muted-text">{{ formatDate(ticket.updated_at) }}</span>
                </div>
                <div class="employee-submitted-ticket-hint">点击查看具体进度</div>
              </div>
              <div v-if="!submittedTickets.length" class="soft-card muted-text">暂无已提交工单</div>
            </template>
          </div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-body center-stack">
          <div class="soft-card">
            <h3 class="section-title">{{ activeSession?.title ?? '今天想解决什么问题？' }}</h3>
            <p class="section-subtitle">
              当前阶段已接入真实会话列表、消息发送与来源引用展示。你可以直接提问并查看命中依据。
            </p>
            <div class="chip-list" style="margin-top: 12px">
              <button
                v-for="question in quickQuestions"
                :key="question"
                type="button"
                class="mock-chip quick-question-chip"
                @click="draftMessage = normalizeQuickQuestion(question)"
              >
                {{ normalizeQuickQuestion(question) }}
              </button>
            </div>
          </div>

          <div class="panel conversation-panel" style="flex: 1; min-height: 0; box-shadow: none">
            <div class="panel-body conversation-panel-body" style="padding: 0">
              <div class="panel-scroll conversation-scroll" style="padding: 18px 18px 8px">
                <div class="message-list">
                  <div
                    v-for="message in activeSession?.messages ?? []"
                    :key="message.id"
                    class="message-row"
                    :class="{
                      'is-user': message.sender === 'user',
                      'is-assistant': message.sender !== 'user',
                    }"
                  >
                    <div class="message-bubble">
                      <div class="markdown-content" v-html="renderMarkdownToHtml(message.content)"></div>
                      <div v-if="message.meta" class="message-meta">{{ message.meta }}</div>
                    </div>
                  </div>
                </div>
              </div>

              <div style="border-top: 1px solid var(--color-border); padding: 16px 18px 18px">
                <div class="input-toolbar">
                  <input
                    v-model="draftMessage"
                    class="input-control"
                    type="text"
                    placeholder="请输入你的问题，例如：VPN 连不上公司网怎么办？"
                    aria-label="输入问题"
                    :disabled="isSending || !activeSession"
                    @keydown.enter.prevent="handleSendMessage"
                  />
                  <button
                    class="primary-button"
                    :disabled="isSending || !draftMessage.trim() || !activeSession"
                    @click="handleSendMessage"
                  >
                    {{ isSending ? '发送中...' : '发送' }}
                  </button>
                  <button
                    class="ghost-button"
                    :disabled="isTransferring || !activeSession"
                    @click="handleTransferTicket"
                  >
                    {{ isTransferring ? '建单中...' : '转人工' }}
                  </button>
                </div>
                <div v-if="sendStatusMessage" class="muted-text" :style="{ marginTop: '10px', color: sendStatusTone }">
                  {{ sendStatusMessage }}
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="panel employee-memory-panel">
        <div class="panel-body employee-memory-body">
          <div class="employee-memory-header">
            <div class="sidebar-tabs employee-side-tabs">
              <button
                type="button"
                class="sidebar-tab"
                :class="{ 'is-active': activeRightPanelTab === 'evidence' }"
                @click="activeRightPanelTab = 'evidence'"
              >
                回答依据
              </button>
              <button
                type="button"
                class="sidebar-tab"
                :class="{ 'is-active': activeRightPanelTab === 'memory' }"
                @click="activeRightPanelTab = 'memory'"
              >
                记忆上下文
              </button>
            </div>
          </div>

          <div class="panel-scroll employee-memory-scroll">
            <div v-if="activeRightPanelTab === 'memory'" class="detail-list">
              <div class="soft-card employee-memory-hero">
                <div class="toolbar-row" style="align-items: flex-start">
                  <div>
                    <span class="employee-memory-caption">当前用户画像</span>
                    <strong class="employee-memory-title">{{ activeSession?.profile_memory.name ?? '暂无用户' }}</strong>
                  </div>
                  <span class="employee-memory-pill">长期记忆</span>
                </div>
                <div class="employee-memory-meta">
                  <span>{{ activeSession?.profile_memory.department ?? '暂无部门' }}</span>
                  <span>{{ activeSession?.profile_memory.job_title ?? '暂无岗位' }}</span>
                  <span>{{ activeSession?.profile_memory.city ?? '暂无城市' }}</span>
                </div>
              </div>

              <div class="soft-card employee-memory-summary-card">
                <div class="toolbar-row employee-memory-summary-row">
                  <div>
                    <span class="employee-memory-item-label">记忆活跃度</span>
                    <strong class="employee-memory-summary-primary">{{ memoryInsightScore }}</strong>
                  </div>
                  <span class="employee-memory-summary-hint">当前问答上下文较完整</span>
                </div>

                <div class="employee-memory-summary-list">
                  <div class="employee-memory-summary-item">
                    <span class="employee-memory-summary-label">常见诉求</span>
                    <strong class="employee-memory-summary-value">
                      {{ activeSession?.profile_memory.common_needs?.length ?? 0 }}
                    </strong>
                  </div>
                  <div class="employee-memory-summary-item">
                    <span class="employee-memory-summary-label">历史偏好</span>
                    <strong class="employee-memory-summary-value">
                      {{ activeSession?.profile_memory.historical_preferences?.length ?? 0 }}
                    </strong>
                  </div>
                  <div class="employee-memory-summary-item">
                    <span class="employee-memory-summary-label">短期轮次</span>
                    <strong class="employee-memory-summary-value">{{ replayTurns.length }}</strong>
                  </div>
                </div>
              </div>

              <div class="soft-card employee-memory-card">
                <strong class="employee-memory-block-title">档案概览</strong>
                <div class="employee-memory-facts" style="margin-top: 12px">
                  <div class="employee-memory-fact-row">
                    <span class="employee-memory-fact-label">所在城市</span>
                    <strong class="employee-memory-fact-value">{{ activeSession?.profile_memory.city ?? '-' }}</strong>
                  </div>
                  <div class="employee-memory-fact-row">
                    <span class="employee-memory-fact-label">所属部门</span>
                    <strong class="employee-memory-fact-value">
                      {{ activeSession?.profile_memory.department ?? '-' }}
                    </strong>
                  </div>
                  <div class="employee-memory-fact-row">
                    <span class="employee-memory-fact-label">当前岗位</span>
                    <strong class="employee-memory-fact-value">
                      {{ activeSession?.profile_memory.job_title ?? '-' }}
                    </strong>
                  </div>
                  <div class="employee-memory-fact-row">
                    <span class="employee-memory-fact-label">入职时间</span>
                    <strong class="employee-memory-fact-value">
                      {{ activeSession?.profile_memory.hire_date ?? '-' }}
                    </strong>
                  </div>
                </div>
              </div>

              <div class="soft-card employee-memory-card">
                <strong class="employee-memory-block-title">常见诉求</strong>
                <div class="chip-list" style="margin-top: 10px">
                  <span
                    v-for="item in activeSession?.profile_memory.common_needs ?? []"
                    :key="item"
                    class="mock-chip"
                  >
                    {{ item }}
                  </span>
                  <span v-if="!(activeSession?.profile_memory.common_needs?.length ?? 0)" class="muted-text">
                    暂无记录
                  </span>
                </div>
              </div>

              <div class="soft-card employee-memory-card">
                <strong class="employee-memory-block-title">历史偏好</strong>
                <div class="employee-memory-tag-list" style="margin-top: 10px">
                  <span
                    v-for="item in activeSession?.profile_memory.historical_preferences ?? []"
                    :key="item"
                    class="employee-memory-tag"
                  >
                    {{ item }}
                  </span>
                  <span
                    v-if="!(activeSession?.profile_memory.historical_preferences?.length ?? 0)"
                    class="muted-text"
                  >
                    暂无记录
                  </span>
                </div>
              </div>

              <div class="soft-card employee-memory-card">
                <div class="toolbar-row" style="margin-bottom: 12px">
                  <strong class="employee-memory-block-title" style="margin: 0">最近 3 轮短期记忆</strong>
                  <span class="muted-text">{{ replayTurns.length }} 轮回放</span>
                </div>

                <div v-if="replayTurns.length" class="employee-memory-replay">
                  <div
                    v-for="(turn, turnIndex) in replayTurns"
                    :key="turn.id"
                    class="employee-memory-replay-turn"
                  >
                    <div class="employee-memory-replay-axis">
                      <span class="employee-memory-replay-dot"></span>
                      <span v-if="turnIndex < replayTurns.length - 1" class="employee-memory-replay-line"></span>
                    </div>

                    <div class="employee-memory-replay-card">
                      <div class="toolbar-row employee-memory-replay-header">
                        <div>
                          <strong>第 {{ turn.turnIndex }} 轮</strong>
                          <p class="section-subtitle" style="margin-top: 4px">{{ turn.summary }}</p>
                        </div>
                        <span class="employee-memory-round-badge">{{ turn.timeLabel }}</span>
                      </div>

                      <div class="employee-memory-replay-messages">
                        <div
                          v-for="item in turn.items"
                          :key="item.id"
                          class="employee-memory-replay-message"
                        >
                          <span class="employee-memory-role-badge" :class="`is-${item.sender}`">
                            {{ formatRoleLabel(item.sender) }}
                          </span>
                          <div class="employee-memory-replay-bubble">
                            <div class="employee-memory-replay-message-time">
                              {{ formatTimeLabel(item.created_at) }}
                            </div>
                            <div class="markdown-content markdown-inline" v-html="renderMarkdownToHtml(item.content)"></div>
                          </div>
                        </div>
                      </div>
                    </div>
                  </div>
                </div>

                <div v-else class="muted-text">暂无短期记忆</div>
              </div>
            </div>

            <div v-else class="detail-list">
              <div class="soft-card employee-memory-card">
                <div class="toolbar-row" style="margin-bottom: 12px">
                  <strong class="employee-memory-block-title" style="margin: 0">最新回答依据</strong>
                  <span v-if="latestAnswerTrace" class="employee-memory-round-badge">
                    {{ formatStrategyLabel(latestAnswerTrace.strategy) }}
                  </span>
                </div>

                <template v-if="latestAnswerTrace">
                  <div class="employee-memory-facts">
                    <div class="employee-memory-fact-row">
                      <span class="employee-memory-fact-label">识别意图</span>
                      <strong class="employee-memory-fact-value">
                        {{ latestAnswerTrace.intent.intent_level1 }} / {{ latestAnswerTrace.intent.intent_level2 }}
                      </strong>
                    </div>
                    <div class="employee-memory-fact-row">
                      <span class="employee-memory-fact-label">回答置信度</span>
                      <strong class="employee-memory-fact-value">{{ formatConfidence(latestAnswerTrace.confidence) }}</strong>
                    </div>
                    <div class="employee-memory-fact-row">
                      <span class="employee-memory-fact-label">回答路径</span>
                      <strong class="employee-memory-fact-value">
                        {{ formatStrategyLabel(latestAnswerTrace.strategy) }}
                      </strong>
                    </div>
                  </div>
                </template>

                <div v-else class="muted-text">发送消息后，这里会展示本轮回答的核心依据。</div>
              </div>

              <div class="soft-card employee-memory-card">
                <strong class="employee-memory-block-title">命中来源</strong>

                <template v-if="latestAnswerTrace">
                  <div class="employee-source-list" style="margin-top: 12px">
                    <div
                      v-for="source in latestAnswerTrace.sources"
                      :key="`${source.source_type}-${source.title}-${source.snippet}`"
                      class="employee-source-item"
                    >
                      <div class="employee-source-header">
                        <strong>{{ source.title }}</strong>
                        <span class="employee-source-type">
                          {{ formatSourceTypeLabel(source.source_type) }} / {{ formatConfidence(source.score) }}
                        </span>
                      </div>
                      <div
                        class="section-subtitle markdown-content markdown-inline"
                        style="line-height: 1.6; margin-top: 8px"
                        v-html="renderMarkdownToHtml(source.snippet)"
                      ></div>
                    </div>
                    <div v-if="!latestAnswerTrace.sources.length" class="muted-text">
                      本轮为澄清追问，暂无来源引用。
                    </div>
                  </div>
                </template>

                <div v-else class="muted-text" style="margin-top: 12px">
                  当前还没有最新回答依据。
                </div>
              </div>

              <div class="soft-card employee-memory-card">
                <strong class="employee-memory-block-title">改写后 Query</strong>
                <p v-if="latestAnswerTrace" class="section-subtitle employee-query-preview" style="margin-top: 12px">
                  {{ latestAnswerTrace.rewritten_query }}
                </p>
                <div v-else class="muted-text" style="margin-top: 12px">
                  发送消息后，这里会展示用于检索的改写结果。
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>

    <div v-if="isTicketDetailModalOpen && currentSessionTicketDetail" class="employee-ticket-modal-mask" @click="closeTicketDetailModal">
      <div class="employee-ticket-modal" @click.stop>
        <div class="employee-ticket-modal-header">
          <div>
            <span class="employee-memory-caption">工单详情</span>
            <h3 class="section-title" style="margin: 6px 0 0">
              {{ currentSessionTicketDetail.id }}
            </h3>
          </div>
          <div class="employee-ticket-modal-actions">
            <span class="employee-memory-round-badge">{{ currentSessionTicketDetail.status }}</span>
            <button type="button" class="secondary-button" style="min-height: 34px" @click="closeTicketDetailModal">
              关闭
            </button>
          </div>
        </div>

        <div class="employee-ticket-modal-grid">
          <div class="soft-card employee-memory-card">
            <div class="toolbar-row" style="margin-bottom: 12px">
              <strong class="employee-memory-block-title" style="margin: 0">处理进展</strong>
              <span class="muted-text">{{ currentSessionTicketDetail.updated_at ? formatDate(currentSessionTicketDetail.updated_at) : '' }}</span>
            </div>
            <div class="employee-ticket-timeline">
              <div
                v-for="step in currentSessionTicketDetail.timeline"
                :key="step.id"
                class="employee-ticket-timeline-item"
              >
                <span class="employee-ticket-timeline-dot"></span>
                <div class="employee-ticket-timeline-content">
                  <div class="employee-ticket-timeline-header">
                    <strong>{{ step.title }}</strong>
                    <span class="muted-text">{{ step.time }}</span>
                  </div>
                  <p class="section-subtitle">{{ step.description }}</p>
                </div>
              </div>
            </div>
          </div>

          <div class="employee-ticket-modal-side">
            <div class="soft-card employee-memory-card">
              <strong class="employee-memory-block-title">工单信息</strong>
              <div class="employee-memory-facts" style="margin-top: 12px">
                <div class="employee-memory-fact-row">
                  <span class="employee-memory-fact-label">工单标题</span>
                  <strong class="employee-memory-fact-value">{{ currentSessionTicketDetail.title }}</strong>
                </div>
                <div class="employee-memory-fact-row">
                  <span class="employee-memory-fact-label">工单分类</span>
                  <strong class="employee-memory-fact-value">{{ currentSessionTicketDetail.category }}</strong>
                </div>
                <div class="employee-memory-fact-row">
                  <span class="employee-memory-fact-label">优先级</span>
                  <strong class="employee-memory-fact-value">{{ currentSessionTicketDetail.priority }}</strong>
                </div>
                <div class="employee-memory-fact-row">
                  <span class="employee-memory-fact-label">当前状态</span>
                  <strong class="employee-memory-fact-value">{{ currentSessionTicketDetail.status }}</strong>
                </div>
              </div>
            </div>

            <div class="soft-card employee-memory-card employee-ticket-modal-replies">
              <strong class="employee-memory-block-title">坐席回复</strong>
              <div class="employee-ticket-reply-list" style="margin-top: 12px">
                <div
                  v-for="message in ticketReplies"
                  :key="`ticket-reply-${message.id}`"
                  class="employee-ticket-reply-card"
                >
                  <div class="employee-ticket-reply-header">
                    <strong>{{ formatRoleLabel(message.sender) }}</strong>
                    <span class="muted-text">{{ formatTimeLabel(message.created_at) }}</span>
                  </div>
                  <div class="markdown-content markdown-inline" v-html="renderMarkdownToHtml(message.content)"></div>
                </div>
                <div v-if="!ticketReplies.length" class="muted-text">当前还没有坐席回复。</div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'

import AppShell from '@/components/AppShell.vue'
import { chatService, type SendMessageResponse, type SessionDetail, type SessionSummary } from '@/services/chatService'
import { ticketService, type TicketDetail, type TicketSummary } from '@/services/ticketService'
import { quickQuestions } from '@/mock/data'
import { renderMarkdownToHtml } from '@/utils/markdown'

const sessions = ref<SessionSummary[]>([])
const activeSession = ref<SessionDetail | null>(null)
const activeSidebarTab = ref<'history' | 'submitted'>('history')
const activeRightPanelTab = ref<'memory' | 'evidence'>('memory')
const draftMessage = ref('')
const isCreatingSession = ref(false)
const isSending = ref(false)
const isTransferring = ref(false)
const sendStatusMessage = ref('')
const sendStatusTone = ref('var(--color-muted)')
const clarificationRound = ref(0)
const latestAnswerTrace = ref<SendMessageResponse | null>(null)
const currentSessionTicket = ref<TicketSummary | null>(null)
const currentSessionTicketDetail = ref<TicketDetail | null>(null)
const submittedTickets = ref<TicketSummary[]>([])
const activeSubmittedTicketId = ref<string | null>(null)
const isTicketDetailModalOpen = ref(false)
let sessionSyncTimer: number | null = null

const memoryInsightScore = computed(() => {
  const profile = activeSession.value?.profile_memory
  if (!profile) {
    return '0%'
  }

  const signals = [
    profile.name,
    profile.department,
    profile.city,
    profile.job_title,
    profile.hire_date,
    ...profile.common_needs,
    ...profile.historical_preferences,
  ].filter((item) => Boolean(item) && item !== '暂无')

  return `${Math.min(96, signals.length * 8)}%`
})

const replayTurns = computed(() => {
  const recentMessages = activeSession.value?.messages.slice(-6) ?? []

  return Array.from({ length: Math.ceil(recentMessages.length / 2) }, (_, index) => {
    const items = recentMessages.slice(index * 2, index * 2 + 2)
    return {
      id: `turn-${index + 1}-${items.map((item) => item.id).join('-')}`,
      turnIndex: index + 1,
      summary: items.map((item) => formatRoleLabel(item.sender)).join(' / '),
      timeLabel: formatTimeLabel(items[0]?.created_at ?? ''),
      items,
    }
  })
})

const ticketReplies = computed(() =>
  (currentSessionTicketDetail.value?.messages ?? []).filter((message) => message.message_type === 'reply'),
)

async function loadSessions(preferredSessionId?: string) {
  const result = await chatService.listSessions()
  sessions.value = result

  if (result.length === 0) {
    activeSession.value = null
    return
  }

  const sessionId =
    preferredSessionId && result.some((item) => item.id === preferredSessionId)
      ? preferredSessionId
      : result[0].id
  await handleSelectSession(sessionId)
}

async function handleSelectSession(sessionId: string) {
  clarificationRound.value = 0
  latestAnswerTrace.value = null
  activeRightPanelTab.value = 'memory'
  sendStatusMessage.value = ''
  currentSessionTicketDetail.value = null
  activeSession.value = await chatService.getSession(sessionId)
  await syncSessionTicket(sessionId)
}

async function handleCreateSession() {
  if (isCreatingSession.value) {
    return
  }

  isCreatingSession.value = true
  try {
    const session = await chatService.createSession()
    activeSidebarTab.value = 'history'
    await loadSessions(session.id)
    sendStatusTone.value = 'var(--color-success)'
    sendStatusMessage.value = '新会话已创建，你可以开始提问了。'
  } catch {
    sendStatusTone.value = 'var(--color-danger)'
    sendStatusMessage.value = '创建会话失败，请稍后重试。'
  } finally {
    isCreatingSession.value = false
  }
}

async function refreshActiveSession(sessionId: string) {
  activeSession.value = await chatService.getSession(sessionId)
  await syncSessionTicket(sessionId)
}

async function syncSessionTicket(sessionId: string) {
  const tickets = await ticketService.listTickets()
  submittedTickets.value = tickets
  currentSessionTicket.value = tickets.find((ticket) => ticket.session_id === sessionId) ?? null

  if (!currentSessionTicket.value) {
    currentSessionTicketDetail.value = null
    isTicketDetailModalOpen.value = false
    return
  }

  activeSubmittedTicketId.value = currentSessionTicket.value.id

  if (currentSessionTicketDetail.value?.id === currentSessionTicket.value.id) {
    currentSessionTicketDetail.value = await ticketService.getTicket(currentSessionTicket.value.id)
  }
}

async function handleSendMessage() {
  if (!activeSession.value || !draftMessage.value.trim() || isSending.value) {
    return
  }

  isSending.value = true
  sendStatusMessage.value = ''

  try {
    const result = await chatService.sendMessage({
      session_id: activeSession.value.id,
      message: draftMessage.value.trim(),
      clarification_round: clarificationRound.value,
    })
    latestAnswerTrace.value = result
    activeRightPanelTab.value = 'evidence'
    clarificationRound.value = result.requires_clarification ? result.clarification_round : 0
    draftMessage.value = ''
    sendStatusTone.value = 'var(--color-success)'
    sendStatusMessage.value = result.requires_clarification ? '系统已发起澄清追问。' : '消息发送成功。'
    await refreshActiveSession(result.session_id)
  } catch {
    sendStatusTone.value = 'var(--color-danger)'
    sendStatusMessage.value = '发送失败，请确认后端服务正常后重试。'
  } finally {
    isSending.value = false
  }
}

async function handleTransferTicket() {
  if (!activeSession.value || isTransferring.value) {
    return
  }

  const latestUserMessage = [...activeSession.value.messages].reverse().find((item) => item.sender === 'user')
  const latestAssistantMessage = [...activeSession.value.messages].reverse().find((item) => item.sender === 'assistant')
  const trace = latestAnswerTrace.value

  if (!latestUserMessage) {
    sendStatusTone.value = 'var(--color-danger)'
    sendStatusMessage.value = '当前会话还没有可转人工的问题。'
    return
  }

  isTransferring.value = true
  try {
    await ticketService.transfer({
      session_id: activeSession.value.id,
      latest_question: latestUserMessage.content,
      latest_answer: latestAssistantMessage?.content,
      intent_level1: trace?.intent.intent_level1 ?? '通用咨询',
      intent_level2: trace?.intent.intent_level2 ?? '待澄清',
      category: trace ? mapIntentToCategory(trace.intent.intent_level2) : '咨询类',
      summary: latestAssistantMessage?.content ?? latestUserMessage.content,
      source_titles: trace?.sources.map((item) => item.title) ?? [],
    })
    await syncSessionTicket(activeSession.value.id)
    activeRightPanelTab.value = 'evidence'
    sendStatusTone.value = 'var(--color-success)'
    sendStatusMessage.value = '已成功转人工并创建工单。'
  } catch {
    sendStatusTone.value = 'var(--color-danger)'
    sendStatusMessage.value = '转人工失败，请稍后重试。'
  } finally {
    isTransferring.value = false
  }
}

async function handleOpenTicketDetail() {
  if (!currentSessionTicket.value) {
    return
  }

  activeSubmittedTicketId.value = currentSessionTicket.value.id
  activeSidebarTab.value = 'submitted'
  currentSessionTicketDetail.value = await ticketService.getTicket(currentSessionTicket.value.id)
  isTicketDetailModalOpen.value = true
}

async function handleSelectSubmittedTicket(ticketId: string, sessionId: string) {
  activeSubmittedTicketId.value = ticketId
  activeSidebarTab.value = 'submitted'
  await handleSelectSession(sessionId)
  currentSessionTicketDetail.value = await ticketService.getTicket(ticketId)
  isTicketDetailModalOpen.value = true
}

function closeTicketDetailModal() {
  isTicketDetailModalOpen.value = false
}

function startSessionSync() {
  if (sessionSyncTimer) {
    window.clearInterval(sessionSyncTimer)
  }

  sessionSyncTimer = window.setInterval(async () => {
    if (!activeSession.value?.id) {
      return
    }
    await refreshActiveSession(activeSession.value.id)
  }, 5000)
}

function formatDate(value: string) {
  return new Date(value).toLocaleString('zh-CN', { hour12: false })
}

function formatTimeLabel(value: string) {
  if (!value) {
    return '--:--'
  }

  return new Date(value).toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  })
}

function formatRoleLabel(role: string) {
  if (role === 'user') {
    return '员工'
  }
  if (role === 'assistant') {
    return 'AI'
  }
  if (role === 'agent') {
    return '坐席'
  }
  return '系统'
}

function normalizeQuickQuestion(question: string) {
  return question
}

function formatStrategyLabel(strategy: string) {
  if (strategy === 'qa_direct') {
    return 'QA 直答'
  }
  if (strategy === 'clarification') {
    return '模糊追问'
  }
  if (strategy === 'clarification_fallback') {
    return '建议转人工'
  }
  return '检索生成'
}

function formatSourceTypeLabel(sourceType: string) {
  if (sourceType === 'qa') {
    return 'QA'
  }
  return '文档'
}

function formatConfidence(value: number) {
  return `${Math.round(value * 100)}%`
}

function mapIntentToCategory(intentLevel2: string) {
  const permissionIntents = ['软件权限', '硬件权限', '网络权限', '其他权限']
  const flowIntents = ['硬件申请', '软件申请']
  if (permissionIntents.includes(intentLevel2)) {
    return '权限类'
  }
  if (flowIntents.includes(intentLevel2)) {
    return '流程类'
  }
  if (intentLevel2 && intentLevel2 !== '待澄清') {
    return '故障类'
  }
  return '咨询类'
}

onMounted(async () => {
  await loadSessions()
  startSessionSync()
})

onUnmounted(() => {
  if (sessionSyncTimer) {
    window.clearInterval(sessionSyncTimer)
  }
})
</script>

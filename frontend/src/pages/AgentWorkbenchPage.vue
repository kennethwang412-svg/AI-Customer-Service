<template>
  <AppShell title="坐席工作台" subtitle="真实工单列表、接单、状态流转与回复协同">
    <div class="workbench-grid" style="grid-template-columns: 300px minmax(0, 1fr)">
      <section class="panel">
        <div class="panel-body">
          <div class="toolbar-row">
            <h3 class="section-title" style="margin-bottom: 0">工单列表</h3>
            <span class="muted-text">{{ filteredTickets.length }} 条</span>
          </div>

          <div class="chip-list" style="margin: 12px 0 16px">
            <button
              type="button"
              class="mock-chip quick-question-chip filter-chip"
              :class="{ 'is-active': activeFilter === 'all' }"
              @click="activeFilter = 'all'"
            >
              全部
            </button>
            <button
              type="button"
              class="mock-chip quick-question-chip filter-chip"
              :class="{ 'is-active': activeFilter === '待受理' }"
              @click="activeFilter = '待受理'"
            >
              待受理
            </button>
            <button
              type="button"
              class="mock-chip quick-question-chip filter-chip"
              :class="{ 'is-active': activeFilter === '处理中' }"
              @click="activeFilter = '处理中'"
            >
              处理中
            </button>
            <button
              type="button"
              class="mock-chip quick-question-chip filter-chip"
              :class="{ 'is-active': activeFilter === '待用户反馈' }"
              @click="activeFilter = '待用户反馈'"
            >
              待用户反馈
            </button>
          </div>

          <div class="panel-scroll">
            <div
              v-for="ticket in filteredTickets"
              :key="ticket.id"
              class="soft-card"
              :style="{
                cursor: 'pointer',
                borderColor: selectedTicket?.id === ticket.id ? 'var(--color-primary)' : 'var(--color-border)',
                background: selectedTicket?.id === ticket.id ? '#f8fbff' : '#fcfdff',
              }"
              @click="selectTicket(ticket.id)"
            >
              <div class="toolbar-row">
                <strong class="mono-text">{{ ticket.id }}</strong>
              </div>
              <p style="margin: 12px 0 8px; font-weight: 600">{{ ticket.title }}</p>
              <div style="margin-bottom: 10px">
                <StatusBadge class="agent-list-status-badge" :text="ticket.status" />
              </div>
              <div class="detail-item">
                <span>{{ ticket.priority }} / {{ ticket.category }}</span>
                <span class="muted-text">{{ formatDate(ticket.updated_at) }}</span>
              </div>
            </div>
            <div v-if="!filteredTickets.length" class="soft-card muted-text">暂无工单</div>
          </div>
        </div>
      </section>

      <section class="panel">
        <div class="panel-body center-stack agent-center-panel-body">
          <div class="split-card agent-summary-grid">
            <div class="soft-card agent-top-card">
              <h3 class="section-title">工单摘要</h3>
              <div v-if="selectedTicket" class="agent-summary-scroll">
                <div class="detail-list agent-summary-detail-list">
                  <div class="detail-item">
                    <span>工单号</span>
                    <strong class="mono-text">{{ selectedTicket.id }}</strong>
                  </div>
                  <div class="detail-item">
                    <span>一级意图</span>
                    <strong>{{ selectedTicket.intent_level1 }}</strong>
                  </div>
                  <div class="detail-item">
                    <span>二级意图</span>
                    <strong>{{ selectedTicket.intent_level2 }}</strong>
                  </div>
                  <div class="detail-item">
                    <span>推荐分类</span>
                    <strong>{{ selectedTicket.category }}</strong>
                  </div>
                  <div class="detail-item">
                    <span>当前状态</span>
                    <strong>{{ selectedTicket.status }}</strong>
                  </div>
                </div>
              </div>
              <div v-else class="muted-text">请选择左侧工单查看详情。</div>
            </div>

            <div class="soft-card agent-top-card">
              <h3 class="section-title">状态流转</h3>
              <div v-if="selectedTicket" class="agent-summary-scroll">
                <div class="timeline agent-summary-timeline">
                  <div
                    v-for="step in selectedTicket.timeline"
                    :key="step.id"
                    class="timeline-item"
                    :class="{
                      'is-success': step.tone === 'success',
                      'is-warning': step.tone === 'warning',
                    }"
                  >
                    <div class="timeline-node" />
                    <div class="timeline-content">
                      <div class="timeline-title">
                        <span>{{ step.title }}</span>
                        <span class="muted-text">{{ step.time }}</span>
                      </div>
                      <p class="section-subtitle">{{ step.description }}</p>
                    </div>
                  </div>
                </div>
              </div>
              <div v-else class="muted-text">暂无状态流转记录。</div>
            </div>
          </div>

          <div class="workbench-grid agent-main-grid" style="grid-template-columns: minmax(0, 1fr) 320px">
            <div class="panel conversation-panel" style="box-shadow: none; min-height: 0">
              <div class="panel-body conversation-panel-body" style="padding: 0">
                <div class="panel-scroll conversation-scroll" style="padding: 18px 18px 10px">
                  <div class="message-list">
                    <div
                      v-for="message in selectedTicket?.messages ?? []"
                      :key="message.id"
                      class="message-row"
                      :class="{
                        'is-user': message.sender === 'user',
                        'is-agent': message.sender === 'agent',
                        'is-system': message.sender === 'system',
                      }"
                    >
                      <div class="message-bubble">
                        <div class="markdown-content markdown-inline" v-html="renderMarkdownToHtml(message.content)"></div>
                      </div>
                    </div>
                  </div>
                </div>

                <div class="agent-composer">
                  <div class="inline-actions agent-status-actions">
                    <button
                      class="secondary-button action-toggle-button action-toggle-button--accept"
                      :class="{ 'is-active': isAcceptActive() }"
                      :disabled="!selectedTicket"
                      @click="handleAccept"
                    >
                      接单
                    </button>
                    <button
                      class="secondary-button action-toggle-button"
                      :class="{ 'is-active': selectedTicket?.status === '处理中' }"
                      :disabled="!selectedTicket"
                      @click="handleStatus('处理中')"
                    >
                      处理中
                    </button>
                    <button
                      class="secondary-button action-toggle-button"
                      :class="{ 'is-active': selectedTicket?.status === '待用户反馈' }"
                      :disabled="!selectedTicket"
                      @click="handleStatus('待用户反馈')"
                    >
                      待用户反馈
                    </button>
                    <button
                      class="ghost-button action-toggle-button action-toggle-button--resolved"
                      :class="{ 'is-active': selectedTicket?.status === '已解决' }"
                      :disabled="!selectedTicket"
                      @click="handleStatus('已解决')"
                    >
                      已解决
                    </button>
                  </div>
                  <div class="input-toolbar">
                    <input
                      v-model="replyDraft"
                      class="input-control"
                      type="text"
                      placeholder="输入坐席回复内容..."
                      aria-label="输入回复"
                      :disabled="isReplying || !selectedTicket"
                      @keydown.enter.prevent="handleReply"
                    />
                    <button
                      class="primary-button"
                      :disabled="isReplying || !replyDraft.trim() || !selectedTicket"
                      @click="handleReply"
                    >
                      {{ isReplying ? '发送中...' : '发送回复' }}
                    </button>
                  </div>
                  <div class="agent-action-feedback" :style="{ color: actionTone }">
                    <span v-if="actionMessage" class="muted-text" :style="{ color: actionTone }">
                      {{ actionMessage }}
                    </span>
                  </div>
                </div>
              </div>
            </div>

            <div class="panel agent-side-tabs-panel">
              <div class="panel-body agent-side-tabs-body">
                <div class="agent-side-tabs-header">
                  <div class="inline-actions agent-side-tab-list" role="tablist" aria-label="智能辅助信息切换">
                    <button
                      type="button"
                      class="secondary-button agent-side-tab"
                      :class="{ 'is-active': activeSideTab === 'smartReply' }"
                      @click="activeSideTab = 'smartReply'"
                    >
                      智能辅助回复
                    </button>
                    <button
                      type="button"
                      class="secondary-button agent-side-tab"
                      :class="{ 'is-active': activeSideTab === 'smartCategory' }"
                      @click="activeSideTab = 'smartCategory'"
                    >
                      智能分类
                    </button>
                    <button
                      type="button"
                      class="secondary-button agent-side-tab"
                      :class="{ 'is-active': activeSideTab === 'knowledge' }"
                      @click="activeSideTab = 'knowledge'"
                    >
                      推荐知识
                    </button>
                  </div>
                </div>
                <div v-if="activeSideTab === 'smartReply'" class="agent-side-tab-action-row">
                  <button
                    type="button"
                    class="secondary-button"
                    style="min-height: 32px; padding: 0 12px"
                    :disabled="!selectedTicket?.smart_reply"
                    @click="handleCopySmartReply"
                  >
                    复制
                  </button>
                </div>

                <div class="panel-scroll agent-side-tabs-scroll">
                  <template v-if="activeSideTab === 'smartReply'">
                    <div class="soft-card agent-side-content-card">
                      <div
                        v-if="selectedTicket"
                        class="markdown-content markdown-inline"
                        v-html="renderMarkdownToHtml(selectedTicket.smart_reply)"
                      ></div>
                      <span v-else class="muted-text">请选择工单查看智能辅助回复。</span>
                    </div>
                    <div class="agent-copy-feedback">
                      <span v-if="copyFeedback" class="muted-text">{{ copyFeedback }}</span>
                    </div>
                  </template>

                  <template v-else-if="activeSideTab === 'smartCategory'">
                    <div v-if="selectedTicket" class="detail-list agent-side-meta-list">
                      <div class="soft-card">一级意图：{{ selectedTicket.intent_level1 }}</div>
                      <div class="soft-card">二级意图：{{ selectedTicket.intent_level2 }}</div>
                      <div class="soft-card">工单分类：{{ selectedTicket.category }}</div>
                    </div>
                    <div v-else class="muted-text">暂无智能分类信息。</div>
                  </template>

                  <template v-else>
                    <div v-if="selectedTicket" class="detail-list agent-knowledge-list">
                      <div
                        v-for="item in selectedTicket.recommended_knowledge"
                        :key="`${item.title}-${item.score}`"
                        class="soft-card"
                      >
                        <strong style="display: block; margin-bottom: 8px">{{ item.title }}</strong>
                        <div class="section-subtitle markdown-content markdown-inline" v-html="renderMarkdownToHtml(item.snippet)"></div>
                      </div>
                      <div v-if="!selectedTicket.recommended_knowledge.length" class="soft-card muted-text">暂无推荐知识</div>
                    </div>
                    <div v-else class="muted-text">请选择工单查看推荐知识。</div>
                  </template>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import AppShell from '@/components/AppShell.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import { ticketService, type TicketDetail, type TicketSummary } from '@/services/ticketService'
import { renderMarkdownToHtml } from '@/utils/markdown'

const tickets = ref<TicketSummary[]>([])
const selectedTicket = ref<TicketDetail | null>(null)
const activeFilter = ref<'all' | '待受理' | '处理中' | '待用户反馈'>('all')
const activeSideTab = ref<'smartReply' | 'smartCategory' | 'knowledge'>('smartReply')
const replyDraft = ref('')
const isReplying = ref(false)
const actionMessage = ref('')
const actionTone = ref('var(--color-muted)')
const copyFeedback = ref('')

const filteredTickets = computed(() => {
  if (activeFilter.value === 'all') {
    return tickets.value
  }
  return tickets.value.filter((ticket) => ticket.status === activeFilter.value)
})

async function loadTickets(preferredTicketId?: string) {
  const result = await ticketService.listTickets()
  tickets.value = result

  if (!result.length) {
    selectedTicket.value = null
    return
  }

  const activeTicketId =
    preferredTicketId && result.some((item) => item.id === preferredTicketId) ? preferredTicketId : result[0].id
  await selectTicket(activeTicketId)
}

async function selectTicket(ticketId: string) {
  selectedTicket.value = await ticketService.getTicket(ticketId)
}

async function handleAccept() {
  if (!selectedTicket.value) {
    return
  }
  selectedTicket.value = await ticketService.accept(selectedTicket.value.id)
  actionTone.value = 'var(--color-success)'
  actionMessage.value = '接单成功。'
  await loadTickets(selectedTicket.value.id)
}

async function handleStatus(status: string) {
  if (!selectedTicket.value) {
    return
  }
  selectedTicket.value = await ticketService.updateStatus(selectedTicket.value.id, status)
  actionTone.value = 'var(--color-success)'
  actionMessage.value = `工单状态已更新为「${status}」。`
  await loadTickets(selectedTicket.value.id)
}

async function handleReply() {
  if (!selectedTicket.value || !replyDraft.value.trim() || isReplying.value) {
    return
  }

  isReplying.value = true
  try {
    selectedTicket.value = await ticketService.reply(selectedTicket.value.id, replyDraft.value.trim())
    replyDraft.value = ''
    actionTone.value = 'var(--color-success)'
    actionMessage.value = '回复已发送。'
    await loadTickets(selectedTicket.value.id)
  } catch {
    actionTone.value = 'var(--color-danger)'
    actionMessage.value = '回复发送失败，请稍后重试。'
  } finally {
    isReplying.value = false
  }
}

async function handleCopySmartReply() {
  if (!selectedTicket.value?.smart_reply?.trim()) {
    copyFeedback.value = '暂无可复制内容'
    return
  }

  try {
    await navigator.clipboard.writeText(selectedTicket.value.smart_reply)
    copyFeedback.value = '已复制'
    window.setTimeout(() => {
      copyFeedback.value = ''
    }, 1800)
  } catch {
    copyFeedback.value = '复制失败'
  }
}

function formatDate(value: string) {
  return new Date(value).toLocaleString('zh-CN', { hour12: false })
}

function isAcceptActive() {
  return Boolean(selectedTicket.value?.assigned_agent_name) && selectedTicket.value?.status !== '待受理'
}

onMounted(async () => {
  await loadTickets()
})
</script>

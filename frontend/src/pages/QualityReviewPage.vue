<template>
  <AppShell title="质检端页面" subtitle="已解决工单复盘、AI 建议与人工最终评分">
    <div class="workbench-grid" style="grid-template-columns: 320px minmax(0, 1fr)">
      <section class="panel">
        <div class="panel-body">
          <div class="toolbar-row">
            <h3 class="section-title" style="margin-bottom: 0">已结束工单</h3>
            <span class="muted-text">{{ filteredTickets.length }} 条</span>
          </div>

          <div class="chip-list" style="margin: 12px 0 16px">
            <button type="button" class="mock-chip quick-question-chip filter-chip" :class="{ 'is-active': activeFilter === 'all' }" @click="activeFilter = 'all'">
              全部
            </button>
            <button
              type="button"
              class="mock-chip quick-question-chip filter-chip"
              :class="{ 'is-active': activeFilter === 'pending' }"
              @click="activeFilter = 'pending'"
            >
              待评分
            </button>
            <button
              type="button"
              class="mock-chip quick-question-chip filter-chip"
              :class="{ 'is-active': activeFilter === 'reviewed' }"
              @click="activeFilter = 'reviewed'"
            >
              已评分
            </button>
          </div>

          <div class="panel-scroll">
            <div
              v-for="ticket in filteredTickets"
              :key="ticket.id"
              class="soft-card review-list-card"
              :class="{ 'is-active': selectedTicket?.id === ticket.id }"
              @click="selectTicket(ticket.id)"
            >
              <div class="toolbar-row">
                <strong class="mono-text">{{ ticket.id }}</strong>
                <span class="review-badge" :class="ticket.review_status === '已评分' ? 'is-success' : 'is-warning'">
                  {{ ticket.review_status }}
                </span>
              </div>
              <p style="margin: 12px 0 8px; font-weight: 600">{{ ticket.title }}</p>
              <div class="detail-item">
                <span>{{ ticket.category }} / {{ ticket.priority }}</span>
                <span class="muted-text">{{ formatDate(ticket.resolved_at ?? ticket.updated_at) }}</span>
              </div>
              <div class="detail-item" style="margin-top: 8px">
                <span class="muted-text">AI {{ ticket.ai_score }} 分</span>
                <span class="muted-text">{{ ticket.final_score ? `人工 ${ticket.final_score} 分` : '待人工评分' }}</span>
              </div>
            </div>
            <div v-if="!filteredTickets.length" class="soft-card muted-text">暂无可质检工单</div>
          </div>
        </div>
      </section>

      <section class="split-card review-column-grid">
        <div class="page-stack review-left-stack">
          <div class="panel review-summary-panel">
            <div class="panel-body">
              <h3 class="section-title">工单摘要</h3>
              <div v-if="selectedTicket" class="detail-list">
                <div class="detail-item">
                  <span>标题</span>
                  <strong>{{ selectedTicket.title }}</strong>
                </div>
                <div class="detail-item">
                  <span>分类</span>
                  <strong>{{ selectedTicket.category }}</strong>
                </div>
                <div class="detail-item">
                  <span>关闭时间</span>
                  <strong>{{ formatDate(selectedTicket.resolved_at ?? selectedTicket.updated_at) }}</strong>
                </div>
                <div class="detail-item">
                  <span>处理人</span>
                  <strong>{{ selectedTicket.assigned_agent_name ?? '未分配' }}</strong>
                </div>
              </div>
              <div v-else class="muted-text">请选择左侧工单查看质检详情。</div>
            </div>
          </div>

          <section class="panel review-timeline-panel">
            <div class="panel-body">
              <h3 class="section-title">处理过程回放</h3>
              <div class="panel-scroll">
                <div v-if="selectedTicket" class="timeline">
                  <div
                    v-for="step in selectedTicket.timeline"
                    :key="step.id"
                    class="timeline-item"
                    :class="{ 'is-success': step.tone === 'success', 'is-warning': step.tone === 'warning' }"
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
                <div v-else class="muted-text">请选择工单查看处理过程。</div>
              </div>
            </div>
          </section>
        </div>

        <div class="page-stack review-right-stack">
          <div class="panel review-ai-panel">
            <div class="panel-body review-ai-panel-body">
              <h3 class="section-title">AI 智能质检建议</h3>
              <div v-if="selectedTicket" class="panel-scroll review-ai-scroll">
                <div class="soft-card review-score-card">
                  <div class="detail-item">
                    <span>AI 评分</span>
                    <strong class="score-number">{{ selectedTicket.ai_review.score }}</strong>
                  </div>
                  <p class="section-subtitle" style="margin-top: 10px">{{ selectedTicket.ai_review.comment }}</p>
                </div>
                <div class="detail-list" style="margin-top: 12px">
                  <div class="soft-card">
                    <strong style="display: block; margin-bottom: 8px">优点建议</strong>
                    <div class="review-insight-list">
                      <span v-for="item in selectedTicket.ai_review.strengths" :key="item" class="review-insight-chip is-success">
                        {{ item }}
                      </span>
                    </div>
                  </div>
                  <div class="soft-card">
                    <strong style="display: block; margin-bottom: 8px">风险提醒</strong>
                    <div class="review-insight-list">
                      <span v-for="item in selectedTicket.ai_review.risks" :key="item" class="review-insight-chip is-warning">
                        {{ item }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
              <div v-else class="muted-text">请选择工单查看 AI 质检建议。</div>
            </div>
          </div>

          <div class="panel review-manual-panel">
              <div class="panel-body">
                <h3 class="section-title">人工最终评分与评价</h3>
                <label class="field-group">
                  <span class="field-label">最终分数</span>
                  <input v-model="manualScore" class="input-control" type="number" min="0" max="100" />
                </label>
                <label class="field-group">
                  <span class="field-label">最终评价</span>
                  <textarea v-model="manualComment" class="textarea-control" placeholder="请输入人工最终评价"></textarea>
                </label>
                <div
                  v-if="toastVisible"
                  class="review-toast-inline"
                  :class="toastTone === 'success' ? 'is-success' : 'is-danger'"
                  role="status"
                  aria-live="polite"
                >
                  {{ toastMessage }}
                </div>
                <button class="primary-button" :disabled="isSubmitting || !selectedTicket" @click="handleSubmitReview">
                  {{ isSubmitting ? '提交中...' : '提交质检结果' }}
                </button>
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
import { reviewService, type ReviewDetail, type ReviewTicketSummary } from '@/services/reviewService'

const tickets = ref<ReviewTicketSummary[]>([])
const selectedTicket = ref<ReviewDetail | null>(null)
const activeFilter = ref<'all' | 'pending' | 'reviewed'>('all')
const manualScore = ref('90')
const manualComment = ref('')
const isSubmitting = ref(false)
const toastVisible = ref(false)
const toastMessage = ref('')
const toastTone = ref<'success' | 'danger'>('success')
let toastTimer: number | null = null

const filteredTickets = computed(() => {
  if (activeFilter.value === 'pending') {
    return tickets.value.filter((ticket) => ticket.review_status === '待评分')
  }
  if (activeFilter.value === 'reviewed') {
    return tickets.value.filter((ticket) => ticket.review_status === '已评分')
  }
  return tickets.value
})

async function loadTickets(preferredTicketId?: string) {
  const result = await reviewService.listTickets()
  tickets.value = result
  if (!result.length) {
    selectedTicket.value = null
    return
  }
  const nextId = preferredTicketId && result.some((item) => item.id === preferredTicketId) ? preferredTicketId : result[0].id
  await selectTicket(nextId)
}

async function selectTicket(ticketId: string) {
  selectedTicket.value = await reviewService.getTicket(ticketId)
  manualScore.value = String(selectedTicket.value.final_score ?? selectedTicket.value.ai_review.score)
  manualComment.value = selectedTicket.value.final_comment || selectedTicket.value.ai_review.comment
}

async function handleSubmitReview() {
  if (!selectedTicket.value || isSubmitting.value) {
    return
  }

  isSubmitting.value = true
  try {
    selectedTicket.value = await reviewService.submit(selectedTicket.value.id, {
      final_score: Number(manualScore.value),
      final_comment: manualComment.value.trim(),
    })
    await loadTickets(selectedTicket.value.id)
    showToast('质检结果已提交。', 'success')
  } catch {
    showToast('提交失败，请稍后重试。', 'danger')
  } finally {
    isSubmitting.value = false
  }
}

function showToast(message: string, tone: 'success' | 'danger') {
  toastMessage.value = message
  toastTone.value = tone
  toastVisible.value = true

  if (toastTimer) {
    window.clearTimeout(toastTimer)
  }

  toastTimer = window.setTimeout(() => {
    toastVisible.value = false
  }, 2200)
}

function formatDate(value?: string | null) {
  if (!value) {
    return '-'
  }
  return new Date(value).toLocaleString('zh-CN', { hour12: false })
}

onMounted(async () => {
  await loadTickets()
})
</script>

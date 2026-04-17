<template>
  <AppShell title="数据看板" subtitle="服务结果、AI 效果与质量数据单屏复盘" :allow-page-scroll="true">
    <div class="page-stack dashboard-page-stack">
      <div v-if="errorMessage" class="soft-card" style="border-color: rgba(239, 68, 68, 0.28)">
        <strong style="display: block; margin-bottom: 6px; color: var(--color-danger)">看板加载失败</strong>
        <p class="muted-text" style="margin: 0">{{ errorMessage }}</p>
      </div>

      <section class="dashboard-summary-section">
        <div class="panel dashboard-summary-shell">
          <div class="panel-body dashboard-summary-shell-body">
            <div class="dashboard-summary-shell-header">
              <div class="dashboard-summary-shell-meta">
                <span class="status-badge is-primary">数据已聚合</span>
                <div>
                  <h3 class="section-title" style="margin-bottom: 4px">客服运营全景概览</h3>
                  <p class="section-subtitle">1 个主指标配合 6 个次指标，首屏优先展示关键概览。</p>
                </div>
              </div>
              <div class="dashboard-summary-shell-actions">
                <span class="muted-text">最近刷新：{{ lastUpdatedText }}</span>
                <button class="secondary-button" :disabled="isLoading" @click="handleRefresh">
                  {{ isLoading ? '刷新中...' : '刷新看板' }}
                </button>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="dashboard-summary-cards">
        <div class="dashboard-summary-layout">
          <article class="dashboard-summary-main">
            <div class="dashboard-summary-main-body">
              <div class="dashboard-kpi-header">
                <p class="dashboard-kpi-label">{{ dashboardMainKpi.label }}</p>
                <span class="dashboard-kpi-chip">主指标</span>
              </div>
              <div class="dashboard-main-kpi-summary">
                <div>
                  <div class="dashboard-kpi-value">{{ dashboardMainKpi.value }}</div>
                  <p class="dashboard-kpi-hint">{{ dashboardMainKpi.hint }}</p>
                </div>
              </div>
              <div class="dashboard-main-kpi-facts">
                <div v-for="item in mainKpiFacts" :key="item.label" class="dashboard-main-kpi-fact">
                  <span class="dashboard-main-kpi-fact-label">{{ item.label }}</span>
                  <strong>{{ item.value }}</strong>
                </div>
              </div>
            </div>
          </article>

          <div class="dashboard-summary-side-grid">
            <article
              v-for="item in dashboardSideKpis"
              :key="item.label"
              class="dashboard-summary-card"
              :class="`is-${item.accent}`"
            >
              <div class="dashboard-summary-card-body">
                <div class="dashboard-kpi-header">
                  <p class="dashboard-kpi-label">{{ item.label }}</p>
                  <span class="dashboard-kpi-dot" />
                </div>
                <div class="dashboard-side-kpi-value">{{ item.value }}</div>
                <p class="dashboard-kpi-hint">{{ item.hint }}</p>
              </div>
            </article>
          </div>
        </div>
      </section>

      <section class="dashboard-grid">
        <article class="panel dashboard-top-panel">
          <div class="panel-body">
            <div class="dashboard-panel-header">
              <div>
                <h3 class="section-title" style="margin-bottom: 4px">工单量与 AI 直答率趋势</h3>
                <p class="section-subtitle">按日观察服务压力与 AI 直接闭环能力变化</p>
              </div>
              <span class="muted-text">{{ isLoading ? '加载中...' : '近 7 天' }}</span>
            </div>
            <div class="dashboard-trend-legend">
              <span class="dashboard-legend-item">
                <span class="dashboard-legend-dot is-primary" />
                工单量
              </span>
              <span class="dashboard-legend-item">
                <span class="dashboard-legend-dot is-secondary" />
                AI 直答率
              </span>
            </div>
            <div class="dashboard-card-scroll dashboard-chart-scroll">
              <div class="dashboard-svg-chart-shell">
                <svg
                  v-if="trendChart.items.length"
                  class="dashboard-svg-chart"
                  viewBox="0 0 720 240"
                  preserveAspectRatio="none"
                  aria-label="工单量与 AI 直答率趋势图"
                  role="img"
                >
                  <defs>
                    <linearGradient id="dashboard-bar-gradient" x1="0" y1="0" x2="0" y2="1">
                      <stop offset="0%" stop-color="#2563eb" />
                      <stop offset="100%" stop-color="#3b82f6" />
                    </linearGradient>
                  </defs>
                  <line
                    v-for="line in trendChart.gridLines"
                    :key="`grid-${line.y}`"
                    x1="20"
                    :y1="line.y"
                    x2="700"
                    :y2="line.y"
                    class="dashboard-svg-grid"
                  />
                  <rect
                    v-for="item in trendChart.items"
                    :key="`bar-${item.label}`"
                    :x="item.barX"
                    :y="item.barY"
                    :width="item.barWidth"
                    :height="item.barHeight"
                    rx="8"
                    class="dashboard-svg-bar"
                  />
                  <polyline
                    :points="trendChart.linePoints"
                    class="dashboard-svg-line"
                  />
                  <circle
                    v-for="item in trendChart.items"
                    :key="`point-${item.label}`"
                    :cx="item.pointX"
                    :cy="item.pointY"
                    r="5"
                    class="dashboard-svg-point"
                  />
                </svg>
              </div>
              <div class="dashboard-chart-label-row">
                <div v-for="item in trendChart.items" :key="item.label" class="dashboard-chart-label-item">
                  <div class="bar-label">{{ item.label }}</div>
                  <div class="muted-text dashboard-bar-meta">
                    {{ item.ticketCount }} 单 / {{ item.aiDirectRateText }}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </article>

        <article class="panel dashboard-top-panel">
          <div class="panel-body">
            <div class="dashboard-panel-header">
              <div>
                <h3 class="section-title" style="margin-bottom: 4px">各分类工单量对比</h3>
                <p class="section-subtitle">帮助快速识别当前服务热点问题类型</p>
              </div>
              <span class="muted-text">Top {{ categoryBars.length }}</span>
            </div>
            <div class="horizontal-bars dashboard-card-scroll">
              <div v-for="(item, index) in categoryBars" :key="item.label" class="dashboard-category-row">
                <div class="toolbar-row" style="margin-bottom: 8px">
                  <div class="dashboard-category-label">
                    <span class="dashboard-rank-badge">{{ index + 1 }}</span>
                    <span>{{ item.label }}</span>
                  </div>
                  <span class="muted-text">{{ item.count }} 单 / {{ item.percentageText }}</span>
                </div>
                <div class="horizontal-track">
                  <div class="horizontal-fill" :style="{ width: item.width }" />
                </div>
              </div>
            </div>
          </div>
        </article>

        <article class="panel">
          <div class="panel-body">
            <div class="dashboard-panel-header">
              <div>
                <h3 class="section-title" style="margin-bottom: 4px">低置信度问题</h3>
                <p class="section-subtitle">优先关注理解不足、需补知识或需人工兜底的高风险问题</p>
              </div>
              <span class="muted-text">{{ lowConfidenceItems.length }} 条待关注</span>
            </div>
            <div v-if="lowConfidenceItems.length" class="detail-list dashboard-risk-list dashboard-card-scroll">
              <div v-for="item in lowConfidenceItems" :key="item.ticket_id" class="risk-card dashboard-risk-card">
                <div class="toolbar-row" style="margin-bottom: 10px; align-items: flex-start">
                  <span class="status-badge is-warning">{{ item.ticket_id }}</span>
                  <span class="dashboard-risk-score">置信度 {{ item.confidence.toFixed(2) }}</span>
                </div>
                <strong class="dashboard-risk-title">{{ item.question }}</strong>
                <div class="detail-item">
                  <span class="muted-text">{{ item.category }}</span>
                  <span class="muted-text">{{ item.status }}</span>
                </div>
              </div>
            </div>
            <div v-else class="muted-text">暂无低置信度问题。</div>
          </div>
        </article>

        <article class="panel">
          <div class="panel-body dashboard-mix-panel">
            <div class="dashboard-panel-header">
              <div>
                <h3 class="section-title" style="margin-bottom: 4px">状态结构与质检分布</h3>
                <p class="section-subtitle">结合工单推进状态与质检评分观察服务健康度</p>
              </div>
              <span class="muted-text">{{ statusSummaryText }}</span>
            </div>
            <div class="dashboard-status-review-grid dashboard-card-scroll">
              <div class="soft-card dashboard-status-card">
                <div class="toolbar-row">
                  <strong>工单状态占比</strong>
                  <span class="muted-text">实时结构</span>
                </div>
                <div v-if="statusDistribution.length" class="dashboard-status-list">
                  <div v-for="item in statusDistribution" :key="item.label" class="dashboard-status-row">
                    <div class="toolbar-row" style="margin-bottom: 6px">
                      <span>{{ item.label }}</span>
                      <span class="muted-text">{{ item.count }} 单 / {{ formatPercent(item.percentage) }}</span>
                    </div>
                    <div class="horizontal-track">
                      <div
                        class="horizontal-fill"
                        :style="{
                          width: `${Math.max(item.percentage, item.count > 0 ? 8 : 0)}%`,
                          background: statusColorMap[item.label] ?? 'var(--color-primary)',
                        }"
                      />
                    </div>
                  </div>
                </div>
                <div v-else class="muted-text" style="margin-top: 14px">暂无状态分布数据。</div>
              </div>

              <div class="dashboard-review-card-list">
                <div class="dashboard-review-summary">
                  <strong>质检评分分布</strong>
                  <span class="muted-text">{{ reviewDistributionTotal }} 单进入评分池</span>
                </div>
                <div class="score-card-row dashboard-score-card-row">
                  <div v-for="item in reviewDistribution" :key="item.label" class="score-card dashboard-score-card">
                    <strong>{{ item.label }}</strong>
                    <p class="section-subtitle">{{ item.count }} 单 / {{ formatPercent(item.percentage) }}</p>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </article>
      </section>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import AppShell from '@/components/AppShell.vue'
import {
  dashboardService,
  type DashboardCategory,
  type DashboardKpi,
  type DashboardLowConfidenceItem,
  type DashboardScoreBand,
  type DashboardStatusDistributionItem,
  type DashboardSummary,
  type DashboardTrend,
} from '@/services/dashboardService'

const isLoading = ref(false)
const errorMessage = ref('')
const summary = ref<DashboardSummary | null>(null)
const trends = ref<DashboardTrend[]>([])
const categories = ref<DashboardCategory[]>([])
const lowConfidenceItems = ref<DashboardLowConfidenceItem[]>([])
const lastUpdatedAt = ref('')

const statusColorMap: Record<string, string> = {
  待受理: 'var(--color-warning)',
  处理中: 'var(--color-primary)',
  待用户反馈: 'var(--color-success)',
  已解决: '#10b981',
}

const dashboardMainKpi = computed<DashboardKpi>(() => {
  return (
    summary.value?.main_kpi ?? {
      label: '转人工率',
      value: '--',
      hint: isLoading.value ? '数据加载中...' : '暂无数据',
      accent: 'primary',
    }
  )
})

const dashboardSideKpis = computed<DashboardKpi[]>(() => summary.value?.side_kpis ?? [])

const mainKpiFacts = computed(() => {
  const ticketCount = dashboardSideKpis.value.find((item) => item.label === '工单总量')?.value ?? '--'
  const directRate = dashboardSideKpis.value.find((item) => item.label === 'AI 直达率')?.value ?? '--'
  const riskCount = String(lowConfidenceItems.value.length)

  return [
    { label: '工单总量', value: ticketCount },
    { label: 'AI 直达率', value: directRate },
    { label: '低置信度池', value: riskCount },
  ]
})

const trendChart = computed(() => {
  const chartWidth = 720
  const chartHeight = 240
  const paddingTop = 20
  const paddingRight = 20
  const paddingBottom = 16
  const paddingLeft = 20
  const innerWidth = chartWidth - paddingLeft - paddingRight
  const innerHeight = chartHeight - paddingTop - paddingBottom
  const count = Math.max(trends.value.length, 1)
  const stepWidth = innerWidth / count
  const groupWidth = Math.min(48, stepWidth * 0.46)
  const barWidth = Math.max(14, groupWidth * 0.56)
  const maxTicketCount = Math.max(...trends.value.map((item) => item.ticket_count), 1)

  const items = trends.value.map((item, index) => {
    const centerX = paddingLeft + stepWidth * index + stepWidth / 2
    const barHeight = item.ticket_count > 0 ? Math.max(18, (item.ticket_count / maxTicketCount) * innerHeight) : 0
    const barY = paddingTop + innerHeight - barHeight
    const rateHeight = innerHeight - (item.ai_direct_rate / 100) * innerHeight
    return {
      label: item.label,
      ticketCount: item.ticket_count,
      aiDirectRateText: formatPercent(item.ai_direct_rate),
      barX: centerX - barWidth / 2,
      barY,
      barWidth,
      barHeight,
      pointX: centerX,
      pointY: paddingTop + rateHeight,
    }
  })

  const gridLines = [0, 0.5, 1].map((ratio) => ({
    y: paddingTop + innerHeight * ratio,
  }))

  return {
    items,
    gridLines,
    linePoints: items.map((item) => `${item.pointX},${item.pointY}`).join(' '),
  }
})

const categoryBars = computed(() =>
  categories.value.map((item) => ({
    label: item.label,
    width: `${Math.max(item.percentage, item.count > 0 ? 8 : 0)}%`,
    count: item.count,
    percentageText: formatPercent(item.percentage),
  })),
)

const statusDistribution = computed<DashboardStatusDistributionItem[]>(
  () => summary.value?.status_distribution ?? [],
)

const reviewDistribution = computed<DashboardScoreBand[]>(() => summary.value?.review_distribution ?? [])
const reviewDistributionTotal = computed(() =>
  reviewDistribution.value.reduce((total, item) => total + item.count, 0),
)

const statusSummaryText = computed(() => {
  if (!statusDistribution.value.length) {
    return '暂无数据'
  }

  const topItem = [...statusDistribution.value].sort((a, b) => b.count - a.count)[0]
  return `${topItem.label} 占比最高`
})

const lastUpdatedText = computed(() => {
  if (!lastUpdatedAt.value) {
    return isLoading.value ? '加载中...' : '尚未刷新'
  }

  return new Date(lastUpdatedAt.value).toLocaleString('zh-CN', { hour12: false })
})

function formatPercent(value: number) {
  return `${value.toFixed(1)}%`
}

async function loadDashboard() {
  isLoading.value = true
  errorMessage.value = ''
  try {
    const [summaryData, trendData, categoryData, lowConfidenceData] = await Promise.all([
      dashboardService.getSummary(),
      dashboardService.getTrends(),
      dashboardService.getCategories(),
      dashboardService.getLowConfidenceItems(),
    ])
    summary.value = summaryData
    trends.value = trendData
    categories.value = categoryData
    lowConfidenceItems.value = lowConfidenceData
    lastUpdatedAt.value = new Date().toISOString()
  } catch (error) {
    const message = error instanceof Error ? error.message : '请检查后端服务是否正常'
    errorMessage.value = message
  } finally {
    isLoading.value = false
  }
}

async function handleRefresh() {
  await loadDashboard()
}

onMounted(async () => {
  await loadDashboard()
})
</script>

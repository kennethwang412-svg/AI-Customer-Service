<template>
  <AppShell title="知识库页面" subtitle="Markdown 上传、统一 SQLite 入库与可视化预览">
    <div class="workbench-grid" style="grid-template-columns: 220px minmax(0, 1fr)">
      <section class="panel">
        <div class="panel-body">
          <h3 class="section-title">统一知识库存储</h3>
          <div class="soft-card">
            <p class="section-subtitle">当前前台统一展示为 SQLite 知识库，不区分内部存储实现细节。</p>
          </div>

          <div class="page-stack" style="margin-top: 16px">
            <div class="soft-card">
              <strong>标签筛选</strong>
              <div class="chip-list" style="margin-top: 10px">
                <span v-for="tag in filterTags" :key="tag" class="mock-chip">{{ tag }}</span>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section class="page-stack">
        <div class="panel">
          <div class="panel-body">
            <div class="toolbar-row">
              <div>
                <h3 class="section-title">上传 Markdown 文档</h3>
                <p class="section-subtitle">支持选择本地 `.md` 测试文档，上传后进入解析与切片流程。</p>
              </div>
              <button class="primary-button" :disabled="isUploading" @click="triggerFileSelect">
                {{ isUploading ? '上传中...' : '选择 Markdown 文件' }}
              </button>
            </div>
            <input
              ref="fileInputRef"
              type="file"
              accept=".md,text/markdown"
              style="display: none"
              @change="handleFileChange"
            />
            <p
              v-if="uploadMessage"
              :style="{
                margin: '12px 0 0',
                color: uploadMessageTone === 'error' ? 'var(--color-danger)' : 'var(--color-success)',
              }"
            >
              {{ uploadMessage }}
            </p>
          </div>
        </div>

        <div class="panel">
          <div class="panel-body">
            <div class="knowledge-stats-row">
              <div class="knowledge-stat-card">
                <span class="status-badge is-primary">文档总数</span>
                <strong class="knowledge-stat-value">{{ stats.total }}</strong>
              </div>
              <div class="knowledge-stat-card">
                <StatusBadge text="处理中" />
                <strong class="knowledge-stat-value">{{ stats.processing }}</strong>
              </div>
              <div class="knowledge-stat-card">
                <StatusBadge text="已完成" />
                <strong class="knowledge-stat-value">{{ stats.completed }}</strong>
              </div>
              <div class="knowledge-stat-card">
                <StatusBadge text="失败" />
                <strong class="knowledge-stat-value">{{ stats.failed }}</strong>
              </div>
            </div>
          </div>
        </div>

        <div class="knowledge-content-grid">
          <section class="panel">
            <div class="panel-body" style="min-height: 0">
              <div class="toolbar-row">
                <h3 class="section-title" style="margin-bottom: 0">文档列表</h3>
                <span class="muted-text">已接入后端数据</span>
              </div>
              <div class="panel-scroll knowledge-document-scroll">
                <div class="document-grid">
                  <article
                    v-for="doc in documents"
                    :key="doc.id"
                    class="document-card"
                    :style="{
                      cursor: 'pointer',
                      borderColor: selectedDocument?.id === doc.id ? 'var(--color-primary)' : 'var(--color-border)',
                      background: selectedDocument?.id === doc.id ? '#f8fbff' : '#fff',
                    }"
                    @click="handleSelectDocument(doc.id)"
                  >
                    <div class="toolbar-row">
                      <StatusBadge :text="doc.status" />
                      <span class="mono-text muted-text">{{ doc.id }}</span>
                    </div>
                    <h4 class="document-title">{{ doc.title }}</h4>
                    <div class="chip-list">
                      <span v-for="tag in doc.tags" :key="tag" class="mock-chip">{{ tag }}</span>
                    </div>
                    <div class="document-meta">
                      <span>上传人：{{ doc.uploader }}</span>
                      <span>上传时间：{{ formatDate(doc.uploaded_at) }}</span>
                      <span>Chunk 数：{{ doc.chunk_count }}</span>
                    </div>
                  </article>
                </div>
              </div>
            </div>
          </section>

          <section class="page-stack knowledge-side-stack" style="min-height: 0">
            <div class="panel" style="flex: 1; min-height: 0">
              <div class="panel-body" style="min-height: 0">
                <div class="sidebar-tabs" role="tablist" aria-label="文档侧栏标签" style="margin-bottom: 14px">
                  <button
                    type="button"
                    class="sidebar-tab"
                    :class="{ 'is-active': activeSideTab === 'detail' }"
                    role="tab"
                    :aria-selected="activeSideTab === 'detail'"
                    @click="activeSideTab = 'detail'"
                  >
                    文档详情
                  </button>
                  <button
                    type="button"
                    class="sidebar-tab"
                    :class="{ 'is-active': activeSideTab === 'chunks' }"
                    role="tab"
                    :aria-selected="activeSideTab === 'chunks'"
                    @click="activeSideTab = 'chunks'"
                  >
                    片段预览
                  </button>
                </div>
                <div class="panel-scroll">
                  <div v-if="activeSideTab === 'detail'" class="detail-list">
                    <div class="soft-card knowledge-detail-card knowledge-detail-hero">
                      <span class="knowledge-detail-caption">文档名称</span>
                      <strong class="knowledge-detail-title">
                        {{ selectedDocument?.title ?? '暂无数据' }}
                      </strong>
                    </div>

                    <div class="soft-card knowledge-detail-card">
                      <div class="knowledge-detail-row">
                        <span class="knowledge-detail-label">处理状态</span>
                        <div class="knowledge-detail-inline">
                          <StatusBadge :text="selectedDocument?.status ?? '暂无数据'" />
                        </div>
                      </div>
                      <div class="knowledge-detail-row">
                        <span class="knowledge-detail-label">Chunk 数</span>
                        <strong class="knowledge-detail-value">{{ selectedDocument?.chunk_count ?? 0 }}</strong>
                      </div>
                      <div class="knowledge-detail-row">
                        <span class="knowledge-detail-label">上传人</span>
                        <strong class="knowledge-detail-value">
                          {{ selectedDocument?.uploader ?? '暂无数据' }}
                        </strong>
                      </div>
                      <div class="knowledge-detail-row">
                        <span class="knowledge-detail-label">上传时间</span>
                        <strong class="knowledge-detail-value knowledge-detail-time">
                          {{ selectedDocument ? formatDate(selectedDocument.uploaded_at) : '暂无数据' }}
                        </strong>
                      </div>
                    </div>

                    <div class="soft-card knowledge-detail-card">
                      <strong style="display: block; margin-bottom: 10px">标签</strong>
                      <div class="chip-list">
                        <span v-for="tag in selectedDocument?.tags ?? []" :key="tag" class="mock-chip">
                          {{ tag }}
                        </span>
                        <span v-if="!selectedDocument?.tags?.length" class="muted-text">暂无标签</span>
                      </div>
                    </div>
                  </div>

                  <div v-else class="detail-list">
                    <div
                      v-for="chunk in selectedDocument?.chunks ?? []"
                      :key="chunk.id"
                      class="soft-card"
                      style="line-height: 1.7"
                    >
                      <strong style="display: block; margin-bottom: 8px">
                        chunk_{{ chunk.chunk_index }}
                      </strong>
                      <div class="markdown-content markdown-inline" v-html="renderMarkdownToHtml(chunk.content)"></div>
                    </div>
                    <div v-if="!selectedDocument?.chunks?.length" class="soft-card">暂无片段预览</div>
                  </div>
                </div>
              </div>
            </div>
          </section>
        </div>
      </section>
    </div>
  </AppShell>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'

import AppShell from '@/components/AppShell.vue'
import StatusBadge from '@/components/StatusBadge.vue'
import { renderMarkdownToHtml } from '@/utils/markdown'
import { useAuthStore } from '@/stores/useAuthStore'
import {
  knowledgeService,
  type KnowledgeDocument,
  type KnowledgeDocumentDetail,
  type KnowledgeStats,
} from '@/services/knowledgeService'

const authStore = useAuthStore()
const fileInputRef = ref<HTMLInputElement | null>(null)
const documents = ref<KnowledgeDocument[]>([])
const selectedDocument = ref<KnowledgeDocumentDetail | null>(null)
const activeSideTab = ref<'detail' | 'chunks'>('detail')
const isUploading = ref(false)
const uploadMessage = ref('')
const uploadMessageTone = ref<'success' | 'error'>('success')
const stats = ref<KnowledgeStats>({
  total: 0,
  processing: 0,
  completed: 0,
  failed: 0,
})

const filterTags = computed(() => {
  const tags = new Set<string>()
  documents.value.forEach((doc) => doc.tags.forEach((tag) => tags.add(tag)))
  return Array.from(tags)
})

async function loadDocuments(preferredDocumentId?: string) {
  const result = await knowledgeService.listDocuments()
  documents.value = result.documents
  stats.value = result.stats

  if (result.documents.length > 0) {
    const activeDocumentId =
      preferredDocumentId && result.documents.some((doc) => doc.id === preferredDocumentId)
        ? preferredDocumentId
        : result.documents[0].id
    await handleSelectDocument(activeDocumentId)
  } else {
    selectedDocument.value = null
  }
}

async function handleSelectDocument(documentId: string) {
  selectedDocument.value = await knowledgeService.getDocument(documentId)
}

function triggerFileSelect() {
  if (isUploading.value) {
    return
  }
  fileInputRef.value?.click()
}

async function uploadFile(file: File) {
  isUploading.value = true
  uploadMessage.value = ''

  const uploader = authStore.currentUser?.name ?? '管理员'
  try {
    const content = await file.text()
    const uploadedDocument = await knowledgeService.uploadDocument({
      title: file.name,
      uploader,
      tags: ['真实上传', '测试文档'],
      content,
    })
    await loadDocuments(uploadedDocument.id)
    uploadMessageTone.value = 'success'
    uploadMessage.value = `文档已上传并完成解析：${uploadedDocument.title}`
  } catch {
    uploadMessageTone.value = 'error'
    uploadMessage.value = '文档上传失败，请确认文件格式为 .md 且后端服务正常。'
  } finally {
    isUploading.value = false
  }
}

async function handleFileChange(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  target.value = ''

  if (!file) {
    return
  }

  if (!file.name.toLowerCase().endsWith('.md')) {
    uploadMessageTone.value = 'error'
    uploadMessage.value = '当前仅支持上传 .md Markdown 文档。'
    return
  }

  await uploadFile(file)
}

function formatDate(value: string) {
  return new Date(value).toLocaleString('zh-CN', { hour12: false })
}

onMounted(async () => {
  await loadDocuments()
})
</script>

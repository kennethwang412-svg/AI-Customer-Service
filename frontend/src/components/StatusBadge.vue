<template>
  <span class="status-badge" :class="badgeClass">{{ text }}</span>
</template>

<script setup lang="ts">
import { computed } from 'vue'

const props = defineProps<{
  text: string
}>()

const badgeClass = computed(() => {
  if (props.text.includes('已完成') || props.text.includes('已解决')) return 'is-success'
  if (props.text.includes('处理中') || props.text.includes('待用户反馈')) return 'is-warning'
  if (props.text.includes('失败') || props.text.includes('已取消')) return 'is-danger'
  if (props.text.includes('待受理') || props.text.includes('已受理')) return 'is-primary'
  return ''
})
</script>

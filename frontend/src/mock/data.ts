import type {
  ChatMessage,
  DocumentCardItem,
  KPIItem,
  MockUser,
  NavItem,
  TicketSummary,
  TimelineStep,
} from '@/types/app'

const employeeNav: NavItem[] = [{ label: '员工端', route: '/employee' }]
const agentNav: NavItem[] = [{ label: '坐席端', route: '/agent' }]
const qualityNav: NavItem[] = [{ label: '质检端', route: '/quality' }]
const adminNav: NavItem[] = [
  { label: '员工端', route: '/employee' },
  { label: '坐席端', route: '/agent' },
  { label: '质检端', route: '/quality' },
  { label: '知识库', route: '/knowledge' },
  { label: '数据看板', route: '/dashboard' },
]

export const mockUsers: MockUser[] = [
  {
    id: 'u-employee',
    name: '李晓彤',
    role: 'employee',
    roleLabel: '员工',
    department: '华东销售部',
    navItems: employeeNav,
    homeRoute: '/employee',
  },
  {
    id: 'u-agent',
    name: '张晨',
    role: 'agent',
    roleLabel: '坐席',
    department: 'IT 服务台',
    navItems: agentNav,
    homeRoute: '/agent',
  },
  {
    id: 'u-quality',
    name: '陈敏',
    role: 'quality',
    roleLabel: '质检',
    department: '服务质量组',
    navItems: qualityNav,
    homeRoute: '/quality',
  },
  {
    id: 'u-admin',
    name: '王楠',
    role: 'admin',
    roleLabel: '管理员',
    department: '平台运营部',
    navItems: adminNav,
    homeRoute: '/dashboard',
  },
]

export const quickQuestions = [
  '安装失败怎么办？',
  '入职新员工怎么领设备？',
  'VPN 连不上公司网怎么办？',
]

export const historyConversations = [
  '[Mock] Outlook 打不开，今天 09:18',
  '[Mock] 申请安装 Postman，昨天 16:42',
  '[Mock] 离职设备回收流程，本周一 14:06',
]

export const closedTickets = [
  '[Mock] TK-20260314-001 软件许可证续费',
  '[Mock] TK-20260313-014 VPN 权限开通',
  '[Mock] TK-20260311-008 新员工设备申请',
]

export const employeeMessages: ChatMessage[] = [
  {
    id: 'm1',
    sender: 'user',
    content: '[Mock] VPN 连不上公司网，提示远程访问被拒绝。',
  },
  {
    id: 'm2',
    sender: 'assistant',
    content: '[Mock] 已识别为网络权限问题。请先确认你当前使用的是公司账号登录，并补充报错发生时间。',
    meta: '[Mock] 意图识别：权限问题 / 网络权限',
  },
  {
    id: 'm3',
    sender: 'user',
    content: '[Mock] 今天早上开始的，公司账号没变。',
  },
  {
    id: 'm4',
    sender: 'assistant',
    content:
      '[Mock] 根据《VPN 使用手册》，建议先执行 1.重新同步账号权限 2.检查 MFA 是否过期 3.重新连接客户端。',
    meta: '[Mock] 置信度 0.86',
  },
]

export const ticketList: TicketSummary[] = [
  {
    id: '[Mock] TK-20260314-021',
    title: '[Mock] VPN 远程访问被拒绝',
    priority: '[Mock] 高',
    status: '待受理',
    updatedAt: '[Mock] 5 分钟前',
  },
  {
    id: '[Mock] TK-20260314-017',
    title: '[Mock] Outlook 打不开',
    priority: '[Mock] 中',
    status: '处理中',
    updatedAt: '[Mock] 12 分钟前',
  },
  {
    id: '[Mock] TK-20260313-042',
    title: '[Mock] 新员工设备申请',
    priority: '[Mock] 中',
    status: '待用户反馈',
    updatedAt: '[Mock] 30 分钟前',
  },
]

export const agentConversation: ChatMessage[] = [
  {
    id: 'a1',
    sender: 'user',
    content: '[Mock] VPN 连不上公司网，提示远程访问被拒绝。',
  },
  {
    id: 'a2',
    sender: 'system',
    content: '[Mock] 系统摘要：识别为网络权限问题，已命中 VPN 使用手册与账号权限开通标准流程。',
  },
  {
    id: 'a3',
    sender: 'agent',
    content: '[Mock] 已收到，我先帮你检查账号状态和 MFA 有效期。',
  },
]

export const agentTimeline: TimelineStep[] = [
  {
    id: 't1',
    title: '[Mock] 工单创建',
    time: '[Mock] 09:12',
    description: '[Mock] 员工从 AI 对话转人工，系统写入意图和会话摘要。',
  },
  {
    id: 't2',
    title: '[Mock] 坐席接单',
    time: '[Mock] 09:16',
    description: '[Mock] 张晨已接单，状态更新为处理中。',
    tone: 'success',
  },
  {
    id: 't3',
    title: '[Mock] 等待员工反馈',
    time: '[Mock] 09:22',
    description: '[Mock] 已向员工索取 MFA 截图与报错时间。',
    tone: 'warning',
  },
]

export const reviewTimeline: TimelineStep[] = [
  {
    id: 'r1',
    title: '[Mock] 员工提问',
    time: '[Mock] 03-12 14:03',
    description: '[Mock] 反馈 Word 崩溃，无法打开文档。',
  },
  {
    id: 'r2',
    title: '[Mock] AI 转人工',
    time: '[Mock] 03-12 14:06',
    description: '[Mock] 因信息不足触发转人工，系统自动附带上下文摘要。',
  },
  {
    id: 'r3',
    title: '[Mock] 坐席排查',
    time: '[Mock] 03-12 14:18',
    description: '[Mock] 指导员工清理加载项并回滚最近更新。',
    tone: 'success',
  },
  {
    id: 'r4',
    title: '[Mock] 工单关闭',
    time: '[Mock] 03-12 14:40',
    description: '[Mock] 员工确认恢复正常，工单关闭。',
    tone: 'success',
  },
]

export const knowledgeDocuments: DocumentCardItem[] = [
  {
    id: '[Mock] DOC-018',
    title: '[Mock] VPN-远程接入说明.md',
    status: '已完成',
    uploader: '[Mock] 李婷',
    uploadedAt: '[Mock] 2026-03-14 09:30',
    tags: ['[Mock] 网络权限', '[Mock] VPN'],
    chunkCount: 18,
  },
  {
    id: '[Mock] DOC-022',
    title: '[Mock] 新员工设备领取流程.md',
    status: '处理中',
    uploader: '[Mock] 张帆',
    uploadedAt: '[Mock] 2026-03-14 10:05',
    tags: ['[Mock] 设备申请', '[Mock] 入职'],
    chunkCount: 11,
  },
  {
    id: '[Mock] DOC-031',
    title: '[Mock] 软件许可证续费FAQ.md',
    status: '失败',
    uploader: '[Mock] 王楠',
    uploadedAt: '[Mock] 2026-03-13 17:42',
    tags: ['[Mock] 软件申请', '[Mock] FAQ'],
    chunkCount: 9,
  },
]

export const dashboardMainKpi: KPIItem = {
  label: '[Mock] 转人工率',
  value: '21.8%',
  hint: '[Mock] 较上周下降 3.4%',
  accent: 'primary',
}

export const dashboardSideKpis: KPIItem[] = [
  { label: '[Mock] 工单总量', value: '1,284', hint: '[Mock] 较昨日 +120', accent: 'primary' },
  { label: '[Mock] AI 直达率', value: '63.4%', hint: '[Mock] 稳定提升', accent: 'success' },
  { label: '[Mock] 知识命中率', value: '78.2%', hint: '[Mock] 命中有效', accent: 'success' },
  { label: '[Mock] 首次响应时长', value: '11 分钟', hint: '[Mock] 较昨日缩短', accent: 'success' },
  { label: '[Mock] 平均解决时长', value: '4.2 小时', hint: '[Mock] 仍需优化', accent: 'warning' },
  { label: '[Mock] 质检均分', value: '91.6', hint: '[Mock] 本周样本 64', accent: 'success' },
]

export const dashboardBars = [
  { label: '[Mock] 周一', value: 68, secondary: 42 },
  { label: '[Mock] 周二', value: 79, secondary: 55 },
  { label: '[Mock] 周三', value: 73, secondary: 48 },
  { label: '[Mock] 周四', value: 86, secondary: 63 },
]

export const categoryBars = [
  { label: '[Mock] 软件故障', width: '88%' },
  { label: '[Mock] 权限问题', width: '73%' },
  { label: '[Mock] 设备申请', width: '52%' },
]

export const lowConfidenceItems = [
  '[Mock] “能不能自己下载安装？” / 置信度 0.46 / 软件申请',
  '[Mock] “VPN 一直拒绝连接” / 置信度 0.51 / 网络权限',
]

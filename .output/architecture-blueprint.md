# 智能客服系统架构蓝图

## 1. 架构目标

支撑以下 5 条核心业务链路：

1. 员工 AI 问答链路
2. 转人工工单链路
3. 坐席辅助处理链路
4. 质检审核链路
5. 统一知识处理与看板链路

## 2. 总体架构

```mermaid
flowchart TD
    subgraph Frontend
        FE1[登录页]
        FE2[员工端]
        FE3[坐席端]
        FE4[质检端]
        FE5[知识库页]
        FE6[数据看板]
    end

    subgraph Backend[FastAPI 后端]
        API[API 网关]
        AUTH[Auth]
        CHAT[Chat Service]
        RET[Retrieval Service]
        MEM[Memory Service]
        TIC[Ticket Service]
        AST[Assistant Service]
        QA[Quality Service]
        KNO[Knowledge Service]
        DASH[Dashboard Service]
    end

    DB[(SQLite)]
    MODEL[通义模型服务]

    FE1 --> API
    FE2 --> API
    FE3 --> API
    FE4 --> API
    FE5 --> API
    FE6 --> API

    API --> AUTH
    API --> CHAT
    API --> RET
    API --> MEM
    API --> TIC
    API --> AST
    API --> QA
    API --> KNO
    API --> DASH

    CHAT --> MEM
    CHAT --> RET
    TIC --> AST
    QA --> TIC
    KNO --> DB
    RET --> DB
    MEM --> DB
    TIC --> DB
    QA --> DB
    DASH --> DB

    CHAT --> MODEL
    RET --> MODEL
    AST --> MODEL
    QA --> MODEL
```

## 3. 前端架构

### 3.1 页面层

- 登录页
- 员工端
- 坐席端
- 质检端
- 知识库页
- 数据看板

### 3.2 共用能力

- 全局导航栏
- 角色权限控制
- 页面内标签切换
- 状态标签、按钮、卡片、图标统一样式

### 3.3 前端状态建议

- `auth store`：登录态、角色、权限模块清单
- `chat store`：当前会话、历史消息、来源引用
- `ticket store`：工单列表、选中工单、状态更新
- `knowledge store`：上传状态、文档列表、详情
- `dashboard store`：筛选条件、指标结果

## 4. 后端模块蓝图

### 4.1 Auth

职责：

- 登录校验
- 角色识别
- 模块权限控制

核心输出：

- 用户身份
- 角色
- 可访问页面模块列表

### 4.2 Chat Service

职责：

- 接收员工问题
- 管理员工对话会话
- 触发 QA 检索与 RAG
- 决定是否转人工

### 4.3 Retrieval Service

职责：

- QA 直答检索
- 向量召回
- 关键词召回
- RRF 融合
- 重排

### 4.4 Memory Service

职责：

- 长期记忆提取与更新
- 短期记忆窗口维护
- Query 改写上下文拼装

### 4.5 Ticket Service

职责：

- 创建工单
- 状态流转
- 坐席消息同步
- 员工侧工单状态同步

### 4.6 Assistant Service

职责：

- 智能辅助回复
- 智能分类
- 相关知识推荐

### 4.7 Quality Service

职责：

- AI 智能质检建议
- 人工最终评分存储
- 质检结果归档

### 4.8 Knowledge Service

职责：

- Markdown 上传
- 文档校验
- 文本清洗
- 切片
- 统一写入 SQLite
- 元数据维护

### 4.9 Dashboard Service

职责：

- 指标聚合
- 趋势统计
- 分类分布统计
- 低置信度问题识别

## 5. 核心时序

### 5.1 智能问答时序

```mermaid
sequenceDiagram
    participant U as 员工
    participant FE as 员工端
    participant API as FastAPI
    participant CHAT as Chat
    participant RET as Retrieval
    participant MEM as Memory
    participant M as 通义

    U->>FE: 输入问题
    FE->>API: 提交 Query
    API->>CHAT: 路由会话请求
    CHAT->>RET: QA 直答检索
    RET-->>CHAT: QA 匹配结果
    CHAT->>M: 意图识别/追问/生成
    CHAT->>MEM: 读取记忆并改写
    CHAT->>RET: 执行混合检索
    RET-->>CHAT: 召回 + 重排结果
    CHAT->>M: 基于上下文生成答案
    CHAT-->>API: 回答 + 来源 + 置信度
    API-->>FE: 返回结果
```

### 5.2 工单时序

```mermaid
sequenceDiagram
    participant FE1 as 员工端
    participant API as FastAPI
    participant T as Ticket
    participant A as Assistant
    participant FE2 as 坐席端

    FE1->>API: 发起转人工
    API->>T: 创建工单
    T-->>API: 工单号 + 状态
    API-->>FE1: 创建成功
    FE2->>T: 接单
    FE2->>A: 请求智能回复/分类
    A-->>FE2: 回复建议与分类建议
    FE2->>T: 更新状态并发送消息
    T-->>FE1: 同步员工端消息和工单状态
```

## 6. 数据蓝图

### 6.1 主要表

- `users`
- `user_profiles`
- `chat_sessions`
- `chat_messages`
- `tickets`
- `ticket_messages`
- `ticket_reviews`
- `knowledge_documents`
- `knowledge_chunks`
- `knowledge_metadata`
- `dashboard_daily_metrics`

### 6.2 关系说明

- 一个用户可有多个会话
- 一个用户可有多个工单
- 一个工单可有多条消息
- 一个工单可对应一条或多条质检记录
- 一个文档可拆分为多个 chunk

## 7. 接口蓝图建议

### 7.1 Auth

- `POST /api/auth/login`
- `GET /api/auth/me`

### 7.2 Chat

- `POST /api/chat/message`
- `GET /api/chat/sessions`
- `GET /api/chat/sessions/{id}`
- `POST /api/chat/transfer`

### 7.3 Ticket

- `GET /api/tickets`
- `GET /api/tickets/{id}`
- `POST /api/tickets/{id}/accept`
- `POST /api/tickets/{id}/status`
- `POST /api/tickets/{id}/reply`

### 7.4 Quality

- `GET /api/reviews/tickets`
- `GET /api/reviews/tickets/{id}`
- `POST /api/reviews/tickets/{id}`

### 7.5 Knowledge

- `POST /api/knowledge/upload`
- `GET /api/knowledge/documents`
- `GET /api/knowledge/documents/{id}`

### 7.6 Dashboard

- `GET /api/dashboard/summary`
- `GET /api/dashboard/trends`
- `GET /api/dashboard/categories`
- `GET /api/dashboard/low-confidence`

## 8. 技术选型结论

- 前端：`Vue 3 + TypeScript`
- 后端：`Python 3.11+ + FastAPI`
- 数据层：`SQLite`
- 模型层：`通义`

## 9. 风险与扩展

### 9.1 当前风险

- SQLite 在高并发下扩展受限
- 检索质量高度依赖知识质量
- 模型提示词质量决定链路效果

### 9.2 扩展预留

- SQLite 升级为更强数据库时，业务服务层不变
- Retrieval 可替换底层索引实现
- Model Service 可扩展为多模型路由
- Dashboard 可追加更多统计口径

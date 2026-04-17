# BUG 修复报告

> 修复时间：2026-03-14 17:18:00

---

## 一、用户原话

> /bugfix 应该是触发个上传文件的组件，我上传测试文档后，他进行解析等后续处理

---

## 二、问题分析

### 现象

知识库页面当前按钮行为是“直接上传一份固定示例文档”，而不是触发本地文件选择组件。用户无法选择自己的测试 Markdown 文档，因此实际使用流程和预期不一致。

### 触发条件

进入知识库页面，点击右上角上传按钮时触发。

### 错误信息

```text
无前端报错。
问题属于交互实现与真实业务预期不一致。
```

---

## 三、可能原因猜测

1. **[最可能]** 前端页面仍停留在早期 Mock 交互，按钮只调用“上传示例文档”的假流程。
   - 依据：页面代码中按钮文案和上传函数都写死了示例文件。

2. **[较可能]** 后端接口已经可用，但前端还没补上文件读取与上传这一层。
   - 依据：现有上传接口已经支持提交 `title/content/uploader/tags`。

3. **[可能]** 用户把“没反应”理解为没有弹出文件选择框，而不是接口失败。
   - 依据：实际页面上之前没有任何文件选择组件。

---

## 四、根本原因

**位置**：`frontend/src/pages/KnowledgeBasePage.vue`

**原因**：知识库页上传按钮的实现是固定调用 `handleUpload()` 上传内置字符串内容，并没有 `<input type="file">` 或文件读取逻辑，所以无法选择真实测试文档并触发后续解析流程。

**问题代码**：

```ts
async function handleUpload() {
  const uploader = authStore.currentUser?.name ?? '[Mock] 管理员'
  const uploadedDocument = await knowledgeService.uploadDocument({
    title: '示例知识文档.md',
    uploader,
    tags: ['示例', '自动上传'],
    content: '这是系统自动创建的示例 Markdown 文档...',
  })
  await loadDocuments(uploadedDocument.id)
}
```

---

## 五、解决方案

**修复方式**：

1. 将按钮行为改为触发隐藏的文件选择组件。
2. 限制只选择 `.md` 文件。
3. 读取本地文件文本内容后，沿用现有 `knowledgeService.uploadDocument()` 调用后端。
4. 上传成功后刷新列表并聚焦到新文档，保留上传中与成功/失败提示。

**修复代码**：

```ts
function triggerFileSelect() {
  fileInputRef.value?.click()
}

async function handleFileChange(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  target.value = ''

  if (!file) return
  if (!file.name.toLowerCase().endsWith('.md')) {
    uploadMessage.value = '当前仅支持上传 .md Markdown 文档。'
    return
  }

  await uploadFile(file)
}

async function uploadFile(file: File) {
  const content = await file.text()
  const uploadedDocument = await knowledgeService.uploadDocument({
    title: file.name,
    uploader,
    tags: ['真实上传', '测试文档'],
    content,
  })
}
```

**修改文件列表**：
- `frontend/src/pages/KnowledgeBasePage.vue`：将示例上传按钮改为真实文件选择与上传流程。

---

## 六、验证结果

- [x] 上传按钮现在会触发本地文件选择框
- [x] 仅允许上传 `.md` 文件
- [x] 选中文件后会读取内容并调用现有知识上传接口
- [x] 上传成功后会刷新列表并选中新上传文档
- [x] 修改文件未产生新的 linter 错误

---

## 七、经验总结

**教训**：从 Mock 过渡到真实接口时，不能只替换请求地址，还要同步把入口交互从“内置示例数据”升级为“真实文件输入”。

**预防**：

1. 页面对外按钮文案必须和真实行为一致。
2. 知识上传类场景优先实现文件选择与读取，再补后端解析链路。
3. 对“应该弹组件”的反馈，要优先检查是否仍残留 Mock 交互。

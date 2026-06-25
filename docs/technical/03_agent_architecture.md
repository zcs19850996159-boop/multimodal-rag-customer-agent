# 03. Agent Architecture

## 1. Agent 不等于单次大模型调用

本系统的 Agent 是一条受控工作流，而不是把用户问题直接扔给大模型。它由多个小模块串联而成，每个模块负责一个明确职责：

- 输入解析
- 图片理解
- 会话记忆
- 意图路由
- RAG 证据构建
- 图片选择
- 答案生成
- 约束校验
- 结构化响应

## 2. Agent 主流程

```mermaid
sequenceDiagram
  participant User
  participant API as /chat API
  participant Vision as Vision Adapter
  participant Memory as Session Memory
  participant Router as Intent Router
  participant RAG as Evidence Builder
  participant Img as Image Selector
  participant LLM as DeepSeek
  participant Check as Answer Check

  User->>API: question + optional images
  API->>Vision: validate and describe images
  API->>Memory: resolve follow-up context
  API->>Router: classify route
  Router->>RAG: build evidence if manual question
  RAG->>Img: select related image IDs
  Img->>LLM: evidence + image constraints
  LLM->>Check: generated answer
  Check->>API: validated answer/images/ret
  API->>User: JSON response
```

## 3. 路由类型

| 路由 | 场景 | 策略 |
| --- | --- | --- |
| `smalltalk` | 你好、你能帮我什么 | 不进入 RAG，返回能力说明 |
| `policy_service` | 退款、发票、物流、售后 | 走客服政策知识，不带手册图 |
| `manual` | 产品安装、使用、故障、参数 | 进入多模态 RAG，返回内容和配图 |
| `image_understanding` | 图里是什么、屏幕显示什么 | 直接基于视觉模型回答 |
| `out_of_scope` | 天气、新闻、股票、汇率 | 提示未接入实时外部数据源 |

## 4. 为什么要有 Agent 编排

如果直接把问题交给大模型，常见问题包括：

- 手册题答成客服话术。
- 英文题被翻译成中文。
- 答案文字对了但图片错了。
- 图片 ID 漏掉或 `<PIC>` 数量不一致。
- 天气、新闻等越界问题被编造。

Agent 编排的价值就是把这些风险提前拆开治理。

## 5. 生成策略

生成模型不负责“找图”，也不负责“决定是否有证据”。它只在证据包明确后执行语言生成。Prompt 中会约束：

- 不使用证据之外的事实。
- 不在正文中泄漏图片 ID。
- 需要插图的位置使用 `<PIC>`。
- 英文题尽量使用英文回答。
- 客服政策题不强制带图。

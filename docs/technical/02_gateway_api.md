# 02. Gateway API

## 1. API 定位

Gateway API 是评审和真实业务系统接入智能体的唯一入口。系统不暴露内部 RAG、视觉模型、图片选择器或 DeepSeek 调用细节，而是统一通过 `POST /chat` 完成多模态对话交互。

## 2. 核心端点

```http
POST /chat
Content-Type: application/json
```

## 3. 请求字段

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `question` | string | 是 | 用户文本问题，也兼容 `text` / `query` |
| `session_id` | string | 否 | 会话 ID，相同 ID 保留上下文，不同 ID 相互隔离 |
| `images` | string 或 string[] | 否 | Base64 或 Data URL 图片，支持用户上传凭证、面板、故障截图 |

## 4. 响应字段

| 字段 | 说明 |
| --- | --- |
| `answer` | 给用户看的最终自然语言回答 |
| `images` | 答案引用的手册图片 ID 列表 |
| `ret` | 比赛提交格式：`"答案", ["图片ID"]` |
| `route` | 路由类型、手册 ID、置信度和 top manuals |
| `selector` | 图片选择器输出、置信度、候选图片 ID |
| `memory` | 是否追问、手册记忆、政策主题 |
| `input_images` | 图片接收数量、视觉模型是否使用、视觉上下文摘要 |
| `answer_check` | `<PIC>` 数量、图片数量、约束问题 |
| `elapsed_ms` | 单次请求耗时 |

## 5. 设计细节

### 5.1 文本优先，图片增强

由于 A 榜题目主要是文本输入，系统默认保持文本 RAG 主链路稳定。图片不是强行影响所有问题，而是根据问题类型进入不同分支：

- 没有图片：完全走原文本链路。
- 图片 + “图里显示什么”：进入 `image_understanding` 直答。
- 图片 + 手册/故障/安装问题：图片转视觉上下文后作为检索补充，最终仍以知识库证据为准。

### 5.2 JSON 格式兼容

为了评审调用方便，系统兼容多种字段：

- `question`、`text`、`query` 都可以作为用户问题字段。
- `images`、`image`、`image_base64` 都可以作为图片字段。
- 图片可以是纯 Base64，也可以是 `data:image/png;base64,...`。

### 5.3 安全与限制

- 默认最多接收 4 张图片。
- 单张图片 Base64 默认限制 8MB。
- 无效 JSON、空问题、非法 Base64 会返回 400。
- 可通过 `KAFU_API_TOKEN` 开启 Bearer Token 认证。

## 6. 健康检查

```http
GET /health
```

该接口返回：

- API 是否 ready。
- `/chat` 是否可用。
- 视觉模型是否配置。
- `image_input_enabled` 是否为 true。

部署视觉模型后，健康检查应显示：

```json
{
  "status": "ready",
  "chat_endpoint": "/chat",
  "image_input_enabled": true,
  "vision": {
    "provider": "openai_compatible",
    "model": "Qwen2.5-VL-3B-Instruct"
  }
}
```

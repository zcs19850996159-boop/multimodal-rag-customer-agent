# 多模态客服智能体详细运行说明

本文档用于工程部署、隔离环境复现和接口验收，覆盖环境配置、依赖安装、服务启动、接口验证、离线自检和常见问题处理。

## 1. 运行模式

系统支持两种运行模式：

| 模式 | 适用场景 | GPU 要求 | 说明 |
| --- | --- | --- | --- |
| 文本/RAG 模式 | 验证客服政策、中文手册、英文手册、多轮对话、幻觉抑制 | 不需要 | 设置 `VISION_ENABLED=0`，仅启动 API 服务 |
| 完整多模态模式 | 验证文本 + Base64 图片输入 | 建议需要 | 启动本地 Qwen2.5-VL 视觉服务，并由 API 服务调用 |

如果只需要验证文本客服和产品知识库问答，文本/RAG 模式即可运行；如果需要验证图片上传和视觉理解，请使用完整多模态模式。

## 2. 环境要求

基础环境：

- Python 3.10 或以上，推荐 Python 3.11/3.12。
- Linux、Windows、macOS 均可运行文本/RAG 模式。
- DeepSeek API Key，用于答案生成、证据约束生成和图片选择。
- 默认端口：API 服务 `8765`，本地视觉服务 `8001`。

完整多模态环境：

- Linux + NVIDIA GPU。
- CUDA/PyTorch 与服务器驱动匹配。
- 本地视觉模型目录，建议使用 Qwen2.5-VL-3B-Instruct 或兼容的 OpenAI-style 视觉服务。

## 3. 安装依赖

文本/RAG 模式：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-text-only.txt
```

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-text-only.txt
```

完整多模态模式：

```bash
pip install -r requirements.txt
```

如服务器对 CUDA/PyTorch 版本有特殊要求，请先安装与显卡驱动匹配的 `torch`，再安装其余依赖。

## 4. 环境变量

建议从模板创建 `.env`：

```bash
cp .env.example .env
```

核心变量：

| 变量 | 必填 | 示例 | 说明 |
| --- | --- | --- | --- |
| `DEEPSEEK_API_KEY` | 是 | `sk-...` | DeepSeek API Key |
| `DEEPSEEK_MODEL` | 否 | `deepseek-chat` | 文本生成模型 |
| `KAFU_API_TOKEN` | 生产必填 | `sk_kafu_xxx` | `/chat` Bearer Token |
| `API_AUTH_REQUIRED` | 否 | `1` | 是否强制启用 Bearer Token |
| `AGENT_HOST` | 否 | `0.0.0.0` | API 监听地址 |
| `AGENT_PORT` | 否 | `8765` | API 监听端口 |
| `VISION_ENABLED` | 否 | `1` | 是否启用图片理解 |
| `VISION_BASE_URL` | 图片模式必填 | `http://127.0.0.1:8001/v1` | OpenAI-compatible 视觉服务地址 |
| `VISION_MODEL` | 图片模式必填 | `Qwen2.5-VL-3B-Instruct` | 视觉模型名称 |
| `VISION_API_KEY` | 图片模式必填 | `local` | 本地视觉服务认证占位 |
| `VISION_MODEL_PATH` | 图片模式必填 | `/path/to/Qwen2.5-VL-3B-Instruct` | 本地模型路径 |

Linux 可用以下方式加载 `.env`：

```bash
set -a
source .env
set +a
```

## 5. 启动服务

### 5.1 文本/RAG 模式

```bash
export VISION_ENABLED=0
python work/agent_api.py --host 0.0.0.0 --port 8765
```

启动后访问：

- `GET http://127.0.0.1:8765/health`
- `GET http://127.0.0.1:8765/docs`
- `GET http://127.0.0.1:8765/chat`

### 5.2 完整多模态模式

先启动本地视觉服务：

```bash
bash work/start_vision_qwen.sh
```

再启动 API 服务：

```bash
bash work/start_agent_api.sh
```

也可以使用一键脚本：

```bash
bash work/start_all_services.sh
```

视觉服务启动成功后，`/health` 的 `data.image_input_enabled` 应为 `true`，`data.vision.model` 应显示已配置的视觉模型名称。

## 6. 接口验证

健康检查：

```bash
curl http://127.0.0.1:8765/health
```

未携带 Token 时，生产配置应返回 401：

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -d '{"question":"你好"}'
```

文本调用：

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"如何使用空调的自清洁运行功能？如何安装空调遥控器支架？","session_id":"demo-cn"}'
```

图片调用：

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"请看这张图片，里面显示了什么？","images":["data:image/png;base64,..."],"session_id":"demo-image"}'
```

成功响应格式：

```json
{
  "code": 0,
  "msg": "success",
  "data": {
    "answer": "智能体回答",
    "session_id": "demo-cn",
    "timestamp": 1781950000,
    "images": ["Manual01_17"],
    "ret": "\"智能体回答\", [\"Manual01_17\"]"
  }
}
```

## 7. 离线自检

源码包内置三类自检命令：

```bash
python tools/smoke_test.py
python work/test_official_api_contract.py
python tools/comment_coverage.py
```

预期结果：

- `smoke_test.py` 输出 `python syntax check ok` 和 `asset check ok`。
- `test_official_api_contract.py` 输出 `official API contract smoke test passed`。
- `comment_coverage.py` 输出注释覆盖率，且总覆盖率不低于 30%。

## 8. 知识库资产说明

`outputs/rag_assets/` 已包含可直接运行的知识库资产：

- `manual_chunks.jsonl`：手册正文切片。
- `manual_chunks_extra.jsonl`：补充切片。
- `pic_mapping.csv/jsonl`：手册图片 ID 与位置映射。
- `english_pic_captions.jsonl`、`human_caption_index.jsonl`：英文手册和审核 caption。
- `reviewed_supervision_examples_v2.jsonl`、`reviewed_sft_messages.jsonl`：人工复核后的监督样例。
- `question_review_*`：逐题核查和图片约束规则。
- `risk_cases.jsonl`：低证据、越界和易错问题样例。

这些资产用于检索、路由、图片选择和约束生成，不依赖响应后的人工后处理。

## 9. 常见问题

`/chat` 返回 401：

检查请求头是否包含 `Authorization: Bearer ${KAFU_API_TOKEN}`，并确认服务端已设置相同 Token。

图片字段被接收但 `input_images.used=false`：

检查 `VISION_ENABLED`、`VISION_BASE_URL`、`VISION_MODEL`、`VISION_API_KEY` 和本地视觉服务是否正常；图片必须使用 `data:image/{png/jpg/jpeg/webp};base64,...` 前缀。

手册题返回“证据不足”：

确认 `outputs/rag_assets/` 目录完整存在，并检查 `manual_chunks.jsonl`、`pic_mapping.csv` 是否未被删除或移动。

多轮对话串上下文：

每个 `session_id` 对应独立会话。新话题应使用新的 `session_id`，浏览器测试页中的“新建聊天”会自动生成新会话。

# 多模态客服智能体源码包

本源码包用于初赛技术验证，包含多模态客服智能体的完整可运行实现。系统以 `POST /chat` 为唯一核心对话入口，支持文本问题、Base64 图片输入、RAG 手册检索、动态配图、多轮会话记忆、客服政策问答、证据约束生成与幻觉抑制。

## 目录结构

```text
customer_agent_source_20260619/
  README.md
  requirements.txt
  requirements-text-only.txt
  .env.example
  work/
    agent_api.py                 # RESTful API 主入口，包含 /chat、/health、/docs
    vision_qwen_server.py         # OpenAI-compatible 本地视觉模型服务
    conversation_memory.py        # 多轮会话记忆与追问识别
    build_own_evidence.py         # RAG 证据包构造
    generate_own_answers.py       # DeepSeek 生成、约束检查与 ret 格式化
    dynamic_image_selector.py     # 动态图片选择器
    image_selector.py             # 检索与基础候选召回
    meta_image_selector.py        # 多候选融合与选择校验
    llm_image_selector.py         # LLM 图片选择辅助
    feedback_learning.py          # 人工核对样例导入与学习逻辑
    algorithm_commentary.py       # 关键算法集中注释说明
    start_all_services.sh         # Linux 一键启动完整服务
    start_agent_api.sh            # Linux 启动 API 服务
    start_agent_api.ps1           # Windows 启动 API 服务
    start_vision_qwen.sh          # Linux 启动本地视觉服务
  outputs/rag_assets/             # 已构建的知识库资产
  docs/
    RUNNING_GUIDE.md              # 详细运行说明
    ALGORITHM_EXPLANATION.md      # 核心算法说明
    COMMENT_COVERAGE_REPORT.md    # 注释覆盖率报告
    technical/                    # 技术模块分册
  tools/
    smoke_test.py                 # 源码包自检
    comment_coverage.py           # 注释覆盖率统计
```

## 核心能力

- 多模态理解：文本问题直接进入意图路由；图片以 Base64 Data URL 形式输入后，由本地 Qwen2.5-VL 服务生成视觉补充信息，再参与检索与意图识别。
- RAG 知识库：基于官方手册文本、手册插图映射、人工核对 caption、样例库和规则补丁构建多模态知识库。
- 精准配图：通过检索召回、人工核对候选、LLM 选择、规则约束和 PIC/图片数量校验，返回与答案内容一致的图片 ID。
- 多轮对话：通过 `session_id` 维护上下文，支持追问、同一产品连续问答和新建会话隔离。
- 幻觉抑制：答案必须基于证据包生成；低证据、实时天气等非客服/手册范围问题会走拒答或范围说明。
- RESTful API：提供 `/chat`、`/health`、`/docs`，生产环境支持 Bearer Token 认证。

## 环境要求

文本/RAG 模式：

- Python 3.10 或以上，推荐 Python 3.11/3.12。
- DeepSeek API Key，用于答案生成和图片选择。
- 不要求 GPU，可设置 `VISION_ENABLED=0` 跳过图片理解链路。

完整多模态模式：

- NVIDIA GPU，建议显存 12GB 以上。
- 本地 Qwen2.5-VL-3B-Instruct 模型目录。
- `torch`、`transformers`、`qwen-vl-utils` 等视觉依赖。

## 快速启动

1. 创建环境并安装依赖：

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements-text-only.txt
```

如需完整图片理解能力：

```bash
pip install -r requirements.txt
```

2. 配置环境变量：

```bash
cp .env.example .env
```

至少配置：

```bash
export DEEPSEEK_API_KEY="your_deepseek_api_key"
export KAFU_API_TOKEN="Bearer Token 认证令牌"
export DEEPSEEK_MODEL="deepseek-chat"
```

启用本地视觉模型时继续配置：

```bash
export VISION_ENABLED=1
export VISION_BASE_URL="http://127.0.0.1:8001/v1"
export VISION_MODEL="Qwen2.5-VL-3B-Instruct"
export VISION_API_KEY="local"
export VISION_MODEL_PATH="/root/autodl-tmp/models/Qwen2.5-VL-3B-Instruct"
```

3. 启动服务：

文本/RAG 模式：

```bash
python work/agent_api.py --host 0.0.0.0 --port 8765
```

完整多模态模式：

```bash
bash work/start_vision_qwen.sh
bash work/start_agent_api.sh
```

或使用一键脚本：

```bash
bash work/start_all_services.sh
```

## 接口调用

健康检查：

```bash
curl http://127.0.0.1:8765/health
```

文本问答：

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"我想更换健身追踪器的表带，有其他尺寸可选吗？","session_id":"demo-001"}'
```

图片问答：

```bash
curl -X POST http://127.0.0.1:8765/chat \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer ${KAFU_API_TOKEN}" \
  -d '{"question":"请看这张图片，里面显示了什么？","images":["data:image/png;base64,..."],"session_id":"demo-image"}'
```

响应中的 `data.answer` 为智能体最终回答，`data.images` 为答案引用的手册图片 ID，`data.ret` 为比赛提交格式辅助字段。

## 自检命令

```bash
python tools/smoke_test.py
python work/test_official_api_contract.py
python tools/comment_coverage.py
```

当前源码包自检结果：

- Python 语法检查通过。
- RAG 资产检查通过：手册数 21，图片映射 4390 条，手册 chunk 6388 条。
- 官方接口契约冒烟测试通过。
- 注释覆盖率 31.35%，满足不低于 30% 的要求。

## 复现说明

本系统运行时使用 `outputs/rag_assets/` 中的知识库资产和 `work/` 中的核心模块完成检索、配图和生成。人工核对材料被整理为知识库、监督样例、caption 候选和规则补丁，用于提升路由、证据召回和图片选择质量；系统不会在 `/chat` 返回后再用固定答案整行替换模型输出。

评审可先以文本/RAG 模式完成 API 和手册问答验证；如需验证 Base64 图片理解，请按完整多模态模式启动本地视觉服务。

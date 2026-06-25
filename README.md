# Multimodal RAG Customer Agent

企业级多模态客服智能体，面向售后咨询、产品手册问答、图文凭证理解和多轮追问场景。系统以 `POST /chat` 为唯一核心入口，将文本问题、Base64 图片、企业知识库、产品手册插图和大模型生成编排到同一条可部署链路中。

## 项目定位

本项目不是开放域聊天机器人，而是一个有业务边界的客服知识库智能体。它优先基于企业提供的政策、手册、图片 caption、人工审核样例和风险规则回答问题；当证据不足或问题超出客服业务范围时，系统会明确降级或引导补充信息，避免编造。

适合的场景包括：

- 售后、退款、换货、发票、物流等客服政策问答。
- 中文和英文产品手册问答。
- 手册插图、操作步骤图、错误指示图的精准引用。
- 用户上传图片后的图文联合理解。
- 多轮追问、同一产品连续咨询和会话隔离。
- 企业私有化部署、API 集成和离线回归验证。

## 核心能力

- 统一 RESTful API：通过 `POST /chat` 接收 JSON 文本和 Base64 图片，返回标准客服答案、会话 ID、时间戳、引用图片 ID 和诊断字段。
- 多模态理解：本地 Qwen2.5-VL 服务将图片转成视觉上下文，再参与意图识别、检索和回答生成。
- RAG 知识库：将产品手册、图片映射、caption、政策样例、人工审核知识资产和风险规则统一构建为可检索证据。
- 精准配图：通过候选召回、弱监督信号、LLM 辅助选择、同手册约束和 `<PIC>` 数量校验，降低漏图、错图和图片错位。
- 多轮对话：基于 `session_id` 维护轻量记忆，支持追问解析、当前产品继承和新会话隔离。
- 幻觉抑制：路由、证据包、生成约束、格式校验和降级策略共同限制模型只围绕可信证据回答。
- 工程可复现：包含依赖清单、启动脚本、健康检查、接口契约测试、资产自检和注释覆盖率报告。

## 目录结构

```text
multimodal-rag-customer-agent/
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
    feedback_learning.py          # 审核样例导入与弱监督学习逻辑
    algorithm_commentary.py       # 关键算法集中注释说明
    start_all_services.sh         # Linux 一键启动完整服务
    start_agent_api.sh            # Linux 启动 API 服务
    start_agent_api.ps1           # Windows 启动 API 服务
    start_vision_qwen.sh          # Linux 启动本地视觉服务
  outputs/rag_assets/             # 已构建的知识库资产
  docs/
    RUNNING_GUIDE.md              # 详细部署与运行说明
    ALGORITHM_EXPLANATION.md      # 核心算法说明
    COMMENT_COVERAGE_REPORT.md    # 注释覆盖率报告
    technical/                    # 模块化工程文档
  tools/
    smoke_test.py                 # 源码包自检
    comment_coverage.py           # 注释覆盖率统计
```

## 运行模式

| 模式 | 适用场景 | GPU 要求 | 说明 |
| --- | --- | --- | --- |
| 文本/RAG 模式 | 客服政策、手册问答、多轮对话、幻觉抑制验证 | 不需要 | 设置 `VISION_ENABLED=0`，仅启动 API 服务 |
| 完整多模态模式 | 文本 + Base64 图片咨询、图片凭证理解 | 建议需要 | 启动本地 Qwen2.5-VL 视觉服务，并由 API 服务调用 |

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
export KAFU_API_TOKEN="your_service_bearer_token"
export DEEPSEEK_MODEL="deepseek-chat"
```

启用本地视觉模型时继续配置：

```bash
export VISION_ENABLED=1
export VISION_BASE_URL="http://127.0.0.1:8001/v1"
export VISION_MODEL="Qwen2.5-VL-3B-Instruct"
export VISION_API_KEY="local"
export VISION_MODEL_PATH="/path/to/Qwen2.5-VL-3B-Instruct"
```

3. 启动 API 服务：

```bash
python work/agent_api.py --host 0.0.0.0 --port 8765
```

完整多模态部署可使用：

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

成功响应中的 `data.answer` 是主答案，`data.images` 是答案引用的知识库图片 ID，`data.ret` 是便于批量评测或离线导出的兼容字段。

## 自检命令

```bash
python tools/smoke_test.py
python work/test_official_api_contract.py
python tools/comment_coverage.py
```

当前公开版本自检结果：

- Python 语法检查通过。
- RAG 资产检查通过：手册数 21，图片映射 4390 条，手册 chunk 6388 条。
- API 契约冒烟测试通过。
- 注释覆盖率 32.60%，满足核心实现不低于 30% 的要求。

## 工程说明

系统运行时使用 `outputs/rag_assets/` 中的知识库资产和 `work/` 中的核心模块完成检索、配图和生成。人工审核材料会被整理为 caption 索引、监督样例、风险案例和规则补丁，用于提升路由、证据召回和图片选择质量；线上 `/chat` 响应不会在模型生成后用固定答案整行替换。

更多部署、接口、算法和运维细节见：

- `docs/RUNNING_GUIDE.md`
- `work/API_INTERFACE.md`
- `docs/ALGORITHM_EXPLANATION.md`
- `docs/technical/README.md`

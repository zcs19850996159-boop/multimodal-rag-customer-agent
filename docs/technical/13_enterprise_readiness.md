# 13. Enterprise Readiness

## 1. 能力映射

| 企业客服能力 | 当前实现 | 状态 |
| --- | --- | --- |
| 文本咨询 | `/chat` 支持 JSON 文本问题输入 | 已实现 |
| 图片咨询 | `/chat` 支持 Base64 图片，图片由 Qwen2.5-VL 理解 | 已实现 |
| 知识库问答 | 构建 manual_chunks、pic_mapping、caption 和审核样例 | 已实现 |
| 图文答案 | 答案输出 `<PIC>`，`images` 返回图片 ID | 已实现 |
| 多轮追问 | `session_id` 隔离会话，轻量记忆产品和政策主题 | 已实现 |
| 幻觉抑制 | 证据约束、越界拦截、answer_check、失败降级 | 已实现 |
| 弱监督学习 | 人工审核样例进入路由、选图和约束生成链路 | 已实现 |
| 标准 API | 核心端点 `POST /chat`，支持 JSON 文本和 Base64 图片 | 已实现 |
| 接口说明 | `/docs` 页面和 Markdown 接口文档 | 已实现 |

## 2. 交付文件映射

| 交付对象 | 当前文件/模块 |
| --- | --- |
| 智能体 API 接口 | `work/agent_api.py`，服务器 `/chat` |
| 源码 | `work/*.py`，RAG 构建、图片选择、生成、API、视觉服务 |
| 运行说明 | `docs/RUNNING_GUIDE.md` |
| 接口说明 | `work/API_INTERFACE.md` |
| 核心算法说明 | `docs/ALGORITHM_EXPLANATION.md` 和 `work/algorithm_commentary.py` |
| 验证与观测 | `docs/technical/11_evaluation_observability.md`、`tools/smoke_test.py`、`work/test_official_api_contract.py` |

## 3. 为什么不做无边界通用问答

企业客服智能体的目标不是回答所有开放域问题，而是在明确业务范围内稳定、准确、可追溯地解决用户咨询。系统对天气、新闻、股票、汇率等未接入数据源的问题做 `out_of_scope` 处理，是客服系统应有的边界控制。

## 4. 为什么采用工程增强而不是直接微调

当前系统选择工程增强而不是直接微调通用大模型，原因是：

- 人工审核样例库可解释、可维护。
- 图片选择器弱监督可以直接治理错图和漏图。
- 路由与证据约束能快速修复错误类别。
- 视觉模型前处理与文本 RAG 主链路解耦，降低图片链路对文本问答的影响。
- 回归测试闭环能稳定验证每次规则和模型调整。

后续如果积累大量真实客服图片和对话，可以继续微调视觉语言模型或训练专用 reranker。

## 5. 上线前检查清单

- `/health` 可访问，状态为 ready。
- `/chat` 支持 Bearer Token 认证。
- `DEEPSEEK_API_KEY`、`KAFU_API_TOKEN` 等密钥仅通过环境变量提供。
- 文本/RAG 模式自检通过。
- 图片模式下 `image_input_enabled=true`。
- `outputs/rag_assets/` 知识库资产完整。
- 常见客服题、中文手册题、英文手册题和图片题均完成抽样验收。
- 生产环境建议通过 HTTPS 访问，并配置日志轮转和进程守护。

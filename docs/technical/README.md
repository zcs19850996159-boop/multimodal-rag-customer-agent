# 多模态客服智能体技术文档目录

这组 Markdown 是扩展版工程文档，目标不是替代官方 PDF，而是把系统按企业级项目方式拆开说明。最终提交时建议使用 `outputs/technical_document/multimodal_customer_agent_full_technical_document.pdf`，Markdown 作为源码包里的详细说明材料。

## 文档结构

| 文件 | 主题 | 对应官方关注点 |
| --- | --- | --- |
| 01_system_architecture.md | 系统总体架构 | 系统设计、模块划分、技术亮点 |
| 02_gateway_api.md | Gateway API 与接口协议 | RESTful /chat、JSON、Base64 图片、线上验证 |
| 03_agent_architecture.md | Agent 工作流架构 | 意图识别、RAG、生成、校验 |
| 04_middleware_chain.md | 中间件链路 | 输入校验、路由、视觉、检索、异常处理 |
| 05_thread_state.md | 会话状态与记忆 | 多轮对话、session_id 隔离 |
| 06_model_and_tool_system.md | 模型与工具系统 | DeepSeek、Qwen2.5-VL、本地工具 |
| 07_rag_knowledge_base.md | RAG 知识库构建 | 手册文本 + 手册插图 + caption |
| 08_multimodal_vision.md | 多模态视觉理解 | 图片输入、视觉上下文、读图分流 |
| 09_image_selector.md | 动态图片选择器 | PIC 与图片 ID 对齐、错图治理 |
| 10_hallucination_safety.md | 幻觉抑制与异常治理 | 证据约束、越界问题、降级策略 |
| 11_evaluation_observability.md | 评估、日志与可观测性 | A榜、新题、answer_check、日志 |
| 12_deployment_operations.md | 部署与运维 | 服务器部署、一键启动、生产建议 |
| 13_submission_mapping.md | 官方要求映射 | 逐项说明如何满足赛题 |

## 为什么需要拆成多份文档

官方最终要求是 PDF，但评审关注的是系统是否具备工程完整性。拆分 Markdown 有三个好处：

1. 让源代码包更像可维护的企业项目，而不是只有一篇总结文档。
2. 每个模块都能独立解释设计目标、实现方式、异常边界和测试方法。
3. 后续改代码、换模型、补接口说明时，只需要更新对应文档，最后重新生成汇总 PDF。

## 当前验证摘要

- 200 道新题测试：200 题。
- 约束通过：200/200。
- `<PIC>` 与图片 ID 数量一致：200/200。
- 英文题中文混入：0。
- 政策题误带图：0。
- 路由准确率：1.0。
- 图片选择平均 F1：0.745。

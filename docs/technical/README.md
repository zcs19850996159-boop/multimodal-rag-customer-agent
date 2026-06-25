# 多模态客服智能体技术文档目录

这组 Markdown 是扩展版工程文档，用于说明系统架构、核心模块、部署方式、评估方法和企业落地能力。它们可以作为源码包内的详细设计文档，也可以用于生成面向交付、验收或内部验收的技术 PDF。

## 文档结构

| 文件 | 主题 | 对应能力 |
| --- | --- | --- |
| 01_system_architecture.md | 系统总体架构 | 系统设计、模块划分、技术亮点 |
| 02_gateway_api.md | Gateway API 与接口协议 | RESTful `/chat`、JSON、Base64 图片、线上集成 |
| 03_agent_architecture.md | Agent 工作流架构 | 意图识别、RAG、生成、校验 |
| 04_middleware_chain.md | 中间件链路 | 输入校验、路由、视觉、检索、异常处理 |
| 05_thread_state.md | 会话状态与记忆 | 多轮对话、session_id 隔离 |
| 06_model_and_tool_system.md | 模型与工具系统 | DeepSeek、Qwen2.5-VL、本地工具 |
| 07_rag_knowledge_base.md | RAG 知识库构建 | 手册文本 + 手册插图 + caption |
| 08_multimodal_vision.md | 多模态视觉理解 | 图片输入、视觉上下文、读图分流 |
| 09_image_selector.md | 动态图片选择器 | PIC 与图片 ID 对齐、错图治理 |
| 10_hallucination_safety.md | 幻觉抑制与异常治理 | 证据约束、越界问题、降级策略 |
| 11_evaluation_observability.md | 评估、日志与可观测性 | 基准集、新题、answer_check、日志 |
| 12_deployment_operations.md | 部署与运维 | 服务器部署、一键启动、生产建议 |
| 13_enterprise_readiness.md | 企业落地能力映射 | API、安全、可维护性、验收清单 |

## 为什么需要拆成多份文档

1. 让源代码包更像可维护的企业项目，而不是只有一篇总结文档。
2. 每个模块都能独立解释设计目标、实现方式、异常边界和测试方法。
3. 后续改代码、换模型、补接口说明时，只需要更新对应文档，最后重新生成汇总 PDF。

## 当前验证摘要

- 新题泛化测试：200 题。
- 约束通过：200/200。
- `<PIC>` 与图片 ID 数量一致：200/200。
- 英文题中文混入：0。
- 政策题误带图：0。
- 路由准确率：1.0。
- 图片选择平均 F1：0.745。

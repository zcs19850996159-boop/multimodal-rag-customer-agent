# 12. Deployment and Operations

## 1. 当前部署形态

服务器上运行两个服务：

| 服务 | 地址 | 说明 |
| --- | --- | --- |
| 客服 API | 0.0.0.0:8765 | 对外提供 `/chat`、`/health`、`/docs` |
| 视觉模型 | 127.0.0.1:8001 | 仅主 API 内部调用，不直接暴露公网 |

## 2. 一键启动

```bash
cd /root/customer_agent_deploy/app
bash work/start_all_services.sh
```

启动顺序：

1. 启动 Qwen2.5-VL 视觉服务。
2. 等待 `/health` 确认模型加载完成。
3. 启动客服 API。
4. 检查主 API 的 `image_input_enabled=true`。

## 3. 环境变量

| 变量 | 作用 |
| --- | --- |
| `DEEPSEEK_API_KEY` | 文本生成模型 API key |
| `DEEPSEEK_MODEL` | DeepSeek 模型名 |
| `VISION_ENABLED` | 是否启用视觉前处理 |
| `VISION_BASE_URL` | 视觉服务地址 |
| `VISION_MODEL` | 视觉模型名 |
| `VISION_TIMEOUT` | 视觉请求超时 |
| `KAFU_API_TOKEN` | 可选接口认证 token |

## 4. 生产部署建议

当前 API 已经可以在服务器上运行。正式评审或真实业务部署建议：

- 使用 Nginx 反向代理到 8765。
- 开启 HTTPS。
- 配置 `KAFU_API_TOKEN`。
- 限制请求体大小。
- 设置日志轮转。
- 配置进程守护，如 systemd、supervisor 或容器服务。
- 将 DeepSeek API key 放入环境变量或密钥管理系统，不写进公开文档。

## 5. 扩容策略

如果访问量增加，可以：

- 将主 API 和视觉模型拆到不同机器。
- 视觉模型按 GPU 扩容。
- RAG 资产预加载或缓存。
- 高频客服政策题走模板缓存。
- 生成模型调用增加并发控制和队列。

## 6. 故障排查

| 现象 | 排查 |
| --- | --- |
| `/health` 不通 | 检查 API 进程和端口 |
| `image_input_enabled=false` | 检查视觉服务、环境变量、VISION_API_KEY |
| 图片上传失败 | 检查 Base64、MIME、大小限制 |
| 手册题无答案 | 检查路由、证据构建、DeepSeek key |
| 选图错误 | 检查 selector 输出、pic_mapping、人工样例 |

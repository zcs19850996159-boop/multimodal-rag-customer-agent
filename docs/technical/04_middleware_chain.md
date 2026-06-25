# 04. Middleware Chain

## 1. 中间件链路设计

中间件链路用于把一次复杂请求拆成多个可观察、可降级、可测试的处理阶段。它不是 Web 框架意义上的 middleware，而是 Agent 内部的请求治理链。

## 2. 链路顺序

| 顺序 | 中间件 | 输入 | 输出 | 异常处理 |
| --- | --- | --- | --- | --- |
| 1 | JSON 解析 | HTTP body | dict payload | 非 JSON 返回 400 |
| 2 | 问题抽取 | question/text/query/messages | question | 空问题返回 400 |
| 3 | 图片规范化 | images/image/image_base64 | image items | Base64 非法返回 400 |
| 4 | 视觉上下文 | image items | context | 失败降级文本链路 |
| 5 | 休闲问候拦截 | question | smalltalk answer | 不进入 RAG |
| 6 | 越界问题拦截 | question | out_of_scope answer | 不编造实时信息 |
| 7 | 会话解析 | session_id + question | resolved question | 缺失时视为新会话 |
| 8 | 意图路由 | resolved question | route | 低置信度保守处理 |
| 9 | RAG 构建 | route + question | evidence pack | 无证据降级 |
| 10 | 图片选择 | evidence pack | image_ids | 校验数量与来源 |
| 11 | LLM 生成 | evidence + constraints | answer | 超时/失败返回错误 |
| 12 | 后校验 | answer + images | answer_check | 标记问题，避免返回坏格式 |

## 3. 图片中间件

图片中间件做三件事：

1. 校验图片是不是支持的 MIME。
2. 把图片发送给本地视觉模型获得可见事实。
3. 判断是否应该直接读图回答，还是把视觉结果作为 RAG 补充。

这个设计避免一个真实风险：图片上出现 `MODE COOL` 之类文字时，如果直接拼到检索问题里，可能误召回相机或其他手册章节。因此系统加入了 `image_understanding` 分支。

## 4. 异常处理原则

- 能降级就降级：视觉失败不影响文本题。
- 能拒答就拒答：实时天气、新闻、行情不进入手册 RAG。
- 能解释就解释：返回 route 和 answer_check，便于定位问题。
- 不静默吞错：日志记录模型和接口异常。

## 5. 对质量治理的作用

业务验收关注回答整体质量、证据可靠性和图片帮助程度。中间件链路可以把“答错”拆成可定位问题：

- 错路由：route 错。
- 文字漏答：evidence 或 prompt 问题。
- 图片错：selector 问题。
- 格式错：answer_check 问题。
- 语言错：language constraint 问题。

这使得后续优化不是盲调模型，而是有针对性地改模块。

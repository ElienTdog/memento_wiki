# 复用指南

本文说明如何把记忆大师方案复用到其他用户、团队或办公 AI 环境。

## 需要替换的内容

### 用户相关

替换 `aime-proactive-wiki/user-profile.md` 中的：

- 用户姓名；
- 工作背景；
- 工作时间；
- 信息来源；
- 摘要偏好；
- 主动触达偏好；
- 长期关注主题。

同时替换所有运行环境相关标识：

- 私聊提醒目标和当前机器人可发送的用户标识；
- 群聊、会议、妙记、文档空间和知识库扫描范围；
- 任务名称、任务说明和运行时间；
- Bot 名称、空间名称和权限配置；
- 任何示例中的用户姓名、账号、`open_id`、群 ID、会议 ID 或文档 token。

不要复制其他用户或其他机器人环境中的 `open_id`。新机器人必须重新验证私聊发送链路。

### 助手名称

默认助理名称是“记忆大师”。如果要换名称，需要同步修改：

- `aime-proactive-wiki/assistant-identity.md`
- `aime-proactive-wiki/assistant-personality.md`
- `aime-proactive-wiki/AGENT.md`
- `information-steward/SKILL.md`
- `information-steward/agents/openai.yaml`
- 定时任务文本。

### 扫描范围

替换初始化后的 Scan Sources 策略：

- 哪些群启用；
- 哪些文档空间启用；
- 是否启用会议、妙记和日程；
- 是否启用特定知识库；
- 是否纳入单聊。

建议默认保守启用，逐步扩大。

每次复用到新用户或新团队时，先验证：

- 群聊读取身份是否可用；
- 会议和妙记是否能按时间窗口查询；
- 多维表格超过 200 条后是否仍能完整分页读取；
- 每 10 分钟任务是否输出 `high_signal_ingested`、`failed_sources`、`immediate_alert` 和 `activity_log`；
- Activity Log 是否能记录即时提醒候选、命中门槛、跳过原因和发送失败。

## 不建议替换的核心结构

以下结构建议保留：

- raw 原文层 / wiki/entity 事件层 / project 项目层；
- Sources / Intelligence Items / Projects / Objects / Relations / Attention / Wiki Pages / Activity Log / Scan Sources；
- 先抽取原子工作事件，再归属到项目、问题、人物、概念或主题；
- 事实、观点、假设、推断、决定、待办、风险分级；
- 对象状态和用户注意力状态分离；
- 扫描游标成功后才推进；
- 冲突信息并列保存；
- 系统页允许无来源，普通页面必须有来源。

这些是方案的核心，不建议为了简化而删掉。

## 适配非飞书环境

如果目标环境不是飞书，可以保留架构，替换工具层：

| 飞书对象 | 可替代对象 |
|---|---|
| 飞书群聊 | Slack / Teams / Discord |
| 飞书文档 | Google Docs / Notion / Confluence |
| 飞书多维表格 | Airtable / Google Sheets / PostgreSQL |
| 妙记 / 会议纪要 | Zoom / Meet / Teams 会议记录 |
| 飞书私聊提醒 | Slack DM / Email / App notification |

核心不变：

- 原文必须可追溯；
- 状态和关系必须结构化；
- Wiki 是可读综合；
- 定时任务只在高价值变化时打扰用户。

## 开源前清理清单

上传到 GitHub 前检查：

- 不包含公司内部链接；
- 不包含真实群名、真实项目名和人员信息；
- 不包含访问 token、cookie、密钥；
- 不提交生成的 zip 包，除非作为 release artifact；
- 不提交 `.DS_Store`；
- README 中明确说明这是配置方案，不是完整 SaaS 产品；
- 若包含真实测试结果，需去标识化。

## 推荐发布方式

GitHub 仓库中保留：

- 源文件；
- 配置模板；
- 文档；
- Skill 源目录。

Skill zip 建议通过 GitHub Release 发布，或由用户本地按 `docs/SETUP.md` 打包生成。

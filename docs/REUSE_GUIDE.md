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

## 不建议替换的核心结构

以下结构建议保留：

- 原文层 / 情报账本层 / Wiki 层；
- Sources / Intelligence Items / Objects / Relations / Attention / Wiki Pages / Activity Log / Scan Sources；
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


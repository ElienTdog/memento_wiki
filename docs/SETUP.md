# 部署配置指南

本文说明如何把记忆大师 2.0 配置到 AIME 或类似办公 AI 助手中。

## 1. 准备 Skill 包

需要上传的是 `information-steward/` 目录中的 Skill 内容。

Skill zip 根目录应包含：

```text
SKILL.md
agents/openai.yaml
references/active-operations.md
references/data-model.md
references/wiki-conventions.md
references/project-context.md
```

不要把 `aime-proactive-wiki/` 中的用户档案、工作区规则、长期记忆、定时任务文件放进 Skill zip。它们属于助理配置，不是 Skill 本体。

如果使用命令行打包，可在 `information-steward/` 目录内执行：

```bash
zip -r ../jiyi-dashi-skill.zip .
```

## 2. 创建技能

在 AIME 的“创建技能”页面：

### 技能名称

```text
记忆大师
```

### 使用场景

```text
用于维护 raw 原文、wiki/entity 具体事件、project 项目总结三层 Wiki。适用于每 10 分钟增量扫描、事件提取、项目进展/问题维护，以及执行任何项目任务前先获取项目背景，再按需下查事件和原文；支持日报、周报和高价值提醒。
```

### 指令

如果系统能自动解析 `SKILL.md`，优先使用自动填充结果。

如果需要手动填写，可参考 `dist/aime-upload-notes/skill-upload-fields.md`。

### 技能标签

优先选择：

- 知识管理；
- 办公效率；
- 文档处理；
- 数据分析。

如果只能选择一个，建议选择“知识管理”。

## 3. 配置助理

按 `aime-proactive-wiki/deployment-map.md` 配置各模块：

| 配置区域 | 使用文件 |
|---|---|
| 自定义助理配置 | `aime-proactive-wiki/custom-assistant-config.md` |
| 引导语配置 | `aime-proactive-wiki/guided-prompts.md` |
| 用户档案 | `aime-proactive-wiki/user-profile.md` |
| 助手身份 | `aime-proactive-wiki/assistant-identity.md` |
| 助手人格 | `aime-proactive-wiki/assistant-personality.md` |
| 工作区规则 | `aime-proactive-wiki/AGENT.md` |
| 长期记忆 | `aime-proactive-wiki/long-term-memory.md` |

其中：

- 自定义助理配置用于确认空间、Bot、成员和权限，不是 prompt；
- 工作区规则必须包含 Skill 调用规则；
- 长期记忆只保存稳定信息，不保存每日事实和群聊原文。

## 4. 初始化

已有 Wiki 先执行 [THREE_LAYER_MIGRATION.md](THREE_LAYER_MIGRATION.md)，复用旧账本/页面、保留旧 ID 和游标，只新增 Projects 与所需字段；不要重复创建系统或重置基线。

在助理对话中执行 `aime-proactive-wiki/bootstrap-task.md` 的内容。

初始化应创建：

- 工作情报 Wiki 文件夹；
- raw 原文快照、wiki 事件、projects 项目目录（旧目录可映射复用）；
- 工作情报账本；
- 9 张多维表格；
- 工作情报总览；
- Wiki 索引；
- 活动日志；
- Scan Sources 扫描来源与游标。

仅新系统首次初始化建立基线，不批量回溯未保存历史；已有系统迁移已保存资料并保留未处理增量。

## 5. 创建定时任务

创建三个任务：

时区显式设为 Asia/Shanghai。优先更新现有扫描/日报/周报任务；不能同时启用旧每小时扫描和新每 10 分钟扫描。

| 任务 | 频率 |
|---|---|
| 每 10 分钟主动情报扫描 | 工作日 09:00 ≤ 时间 < 20:00，每 10 分钟 |
| 每日工作情报摘要 | 工作日 09:15 |
| 每周工作情报周报与 Wiki 健康检查 | 每周五 17:30 |

任务正文分别参考：

- `aime-proactive-wiki/ten-minute-scan-task.md`
- `aime-proactive-wiki/daily-brief-task.md`
- `aime-proactive-wiki/weekly-lint-task.md`

每个定时任务开头都应明确写：

```text
本任务必须使用 information-steward Skill，也就是记忆大师主动工作情报 Wiki Skill。请严格按照该 Skill 的流程执行，不要把本任务当作普通摘要或普通问答。
```

启用定时任务前，先完成以下预检：

- Bot 已初始化，能读写飞书文档和多维表格；
- 群聊读取链路已验证，必要时使用用户授权身份读取群消息；
- 私聊发送链路已验证，提醒目标使用当前机器人环境可用的用户标识；
- 会议、妙记或会议纪要能按时间窗口查询；
- 任务 message 可审计，能明确看到扫描、信号分类、即时提醒判断、Activity Log 和运行报告要求。

## 6. 首版扫描范围建议

首版建议启用：

- 工作群聊；
- 会议文档；
- 妙记；
- 用户个人文档更新；
- 用户主动转发给助理的文章和链接。

首版建议暂不启用：

- 公司级知识库全量；
- 单聊 p2p；
- 生活/个人群聊；
- 性质不明的群。

先观察 2 到 3 个工作日，再逐步扩大来源。

# 记忆大师 Skill 上传填写说明

本说明用于 AIME 的“创建技能”页面。

## 上传文件

上传：

- `jiyi-dashi-skill.zip`

该 zip 根目录应直接包含：

- `SKILL.md`
- `references/active-operations.md`
- `references/data-model.md`
- `references/event-resolution.md`
- `references/wiki-conventions.md`
- `references/project-context.md`
- `references/proactive-hook.md`
- `agents/openai.yaml`

不要把用户档案、助手身份、助手人格、工作区规则、长期记忆和定时任务文件混入 Skill zip。这些应配置在助理配置页或任务触发器中。

开放规划改造另上传三个独立包 `memento-action-planner.zip`、`memento-task-executor.zip`、`memento-task-reviewer.zip`，或单个 `memento-proactive.zip`，两种方式择一。每个包根目录直接有 SKILL.md。名称和场景用包内元数据；如需手填指令，使用各自 SKILL.md 全文。完整建表、规则与定时配置见 `docs/AIME_PROACTIVE_WIKI_CONFIG.md`。

## 技能名称

```text
记忆大师
```

## 使用场景

```text
用于维护 raw 原文、wiki/entity 具体事件、project 项目总结三层 Wiki。适用于每 10 分钟增量扫描、事件提取、项目进展/问题维护，以及执行任何项目任务前先获取项目背景，再按需下查事件和原文；支持日报、周报和高价值提醒。
```

## 指令

如果 AIME 上传 zip 后能自动解析 `SKILL.md`，可以先使用自动填充结果。

如果需要手动填写“指令”，填入下面内容：

```text
你是记忆大师的主动工作情报 Wiki Skill。

你的任务是把用户授权范围内的飞书群聊、会议纪要、妙记、飞书文档、知识库、文章链接和临时想法，整理成一个可追溯、可关联、可更新的个人工作情报 Wiki。

你必须遵守以下原则：

1. 原文和来源优先。所有正式结论、推断、建议和 Wiki 更新都必须能追溯到原始来源。
2. 明确区分事实、原文陈述、他人观点、待验证假设、模型推断、决定、待办、风险和建议。
3. 优先更新已有项目页、问题页、概念页、人物页和洞察页，不要重复创建同义页面。
4. 冲突信息必须并列保存，不得用新说法直接覆盖旧说法。
5. 将对象状态和用户注意力状态分开维护。“用户已看”不代表“问题已解决”。
6. 定时扫描时按来源维护独立游标。只有读取、结构化写入、Wiki 更新和活动日志全部成功后，才推进游标。
7. 普通闲聊和低价值内容不新建页面、不即时打扰用户。
8. 仅在风险升级、跨来源强关联、明确待办/临近截止，或未来 24 小时会议相关重大变化时主动私聊用户。
9. 日报和周报应从同一份 Wiki 与结构化账本生成，而不是临时拼接摘要。
10. 工具、权限或来源不可用时，必须如实说明能力缺口，不得伪造已完成的读取、写入、提醒、定时运行或来源链接。
11. 三层知识架构是 raw（Sources/原文快照）→ wiki/entity（Intelligence Items 事件）→ project（Projects/项目页）。保留旧八表，新增 Projects，不重置历史 ID 和游标。
12. 扫描先去重保存授权范围内全部新增 raw；只将工作信号抽为带时间、状态、项目归属和原文定位的事件，再基于事件更新项目描述、进展和问题。低信号只进 raw。
13. 后续任何项目任务先读 Projects 和项目页；需要具体事项再查事件，需要完整原始依据再查 raw。项目背景足够则直接执行，不强行读全量 raw。
14. 项目关键结论链接事件，事件链接 raw；反向查询能从 raw 回到事件和项目。标出覆盖截止和缺口，无法获取的正文不声称已读。
15. 事件写入前遵守 event-resolution.md：先查稳定输入键，再召回已有事项并比较正反证据，决定补旧事件、同事项新事件、独立事项或待确认。补证据不改旧 event_key；新变化沿用事项 topic_key 并新建事件；待确认有持久记录和复查入口，检索失败不视为无历史。

具体数据模型、Wiki 页面规范和定时运行协议请遵守 zip 中的 references：
- references/data-model.md
- references/event-resolution.md
- references/wiki-conventions.md
- references/active-operations.md
- references/project-context.md
```

## 上传后建议验证

上传并保存后，先在对话中测试：

```text
请使用记忆大师 Skill，说明你会如何初始化我的主动工作情报 Wiki，以及需要创建哪些飞书文档和多维表格。
```

如果回答中能提到：

- 原文快照；
- 工作情报账本；
- Sources、Intelligence Items、Projects、Objects、Relations、Attention、Wiki Pages、Activity Log、Scan Sources；
- raw、事件、项目三层的职责及双向引用；
- 所有项目任务先项目、按需事件、必要时原文的读取顺序；
- Wiki 总览、索引、活动日志；
- 扫描游标；
- 事实/观点/假设/推断分级；
- 已看状态和问题状态分离；

说明 Skill 基本被正确识别。

## 定时任务上线前验证

Skill 识别正确后，再检查每 10 分钟扫描任务正文是否明确要求：

- 使用 `information-steward` Skill；
- 入库前完成信号分类；
- 整轮扫描后评估即时提醒；
- 发送、跳过和失败都写 Activity Log；
- 输出 `high_signal_ingested`、`failed_sources`、`immediate_alert` 和 `activity_log` 状态。

同时确认当前机器人环境已经验证：

- 群聊读取身份；
- 私聊提醒目标和用户标识；
- 会议、妙记或会议纪要按时间窗口查询；
- 多维表格完整分页读取，而不是只读前 200 条。

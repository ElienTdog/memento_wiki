# 飞书长期情报存储模型

将本模型实现为一个飞书多维表格；较长原文存放在飞书文档/云盘，并在表格中保留链接。字段名可按实际工具限制调整，但不要删除来源、确定性、状态、扫描来源与游标、Wiki 页面索引和注意力状态。

## 1. 来源 Sources

一条记录表示一个原始输入：一段聊天、文章、链接、会议记录或手动笔记。

| 字段 | 类型 | 说明 |
|---|---|---|
| `source_id` | 文本/自动编号 | 稳定唯一 ID |
| `source_type` | 单选 | 群聊、私聊、文章、链接、会议、手动笔记 |
| `title` | 文本 | 可读标题 |
| `source_url` | 链接 | 飞书消息、文档或网页原始入口 |
| `origin_id` | 文本 | 原始消息 ID、文档 ID 或网页规范化 URL；用于去重 |
| `revision_id` | 文本 | 消息版本、文档版本或最后修改标识；无法取得时留空 |
| `raw_snapshot` | 长文本/文档链接 | 原文或原文快照入口 |
| `captured_at` | 日期时间 | 信息产生或被收录的时间 |
| `author` | 人员/文本 | 原作者或发言人 |
| `conversation` | 文本 | 群、私聊或来源上下文 |
| `content_hash` | 文本 | 用于去重；无法计算时留空 |
| `capture_reason` | 单选/文本 | 用户转发、主动信号捕捉、补充证据 |

## 2. 信息单元 Intelligence Items

一条记录表示一个可单独判断和追溯的陈述或事项，不等同于一份来源。

| 字段 | 类型 | 说明 |
|---|---|---|
| `item_id` | 文本/自动编号 | 稳定唯一 ID |
| `item_type` | 单选 | 事件、事实、观点、假设、决定、问题、待办、风险、概念、参考资料、灵感 |
| `statement` | 长文本 | 简洁、原子化的表述 |
| `certainty` | 单选 | 已确认、原文明确、他人观点、待验证假设、模型推断 |
| `status` | 单选 | 活跃、未决、进行中、已解决、已关闭、已反驳、已替代、待归属 |
| `importance` | 单选 | 高、中、低 |
| `user_relevance` | 单选 | 高、中、低、未知 |
| `source_links` | 关联字段 | 至少关联一条 Sources；模型建议也必须关联依据 |
| `valid_from` | 日期时间 | 此表述开始适用的时间；未知则使用收录时间 |
| `last_seen_at` | 日期时间 | 最近一次被新来源提及或验证的时间 |
| `superseded_by` | 关联字段 | 后续替代它的 Information Item |

## 3. 对象 Objects

一条记录表示长期可复用的实体或主题。

| 字段 | 类型 | 说明 |
|---|---|---|
| `object_id` | 文本/自动编号 | 稳定唯一 ID |
| `object_type` | 单选 | 项目、问题域、概念、人物、团队、主题、文章集合 |
| `name` | 文本 | 规范名称 |
| `aliases` | 长文本 | 别名、缩写和常见写法 |
| `summary` | 长文本 | 基于当前证据的短说明；不是原文替代品 |
| `lifecycle_status` | 单选 | 活跃、暂停、已完成、历史、未知 |
| `related_items` | 关联字段 | 相关 Intelligence Items |

## 4. 关系 Relations

只记录有来源依据或明确标记为模型推断的关系。

| 字段 | 类型 | 说明 |
|---|---|---|
| `relation_id` | 文本/自动编号 | 稳定唯一 ID |
| `subject` | 关联字段 | 起点对象或信息单元 |
| `predicate` | 单选 | 属于、提及、提出、支持、反驳、导致、依赖、阻塞、替代、需要关注、可能关联 |
| `object` | 关联字段 | 终点对象或信息单元 |
| `confidence` | 单选 | 高、中、低 |
| `relation_status` | 单选 | 有效、待确认、已失效、已替代 |
| `evidence_sources` | 关联字段 | 支撑关系的 Sources |
| `reasoning` | 长文本 | 仅在模型推断或关系不直观时说明依据 |

## 5. 注意力状态 Attention

将用户的阅读/提醒状态与问题或待办的客观状态分开。

| 字段 | 类型 | 说明 |
|---|---|---|
| `attention_id` | 文本/自动编号 | 稳定唯一 ID |
| `target_item` | 关联字段 | 关联的 Intelligence Item |
| `attention_state` | 单选 | 未展示、已展示未看、已看、继续追踪、稍后提醒、不相关 |
| `last_sent_at` | 日期时间 | 上次推送时间 |
| `next_remind_at` | 日期时间 | 下次适合提醒的时间 |
| `reminder_reason` | 长文本 | 风险变化、持续未决、会议相关、用户主动保存等 |
| `alert_fingerprint` | 文本 | 问题/风险、触发原因和新增来源构成的提醒去重键 |
| `user_feedback` | 长文本 | 用户补充或纠正 |

## 6. Wiki 页面索引 Wiki Pages

一条记录表示一个由 LLM 维护、供用户阅读的 Wiki 页面。页面正文保存在飞书文档；本表是内容导向索引，不替代页面正文。

| 字段 | 类型 | 说明 |
|---|---|---|
| `page_id` | 文本/自动编号 | 稳定唯一 ID |
| `page_type` | 单选 | 总览、项目、问题、概念、人物、主题、洞察 |
| `title` | 文本 | 页面标题 |
| `page_url` | 链接 | 飞书文档入口 |
| `one_line_summary` | 文本 | 当前页面一句话摘要 |
| `page_status` | 单选 | 活跃、待复核、历史、草稿 |
| `related_objects` | 关联字段 | 对应 Objects |
| `related_items` | 关联字段 | 对应 Intelligence Items |
| `source_count` | 公式/数字 | 当前支撑页面的来源数 |
| `last_updated_at` | 日期时间 | 最后有实质变化的时间 |
| `last_linted_at` | 日期时间 | 最近一次健康检查时间 |

## 7. 活动日志 Activity Log

一条记录表示一次可审计的知识库维护动作。只追加，不修改历史记录。

| 字段 | 类型 | 说明 |
|---|---|---|
| `log_id` | 文本/自动编号 | 稳定唯一 ID |
| `occurred_at` | 日期时间 | 动作发生时间 |
| `operation` | 单选 | 收录、页面更新、问答沉淀、lint、用户纠正、提醒反馈 |
| `summary` | 长文本 | 发生了什么、为何发生 |
| `affected_pages` | 关联字段 | 受影响 Wiki Pages |
| `affected_sources` | 关联字段 | 相关 Sources |
| `requires_review` | 复选框 | 是否存在待用户确认事项 |

## 8. 扫描来源与游标 Scan Sources

一条记录表示一个可被定时任务增量读取的信息源。群聊、会议文档、文档空间或文档查询各自维护独立游标；失败的来源不得推进游标。

| 字段 | 类型 | 说明 |
|---|---|---|
| `scan_source_id` | 文本/自动编号 | 稳定唯一 ID |
| `source_kind` | 单选 | 群聊、会议文档、文档空间、文档更新查询 |
| `source_locator` | 文本/链接 | 群 ID、文档空间 ID、查询条件或入口链接 |
| `enabled` | 复选框 | 是否参与定时扫描 |
| `last_success_at` | 日期时间 | 最近一次完整成功扫描时间 |
| `cursor_value` | 长文本 | 最近成功读取到的消息 ID、版本 ID 或修改时间 |
| `last_run_status` | 单选 | 从未运行、成功、部分失败、失败 |
| `last_error` | 长文本 | 最近失败原因；成功后可保留最近一次历史说明 |
| `failure_started_at` | 日期时间 | 连续失败开始时间；成功后清空 |
| `scan_scope_note` | 长文本 | 用途、过滤条件或特殊上下文说明 |

## 关系与状态规则

- 一条来源可以支撑多条信息单元；一条信息单元可以由多条来源共同支撑。
- 一条问题、假设或决定可以由多个对象和关系表达；不要将其复制进每个项目的独立字段。
- `已看` 仅更新 Attention，不更新 Intelligence Item 的 `status`。
- 只有来源明确确认完成、取消或替代时，才更新问题或待办的 `status`。
- 遇到冲突时，新建对应的信息单元和关系，不覆盖原有单元；以状态和替代关系表达时间变化。
- 对没有可靠关联的信息，创建来源和信息单元，令其 `status=待归属`；不要建立低可信的伪关系。
- 每次新建或实质更新 Wiki 页面时，更新 Wiki Pages 并追加一条 Activity Log；不要为了格式变化或无意义改写反复刷新 `last_updated_at`。
- 日报、周报和问答优先从 Wiki Pages 定位上下文，再用 Sources、Intelligence Items 和 Relations 核实关键主张。
- 每个 Scan Sources 的游标仅在该来源的增量读取、账本写入、Wiki 更新（如需要）和活动日志均成功后推进。单个来源失败不阻塞其他来源，但必须将该来源标记为失败并在下次运行补扫。
- 创建 Sources 前，优先按 `origin_id + revision_id` 去重；无法取得稳定标识时，使用规范化来源链接与内容哈希。创建即时提醒前，检查 Attention 中 24 小时内相同的 `alert_fingerprint`。

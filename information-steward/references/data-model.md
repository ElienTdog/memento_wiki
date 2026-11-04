# 三层项目 Wiki 的飞书存储模型

将本模型实现为现有飞书多维表格的增量改造；较长原文存放在飞书文档/云盘，并在表格中保留链接。三层是知识层次，不是三种存储工具：

| 知识层 | 主表 | 可读内容 | 职责 |
|---|---|---|---|
| raw | `Sources`（复用） | 原文快照 | 保留授权扫描范围内的新消息、文档、会议纪要和版本证据 |
| wiki/entity | `Intelligence Items`（复用，事件视图） | 事件记录，必要时事件页 | 提取带时间、状态、项目归属的原子事件 |
| project | `Projects`（新增） | 项目页 | 基于事件维护项目描述、进展、问题、状态和背景 |

保留旧八张表，新增 `Projects`，共九张；`Objects` 的人物、概念、问题域等作为辅助对象，不是第四层。保留旧非事件型 Items 作为兼容资料，不批量改成虚构事件。字段名可按工具限制映射，实际表/字段/记录 ID 必须读取真实返回，并记录在资源映射中。

新增共同字段：`is_test`（复选框，默认 false）；测试记录和页面不进入真实任务背景、日报或提醒。关联字段必须绑定明确的目标表，不能在同一个关联字段中混放不同表的 record_id。

本文字段名是逻辑名；读写前加载已验证的 resource-map，以 `(实际 table_id, 逻辑字段名)` 为键，不能用裸字段名跨表映射。`target_objects` 始终只关联 Objects。旧 `source_links` 为单向时原样保留，新建 `raw_links_v2` 双向关联 Sources（反向 `related_events_v2`），回填旧关联；映射 `Intelligence Items.source_links → raw_links_v2 的字段 ID`、`Sources.related_events → related_events_v2 的字段 ID`；Wiki Pages.source_links 与 Projects.related_events 保持各自目标，不受此切换影响。切换后所有流程只读写映射后的规范链，旧字段仅作迁移前历史兼容，不继续双写。旧字段本来已满足双向语义时直接复用，不额外新建。

## 1. 来源 Sources

一条记录表示一个原始输入：一段聊天、文章、链接、会议记录或手动笔记。

| 字段 | 类型 | 说明 |
|---|---|---|
| `source_id` | 文本/自动编号 | 稳定唯一 ID |
| `source_type` | 单选 | 群聊、私聊、飞书文档、会议纪要、妙记、文章、链接、会议、手动笔记；兼容旧选项 |
| `title` | 文本 | 可读标题 |
| `source_url` | 链接 | 飞书消息、文档或网页原始入口 |
| `origin_id` | 文本 | 原始消息 ID、文档 ID 或网页规范化 URL；用于去重 |
| `revision_id` | 文本 | 消息版本、文档版本或最后修改标识；无法取得时留空 |
| `raw_snapshot` | 长文本/文档链接 | 原文或原文快照入口 |
| `captured_at` | 日期时间 | 系统收录时间；不得冒充信息产生或事件发生时间 |
| `author` | 人员/文本 | 原作者或发言人 |
| `conversation` | 文本 | 群、私聊或来源上下文 |
| `content_hash` | 文本 | 用于去重；无法计算时留空 |
| `capture_reason` | 单选/文本 | 用户转发、主动信号捕捉、补充证据 |
| `source_created_at` / `source_modified_at` | 日期时间 | 来源实际创建/修改时间；未知留空 |
| `scan_source` | 关联→Scan Sources | 哪个扫描来源采集到此记录 |
| `message_ids` | 长文本 | 聊天片段中的稳定消息 ID、顺序；快照保留发言人、时间、回复链及逐条原文 |
| `capture_status` | 单选 | 完整、部分、仅元数据、不可访问；正文未读到不标完整 |
| `previous_revision` | 关联→Sources | 同一来源上一版本；修改/撤回用新版本记录，不覆盖旧快照 |
| `related_events` | 反向关联→Intelligence Items | 由事件 `source_links` 反查使用此 raw 的事件；由此反查项目 |
| `processing_stage` | 单选 | 表示下一待处理阶段：raw 待补全、待提取、待项目聚合、待审计、完成；事件已写但项目失败时为待项目聚合；不能代替回读相关事件/页面验证 |
| `snapshot_attempts` | 长文本 | 同一来源版本的历次采集时间、快照入口、完整性和错误；只追加，保留早先不完整快照 |

raw 内容只追加；分类、关联和反向引用是可维护的元数据，不属于原始正文。低信号也保存 raw，但不强行提取事件。无法取得正文时保留入口和缺口，不用摘要替代原文，不编造历史版本。

同一版本后来可读正文时，复用原 source_id 并追加新完整快照与 snapshot_attempts，raw_snapshot 元数据指向已验证完整版本，capture_status 更新；不改写早先快照。读取到的实际版本若已经变化，则新建该版本 raw，不能用当前正文补成旧版本。

缺失版本不可核验时维持旧记录不完整：新读取正文创建独立 Sources 记录，revision_id 留空并标“版本未知”，以 `(origin_id 或规范化来源链接, content_hash)` 先查重再写；已有同键则复用新记录。旧记录的 snapshot_attempts 追加本次读取说明与新 source_id，不把新正文挂成旧版本的完整快照。无法计算哈希时记录去重能力缺口，以已有入口/明确修改标识核对，不随机新建重复版本。完整性是已读正文，不等于历史版本已确认。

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
| `user_relevance_reason` | 单选/文本 | 与用户相关的原因，例如点名、负责项目、会议相关、截止临近、风险升级 |
| `source_links` | 关联字段 | 至少关联一条 Sources；模型建议也必须关联依据 |
| `valid_from` | 日期时间 | 此表述开始适用的时间；未知则使用收录时间 |
| `last_seen_at` | 日期时间 | 最近一次被新来源提及或验证的时间 |
| `superseded_by` | 关联字段 | 后续替代它的 Information Item |
| `event_type` | 单选 | 仅事件型 item 使用：状态变化、风险升级、待办产生、决定确认、阻塞出现、阻塞解除、反证出现、关系发现、背景补充 |
| `actor` | 人员/文本 | 触发或表达该事件的人；未知则留空 |
| `owner` | 人员/文本 | 需要负责后续动作的人；没有明确负责人则留空 |
| `target_objects` | 关联字段 | 该事件归属或影响的项目、问题、人物、概念或主题 |
| `previous_state` | 文本 | 事件发生前的状态；未知则留空，不要编造 |
| `new_state` | 文本 | 事件发生后的状态；无法确认时写待确认 |
| `state_change_reason` | 长文本 | 为什么认为状态发生变化，必须引用来源或说明不确定性 |
| `due_at` | 日期时间 | 明确截止时间；来源没有给出则留空 |
| `impact` | 长文本 | 对项目、会议、决策或用户工作的影响 |
| `project_links` | 双向关联→Projects | 明确归属/影响的项目；反向字段 `related_events`；允许多个项目 |
| `project_assignment` | 单选 | 已归属、待确认、待归属；正式项目聚合只使用已归属记录 |
| `assignment_reason` | 长文本 | 项目归属依据，引用原文定位或已验证别名；群名/相同人物只作线索 |
| `event_at` | 日期时间 | 事件实际发生时间；无法确定留空 |
| `event_time_basis` | 单选 | 原文明确、来源时间、未知；来源时间是有标记的代理时间 |
| `recorded_at` | 日期时间 | 事件入库时间；与 `event_at` 分开 |
| `evidence_locator` | 长文本 | 各 source_id 对应消息 ID、文档章节/段落或纪要条目，不只指向整篇文档 |
| `event_key` | 文本 | raw 稳定 ID/版本＋原子事项定位＋事件类型构成的去重键；重试不重新随机生成 |
| `topic_key` | 文本 | 同一问题/待办的连续事件归组键，不用新变化覆盖旧事件 |

### 事件型信息单元约定

`item_type=事件` 表示一次原子工作变化，不是聊天摘要。一个来源可以抽出多个事件，但每个事件只表达一个清晰变化，例如风险升级、待办产生、决定确认、阻塞解除或反证出现。

事件型 item 必须尽量回答：

- 发生了什么变化；
- 变化属于或影响哪个长期对象；
- 变化前后状态是什么；
- 谁触发、谁负责、何时需要处理；
- 为什么与用户有关；
- 哪条来源支撑这个判断。

项目文档/纪要中的重要背景可以记录为 `event_type=背景补充`，说明它补充了哪个项目背景；不虚构状态变化。无工作信号的内容只保留 raw。缺少项目归属时留在待归属队列；不能用虚构的“未知项目”冒充正式项目。

新变化新增事件，原有事件的证据/归属纠正可更新并记录日志。`status` 是事项的当前处理/有效状态，`previous_state`、`new_state` 是该次事件记录的历史前后状态；不能因后续完成而改写旧事件当时的事实。`valid_from` 兼容旧字段，其收录时间回退值不能当成真实 `event_at`。

写入前按 `event-resolution.md` 做候选召回与证据比较。补旧事件保留其 event_key，另将本次稳定 resolution_key → item_id 写入 Activity Log.summary；同事项新变化沿用 topic_key 并新建事件。四类判定和重试映射复用现有日志，不要求新增表。事项关系待确认时暂留 raw 待审计并记录覆盖缺口，不伪造独立事件；若只是项目归属不明，则仍可提取事件，project_assignment=待归属/待确认。

已注明“重复事件合并”的 superseded_by 映射，读取与聚合使用其规范主事件并去重，保留旧 item_id 的兼容入口和审计历史；正常的决定替代/状态变化仍是不同历史事件，不按重复记录删除或排除。明确撤回/反证可更新当前 status 和替代关系，不能改写 event_at、previous_state/new_state 等历史字段。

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
| `canonical_project` | 关联→Projects | 仅旧项目对象使用；指向迁移后的唯一项目记录，旧 object_id 保留 |

新增项目写入 `Projects`。旧 `object_type=项目` 只作兼容入口，不继续作为另一份项目状态主表。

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

旧 `subject/object` 字段原样保留。新增跨层关系使用 `subject_layer` / `object_layer`（raw、entity、project、object 单选）和 `subject_id` / `object_id`（对应稳定业务 ID 文本），读取时按层回查目标表，避免假设关联字段支持多表目标。三层的主要归属链以 `source_links` 和 `project_links` 为准；Relations 只补充支持、反驳、依赖、阻塞等关系。每条关系仍需 `evidence_sources`。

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
| `page_type` | 单选 | 总览、项目、事件、问题、概念、人物、主题、洞察、system |
| `title` | 文本 | 页面标题 |
| `page_url` | 链接 | 飞书文档入口 |
| `one_line_summary` | 文本 | 当前页面一句话摘要 |
| `page_status` | 单选 | 活跃、待复核、历史、草稿 |
| `related_objects` | 关联字段 | 对应 Objects |
| `related_items` | 关联字段 | 对应 Intelligence Items |
| `source_count` | 公式/数字 | 当前支撑页面的来源数 |
| `last_updated_at` | 日期时间 | 最后有实质变化的时间 |
| `last_linted_at` | 日期时间 | 最近一次健康检查时间 |
| `layer` | 单选 | raw、entity、project、system、辅助 |
| `related_projects` | 关联→Projects | 项目页对应唯一项目，事件页对应其项目 |
| `source_links` | 关联→Sources | 关键证据入口；项目关键结论仍须经过事件引用 |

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
| `run_id` | 文本 | 本次扫描/迁移/任务的稳定运行 ID |
| `affected_events` / `affected_projects` | 关联→Intelligence Items / Projects | 分别创建两个目标明确的关联字段 |
| `result` | 单选 | 成功、部分失败、失败、跳过 |
| `context_read_path` | 长文本 | 项目任务实际读取的 project/item/source ID、顺序、覆盖截止和缺口；不记录隐式推理 |

事件判定在 summary 中保存 `event-resolution.md` 的结构化回执：稳定 resolution_key、规则版本、候选/检索范围、支持与反对证据、四类决定、目标和写入结果。planned、applied、failed 只追加；pending 判定标 requires_review=true 并关联 Sources。它是现有日志的约定，不新增另一份事件主表。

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
| `project_hints` | 关联→Projects | 来源常见项目，仅作归属线索，不把整群所有消息自动归属 |
| `window_end` | 日期时间 | 本轮固定读取上界；处理期间新增内容进入下一轮 |
| `processing_run_id` / `lease_until` | 文本 / 日期时间 | 同来源运行锁；扫描、日报补扫与迁移均不得重叠写入 |

游标使用来源接口返回的消息/版本标识或 `(更新时间, 稳定 ID)`，不能只存当前时间跳过尚未处理的信息。按时间查询时保留短重叠窗口，以稳定 ID/版本去重；迟到信息、消息编辑、文档更新由修改时间/版本查询补获。新群、新文档和新纪要须通过可用的发现接口持续登记；不能只扫描初始化时已知文档。无法发现的类别列为覆盖缺口。

## 9. 项目 Projects

一条记录表示一个项目，项目层是未来任务的背景入口。先按名称、别名和已有项目对象消歧；一个项目可以对应多个群和文档，一群可以涉及多个项目。

| 字段 | 类型 | 说明 |
|---|---|---|
| `project_id` | 文本/自动编号 | 稳定唯一 ID，迁移可复用旧项目 object_id |
| `name` / `aliases` | 文本 / 长文本 | 正式名称、别名和简称 |
| `description` | 长文本 | 项目是什么、为何做、边界和用户角色；逐项带事件引用 |
| `goal` / `scope` | 长文本 | 有来源的目标和范围；未知标注待补 |
| `lifecycle_status` | 单选 | 活跃、暂停、已完成、已取消、待确认 |
| `current_phase` | 文本 | 当前阶段，未知则待确认 |
| `current_progress` | 长文本 | 当前进展，关键句注明 item_id/事件链接 |
| `open_issues` | 长文本 | 未决问题、风险/阻塞、影响、负责人及事件引用；无依据的负责人留空 |
| `decisions` / `next_actions` | 长文本 | 有依据的决定、下一步及事件引用；建议标模型建议 |
| `owner` / `user_role` | 人员/文本 | 有来源的负责人和用户参与关系 |
| `related_events` | 反向关联→Intelligence Items | `project_links` 的反向字段，包括历史事件，不能仅保留最近事件 |
| `summary_event_links` | 关联→Intelligence Items | 当前描述、进展、问题和状态直接采用的事件集合 |
| `status_basis` | 长文本 | 项目状态依据的事件 ID 和原文定位，不由事件数量/最新一条推断完成 |
| `related_sources` | 关联→Sources | 从已归属事件推导的 raw 集合；不作为跳过事件层的依据 |
| `page_url` | 链接 | 项目页入口，复用已有页面 |
| `related_projects` | 关联→Projects | 有依据的项目依赖/关联；关系证据另记 Relations |
| `last_event_at` | 日期时间 | 最新事件时间，不是最后扫描时间 |
| `last_compiled_at` | 日期时间 | 最近成功聚合时间；无实质变化不反复改写进展 |
| `coverage_through` | 日期时间 | 项目相关启用来源全部成功覆盖的共同截止；取最早成功覆盖时间 |
| `coverage_status` | 单选 | 完整、存在缺口、待建立 |
| `coverage_gaps` | 长文本 | 失败/未纳入来源、未读文档、待归属事件、待审计的事项判定或历史未回溯说明 |
| `needs_review` | 复选框 | 冲突、过期或缺证时置 true；不能把聚合时间当事实新鲜度 |

项目聚合按实际事件时间和证据有效性整理：迟到旧事件补入历史，不倒退覆盖已确认的新状态；原文修订/撤回可以改变有效性，但须保留旧版本。冲突并列列出，项目状态标待确认或保留最近有依据的状态并说明缺口。单个阻塞解除不等于整个项目完成。

## 双向引用的实现与验收

1. `Intelligence Items.source_links → Sources`，反向 `Sources.related_events`。
2. `Intelligence Items.project_links → Projects`，反向 `Projects.related_events`。
3. `Projects.related_sources → Sources` 是事件来源集合的派生索引；项目页逐句链接事件，事件记录链接 raw 和具体原文定位。
4. raw 快照正文不可改写；在 Sources 记录/独立引用索引里展示“被哪些事件使用、归属哪些项目”，由事件反查，不把回链插进原文。

优先新建双向关联字段并读取平台生成的反向字段，避免另建同名重复字段；旧单向关联保留并补建新字段，不直接转换字段类型。工具不支持双向关联时，显式维护两侧关联字段并逐项核验，回执标明此降级方案。正文链接与表格关系都必须可打开，不能仅填项目名字或一段文本 ID。

飞书提供双向关联字段，具体行为见 [官方说明](https://www.larksuite.com/hc/zh-CN/articles/360048488383-%E4%BD%BF%E7%94%A8%E5%A4%9A%E7%BB%B4%E8%A1%A8%E6%A0%BC%E5%8F%8C%E5%90%91%E5%85%B3%E8%81%94%E5%AD%97%E6%AE%B5)。实际创建能力仍需在部署环境验证。

## 关系与状态规则

- 一条来源可以支撑多条信息单元；一条信息单元可以由多条来源共同支撑。
- 先从高信号来源抽取原子事件，再将事件归属到项目、问题、人物、概念或主题；项目和问题是长期对象，不是抽取单元。
- 一条问题、假设或决定可以由多个对象和关系表达；不要将其复制进每个项目的独立字段。
- `已看` 仅更新 Attention，不更新 Intelligence Item 的 `status`。
- 只有来源明确确认完成、取消或替代时，才更新问题或待办的 `status`。
- 遇到冲突时，新建对应的信息单元和关系，不覆盖原有单元；以状态和替代关系表达时间变化。
- 有工作信号但没有可靠项目关联时，保存 raw 并提取事件，令其 project_assignment=待归属/待确认；补旧事件还是新事件仍不明确时，按 event-resolution.md 暂留待审计，不制造重复事实。无工作信号只保留 raw，不建立低可信的伪关系。
- 每次新建或实质更新 Wiki 页面时，更新 Wiki Pages 并追加一条 Activity Log；不要为了格式变化或无意义改写反复刷新 `last_updated_at`。
- 项目任务、日报和周报先定位 `Projects` 和项目页，再按需查 `Intelligence Items`，最后查 `Sources` 原文；不从全量 raw 临时拼项目背景。例外与缺口处理见 `project-context.md`。
- 每个 Scan Sources 的游标仅在该来源的增量读取、账本写入、Wiki 更新（如需要）和活动日志均成功后推进。单个来源失败不阻塞其他来源，但必须将该来源标记为失败并在下次运行补扫。
- 创建 Sources 前，优先按 `origin_id + revision_id` 去重；无法取得稳定标识时，使用规范化来源链接与内容哈希。创建即时提醒前，检查 Attention 中 24 小时内相同的 `alert_fingerprint`。

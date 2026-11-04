# 定时任务：每 10 分钟三层 Wiki 增量维护

本任务必须使用 `information-steward` Skill，严格遵守 `active-operations.md`、`data-model.md`、`event-resolution.md` 和 `wiki-conventions.md`。

时区 Asia/Shanghai；工作日 09:00 ≤ 时间 < 20:00 每 10 分钟运行。扫描时段外新增在下一轮从旧游标补扫；不重置游标。

依次执行：持续发现授权范围的新群/文档/纪要来源；对启用 Scan Sources 获得同来源运行锁、读取旧游标并固定上界；完整分页读取新增原始对话、新建/更新文档、会议纪要和妙记；先去重保存 raw；抽取工作事件并写发生时间/入库时间、状态、项目归属与原文定位；建立 raw ↔ 事件 ↔ 项目引用；基于事件更新 Projects、项目页、索引和活动日志；必要写入全部成功后提交该来源游标；整轮完成后再评估即时提醒。

护栏：

- 低信号保存 raw，停在第一层，不建事件/项目页、不打扰。
- 同一项目跨群使用稳定 project_id；同群不自动归属一个项目；一个事件可影响多个项目；不确定归属进入待确认队列，不进入正式项目聚合。
- 群聊按回复链/相邻主题保留必要上下文，按消息 ID/版本判重，跨扫描窗口不重复生成事件。
- 事件写入前先查稳定输入键，召回跨群/跨时间候选并比较正反证据；补旧事件复用 item_id，同事项新变化新建事件并沿用 topic_key。待确认保存 raw/回执/缺口并待审计，不按群或相似词强合并；检索失败保留旧游标。事件判定/写入单写者串行。
- 文档保留原始入口、版本和正文；仅标题、权限受限或正文未读须标记缺口，不能假装完整采集。
- 读取账本及来源须完整分页；同来源扫描、迁移、日报补扫不能并发；同项目聚合串行重读。
- raw 成功但事件/项目/日志失败时保留旧游标，下次只补失败阶段；单个来源失败不阻塞其他来源。
- 成功入库游标不因提醒发送失败回退；Attention 保存指纹并独立重试提醒。
- 即时提醒仅按原有高价值门槛，发送/跳过/失败都写 Activity Log；无候选保持静默。

运行报告至少包括 raw_captured、raw_incomplete、events_created、events_updated、projects_updated、unassigned_events、event_resolution_counts（supplement/continue/new/pending）、resolution_failed、pending_resolution_sources、coverage_through、failed_sources、cursor_committed、immediate_alert、activity_log，并兼容 high_signal_ingested。失败写明来源、层、影响范围和补扫起点。

## 开放分析与执行衔接

如本人已配置主动模式，三层维护完成后执行 [主动调度增量](../proactive/dispatch-task.md)。配置任务正文时粘贴增量全文。仅本入口派发和续办，使用实际可靠串行机制，按任务与目标互斥。采集游标与派发/执行独立记账。日报、周报补扫跳过此阶段。

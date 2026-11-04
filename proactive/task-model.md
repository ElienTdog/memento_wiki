# Action Runs 与模块接口

只新增一张受限 Action Runs，复用既有 Activity Log。业务 ID 与飞书 record_id 分别记录。跨 Base 用可打开且可回读的记录链接。同一项目的两个独立交付目标可以有两个 task_id。

## 表字段

| 字段 | 类型 | 内容 |
| --- | --- | --- |
| task_id | 文本/自动编号，主字段 | 一次分配后稳定 |
| proposal_id | 文本 | 已持久分析回执内的新任务提议 ID，重试查回用 |
| project_id | 文本 | 已验证项目 ID |
| project_ref | 关联或链接 | 真实项目记录 |
| target_refs | 长文本 | 目标对象、文档、任务的实际 ID、URL、版本 |
| source_refs | 长文本 | 触发事件、raw 定位及有效性 |
| goal | 长文本 | 可验收的目标和预期价值 |
| plan_revision | 数字 | 从 1 递增 |
| plan | 长文本 JSON | 步骤、能力、依赖、权限、预期结果及停止条件 |
| acceptance | 长文本 JSON | 稳定 criterion_id、要求、检查方式及所需证据 |
| authorization_ref | 长文本 | 本人配置入口及当前版本 |
| state | 单选 | queued/running/waiting_user/waiting_dependency/verifying/blocked/completed/canceled |
| checkpoint | 长文本 JSON | 当前步骤、action_id、payload、实际结果、回读、计数及恢复条件 |
| decision | 长文本 JSON | 当前请求与真实回执，历史放追加日志 |
| artifacts | 长文本 JSON | 实际产物 ID、URL、版本、关联动作与验收 |
| due_at | 日期时间，可空 | 有来源的业务时限 |
| next_check_at | 日期时间，可空 | 有意义的复查时间 |
| resume_condition | 长文本 | 何种变化才能继续 |
| updated_at | 日期时间 | 实际变更时间 |

运行锁使用平台真实调度机制，表中只镜像运行信息。Activity Log 的 operation 增加“主动执行”，或使用兼容值并以 [MEMENTO_ACTION] 标记 summary。保存 assessment_id、proposal_id、task_id、plan_revision、stage、reason、旧/新状态、计划快照或受限快照入口、结果与回执。内容权限取最小可见范围，广泛可读日志只放必要定位。

派发账本复用此追加日志：analysis_planned → analysis_completed → task_bound，失败另记 dispatch_failed。每项带固定 input_refs（含来源版本）、proposal_id（生成后）、task_id/record_id（绑定后）、实际时间及错误。对账必须补齐 analysis_planned 后中断、已有判定但未建单、建单成功但未绑定三种中断。无任务判定也保存 analysis_completed，以免重复分析。

## 规划输出

结构包含 assessment_id、input_refs、context_read_path、candidate_tasks、decisions。每项 decision 使用 record_only / enrich / start / continue / replan / ask；附 supporting_evidence、opposing_evidence、reason 和缺口。start 项有 proposal_id、目标、步骤、验收、权限、停止和复查条件，现有任务项指向真实 task_id。可以一轮产生多个有独立目标的候选，调度按优先级串行推进。

enrich 表示定向补查，查询本身也须获准。补查仍不足时记录待证据及恢复条件。ask 用于决定会改变目标或动作范围的情况，能够独立完成的获准工作可先推进。置信度不作唯一阈值。

仅为已存在任务补来源可用 continue，保持计划版本。撤回或取消作为 continue 的待核验变化提交验收阶段，由 close 结果关闭执行单。工具或权限缺失为 blocked，已知外部业务依赖等待为 waiting_dependency。

## 执行输出

返回 task_id、plan_revision、step_results、artifact_refs、unmet_criteria、next_state 和恢复条件。每个 step_result 有 step_id、action_id、权限依据、实际工具结果和回读。执行模块提交 verifying 或等待状态，不自行以“已写文件”宣布业务完成。

## 验收输出

返回 task_id、plan_revision、criterion_results、outcome、required_followup、resume_condition。每个 criterion_result 为 pass/fail/unknown，必须有实际 evidence_refs 或缺口。总体 pass 需所有必要标准 pass；具体可修复缺项为 rework，新信息改变路径为 replan，缺依赖为 wait，明确撤销或失去意义为 close。close 的关闭原因区分取消、过期或已有可信替代结果。

调度映射：pass → completed；rework → queued（超限 blocked）；replan → 规划阶段，计划持久化且可执行后 queued，否则对应等待状态；wait → waiting_user / waiting_dependency / verifying / blocked，必须注明原因；close → canceled。等待决定期间仍可推进独立获准步骤，整单状态反映下一阻塞点。取消只停止未来动作，已有副作用保留并按当前授权另行处理。

步骤级结果保留各自状态。整单聚合顺序：已撤销目标 canceled；持有实际执行权且在执行 running；有未知副作用 verifying，优先核实并阻止依赖它的动作；其余有可执行步骤 queued；全部必要标准通过 completed；剩余步骤按 blocked、waiting_user、waiting_dependency 的顺序取首个状态，并保留其他步骤的等待原因。无可执行步骤但待最终验收为 verifying。调度器仍检查所有步骤的有效唤醒，不因聚合状态漏掉已到来的本人决定。

模板中的 null 表示尚未填写，不能直接作为运行输入。event_resolution 与 task_disposition 分别保存事项判定和任务判定。start 要求有效项目归属、非空目标/价值/步骤/验收/停止条件、proposal_id 和每步权限；continue/replan 要求已存在 task_id；record_only/enrich 不得伪造业务动作。验收 outcome 必须显式选取，pass 要求每项必要标准有回读证据。

## 排队与能力缺口

有效本人决定和待核实动作优先，其次按有依据的截止时间、影响、依赖解锁价值排序，稳定 task_id 作平局排序。缺截止时间合法。工具能力缺失和业务取舍分别记录，批准业务计划不会创造工具能力。

旧固定工作流执行单迁移时先盘点和备份，以原 record_id 建立 task_id 映射，保存旧 task_key 和规则版本到日志。已有产物先核实，旧待审批请求标需复核。运行新系统前结束旧写入任务，确认同一目标只有一个写入者。无旧执行单时直接创建新表。

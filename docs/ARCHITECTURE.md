# 架构设计

记忆大师采用“配置层 + Skill 层 + 存储层 + 定时任务层”的结构。这样做的目的，是避免把所有能力写进一个长 prompt 里。

## 总体结构

```text
用户 / 飞书工作流
        │
        ▼
记忆大师助理配置
  ├─ 用户档案：用户是谁、偏好是什么
  ├─ 助手身份：记忆大师是谁、负责什么
  ├─ 助手人格：怎么表达、怎么互动
  ├─ 工作区规则：不可违背的硬约束
  └─ 长期记忆：稳定偏好、项目别名、长期主题
        │
        ▼
information-steward Skill
  ├─ 收录信息
  ├─ 抽取原子工作事件与信息单元
  ├─ 建立对象与关系
  ├─ 更新 Wiki
  ├─ 判断主动触达
  ├─ 生成日报 / 周报
  └─ Wiki 健康检查
        │
        ▼
飞书存储层
  ├─ 原文快照
  ├─ 工作情报账本
  └─ 工作情报 Wiki
        │
        ▼
定时任务
  ├─ 每 10 分钟扫描
  ├─ 每日摘要
  └─ 每周周报与 lint
```

## 与普通 Agent Memory 的区别

普通 Agent Memory 往往把“记忆”理解为偏好、事实片段或向量检索结果。记忆大师更接近一个持续维护的工作情报系统：

| 维度 | 普通 Agent Memory | 记忆大师 |
|---|---|---|
| 记忆对象 | 偏好、事实片段、历史对话 | 来源、事实、假设、对象、关系、状态、时间线 |
| 存储方式 | 长期记忆或向量库 | 原文快照 + 多维表格账本 + Wiki |
| 可追溯性 | 不一定保留来源 | 每个结论必须链接来源 |
| 状态演变 | 通常弱 | 问题、待办、假设、决定都有状态 |
| 用户注意力 | 通常不建模 | Attention 单独维护已看、追踪、稍后、不相关 |
| 主动性 | 多为用户查询触发 | 定时扫描，达到门槛才触达 |

## 与 Karpathy LLM Wiki 思路的关系

Karpathy 的 LLM Wiki 思路强调：

- 原文是不可变的事实底座；
- LLM 维护一个可读、可演进的 Wiki；
- 通过 schema / instructions 约束 Wiki 结构；
- 通过 ingest、query、lint 让知识库持续变好。

记忆大师继承这些思想，并针对办公场景增加了：

- 飞书群聊、会议、文档的增量扫描；
- Scan Sources 和游标，避免重复处理；
- Sources / Items / Objects / Relations / Attention 等结构化账本；
- 先抽取原子工作事件，再归属到项目、问题、人物、概念或主题；
- 状态演变和冲突并列保存；
- 主动提醒和日报周报机制；
- “用户已看”与“问题已解决”的分离。

## 三层项目知识架构

知识按 raw → wiki/entity → project 维护；任务按 project → wiki/entity → raw 按需读取。表格和文档是承载工具，不是独立知识层。

```mermaid
flowchart LR
  R[raw：原始对话 / 文档 / 纪要快照] -->|提取并引用原文| E[wiki/entity：时间 / 状态 / 项目归属的事件]
  E -->|基于事件聚合| P[project：描述 / 进展 / 问题 / 状态]
  P -->|任务需要细节时| E
  E -->|需要证据和完整要求时| R
```

| 层 | 飞书主表 | 可读入口 | 权威内容 |
|---|---|---|---|
| raw | 复用 Sources | 原文快照/原始入口 | 原始正文、版本、来源时间、采集状态 |
| wiki/entity | 复用 Intelligence Items 事件视图 | 事件记录，复杂事件页 | 原子事件、时间、状态、项目归属和证据定位 |
| project | 新增 Projects | 项目页与项目索引 | 基于事件的项目背景、进展、问题、决定和下一步 |

旧八表保留，增加 Projects 后为九表。Objects 保留人物/概念/问题域等辅助对象，旧项目对象指向 Projects；Relations 维护有依据的依赖/支持/反驳；Attention 保持用户已读与客观状态分离；Wiki Pages、Activity Log、Scan Sources 负责索引、审计和增量游标。

原文低信号也保存，但不形成事件/项目噪声。事件引用 raw，项目关键结论引用事件；反向关联使 raw 可以反查事件和项目。项目覆盖截止与聚合时间分离，不能以新生成摘要掩盖旧证据/失败来源。

数据字段见 [data-model.md](../information-steward/references/data-model.md)，任务背景读取见 [project-context.md](../information-steward/references/project-context.md)，现有资源迁移见 [THREE_LAYER_MIGRATION.md](THREE_LAYER_MIGRATION.md)。

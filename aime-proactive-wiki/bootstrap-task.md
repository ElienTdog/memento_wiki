# 一次性初始化 / 迁移任务

本任务必须使用 `information-steward` Skill，读取 data-model.md、wiki-conventions.md 和 active-operations.md。

先查现有资源并列出链接、表/字段 ID、记录数量、页面、游标和任务。已有工作情报账本/Wiki 时执行三层迁移，绝不再次初始化、重置游标或删除旧数据；完整步骤见交付的三层改造方案。

新系统才执行：

1. 创建 `工作情报 Wiki`，包含 `raw 原文快照`、`wiki 事件`、`projects 项目`。
2. 创建账本九张表：Sources、Intelligence Items、Projects、Objects、Relations、Attention、Wiki Pages、Activity Log、Scan Sources。按 data-model.md 建字段，读取真实 ID，建立双向关联。
3. 创建项目总览/索引和活动日志；创建 raw、事件、项目视图，项目视图作为默认入口。
4. 登记已授权工作群、文档新建/更新、纪要/妙记发现来源及独立游标。无法发现或读取的类别记为覆盖缺口。
5. 对新系统建立首次基线，不全量回溯历史。对已有 Wiki 必须保留旧游标，并迁移已保存的历史资料；不能用“新基线”跳过积压信息。
6. 记录资源映射、基线/迁移结果、缺口与后续计划。项目、事件、原文均须可相互溯源。

完成后返回真实资源链接、九表/字段状态、来源范围、三层引用样本、保留游标、权限/能力缺口和验收结果；未部署或未运行的部分明确标待完成。

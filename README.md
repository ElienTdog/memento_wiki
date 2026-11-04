# 记忆大师：主动工作情报 Wiki

记忆大师是一套面向办公 AI 助手的“主动工作情报 Wiki”配置方案。它把飞书群聊、会议纪要、妙记、文档更新、文章链接和临时想法，整理成可溯源、可关联、可持续更新的个人工作情报系统。

这个项目的目标不是做一个普通收藏夹或摘要机器人，而是让 AI 助手持续维护：

- 原文证据；
- 结构化情报账本；
- 项目、问题、概念、人物之间的关系；
- 问题状态和用户注意力状态；
- 可阅读的 Wiki 页面；
- 每日摘要、每周周报和高价值主动提醒。

2.0 按 **raw 原始材料 → wiki/entity 具体事件 → project 项目总结** 维护。后续项目任务先读项目背景，再按需查事件和 raw，减少重复补充上下文，并统一同一项目在不同群里的信息。

已有 Wiki 改造时，直接把 [三层改造配置方案](docs/THREE_LAYER_WIKI_CONFIG.md) 发给记忆大师。该文档包含配置正文、九表字段、页面模板、迁移步骤、定时任务和验收要求，可单独转发。

升级为开放规划与自主执行时，使用 [完整方案](docs/PROACTIVE_AGENT_DESIGN.md) 和 [AIME 配置手册](docs/AIME_PROACTIVE_WIKI_CONFIG.md)。三个 Skill、项目授权和执行单模板位于 [proactive](proactive/README.md)，上传包通过 `python3 proactive/build_delivery.py` 生成；验证边界见 [交付校验](docs/PROACTIVE_VALIDATION.md)。

直接交给 AIME：[交接总包 ZIP](dist/memento-aime-handoff.zip)。其中包含三个独立 Skill、合并入口、information-steward、配置手册及验收材料；独立模块和合并入口择一安装。

## 核心特点

1. **证据优先**：所有正式结论、推断和建议都必须能追溯到原始来源。
2. **分层记忆**：长期记忆只存稳定偏好和别名；事实、状态、关系以多维表格和 Wiki 为准。
3. **关系与状态建模**：不仅保存内容，还维护项目、问题、概念、人物、待办之间的关系。
4. **时间演变**：同一问题会随新证据持续更新，不用新摘要覆盖旧事实。
5. **注意力状态分离**：“用户已看提醒”不等于“问题已经解决”。
6. **主动但克制**：每 10 分钟扫描，但只有高价值变化才即时提醒，其余进入日报和周报。
7. **适配 Karpathy LLM Wiki 思路**：保留原始来源，使用 LLM 维护可读 Wiki，并增加办公场景所需的扫描游标、状态、触达和账本层。

## 目录结构

```text
.
├── README.md
├── docs/
│   ├── ARCHITECTURE.md
│   ├── THREE_LAYER_WIKI_CONFIG.md
│   ├── THREE_LAYER_MIGRATION.md
│   ├── PRODUCT_STRATEGY.md
│   ├── SETUP.md
│   ├── OPERATIONS.md
│   ├── VALIDATION.md
│   └── REUSE_GUIDE.md
├── information-steward/
│   ├── SKILL.md
│   ├── agents/openai.yaml
│   └── references/
│       ├── active-operations.md
│       ├── data-model.md
│       ├── event-resolution.md
│       ├── wiki-conventions.md
│       └── project-context.md
├── aime-proactive-wiki/
│   ├── AGENT.md
│   ├── assistant-identity.md
│   ├── assistant-personality.md
│   ├── user-profile.md
│   ├── long-term-memory.md
│   ├── guided-prompts.md
│   ├── custom-assistant-config.md
│   ├── bootstrap-task.md
│   ├── ten-minute-scan-task.md
│   ├── daily-brief-task.md
│   ├── weekly-lint-task.md
│   └── deployment-map.md
└── dist/
    └── aime-upload-notes/skill-upload-fields.md
```

## 快速开始

1. 将 `information-steward/` 打包为 Skill zip，并上传到 AIME 的技能配置页（其他的buddy类产品肯定也行，不过我没试过）。
2. 按 `aime-proactive-wiki/deployment-map.md` 配置助理的用户档案、助手身份、助手人格、工作区规则和长期记忆。
3. 先检查现有资源：已有 Wiki 按迁移方案改造；新系统才运行 `aime-proactive-wiki/bootstrap-task.md` 建立基线。
4. 更新或创建三个定时任务，避免与旧每小时任务重复运行：
   - 工作日每 10 分钟主动情报扫描；
   - 工作日 09:15 每日摘要；
   - 每周五 17:30 周报与 Wiki 健康检查。
5. 按 `docs/VALIDATION.md` 做初始化、低信号扫描、高信号测试和健康检查。

事件提取的补旧/续接/新建判断见 [事件提取与事项续接协议](information-steward/references/event-resolution.md)：稳定输入去重、跨群跨时间候选召回、正反证据比较、四类判定、待审计续跑和关系纠错。上传 Skill 与扫描正文时应一并更新；本地规则修改不代表线上任务已生效。

详细步骤见 [docs/SETUP.md](docs/SETUP.md)。

如果要从可运行配置继续推进到更完整的产品形态，见 [docs/PRODUCT_STRATEGY.md](docs/PRODUCT_STRATEGY.md)。

## 适用场景

- 工作群聊里散落着项目风险、待办、决定和背景信息；
- 会议纪要和文档更新很多，但用户没有时间逐条阅读；
- 用户经常转发文章、帖子、链接，希望之后能找回和理解；
- 项目、问题、概念分散在多个群和文档中，缺少统一脉络；
- 用户希望 AI 不只是“记住”，而是主动追踪、关联、归纳和提醒。

## 设计边界

- 普通闲聊只保存到 raw，不生成事件、项目页或提醒；
- 不把没有来源的信息写成事实；
- 不默认扫描单聊、生活群聊或公司级知识库全量；
- 不用“已看”代替“已解决”；
- 不在工具失败时伪报完成；
- 不把本项目当作不可修改的产品代码，它更像一套可复用的 AI 助手配置蓝图。

## 版本状态

当前为 `v2.0` 配置方案：本地 Skill、助理规则、三层模型、迁移说明和验收流程已更新。真实 AIME/飞书迁移与下一轮运行须在部署环境验收，不能把本地文档完成当成已上线。

部署到真实办公环境前，请根据组织权限、数据合规和信息安全要求调整扫描范围。

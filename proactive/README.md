# 主动执行交付源

从 [AIME 配置手册](../docs/AIME_PROACTIVE_WIKI_CONFIG.md) 开始部署。[完整方案](../docs/PROACTIVE_AGENT_DESIGN.md) 解释职责和边界，[行为案例](acceptance-cases.md) 用于验收。

`protocol.md`、`task-model.md`、`skills/*/SKILL.md` 是三个模块及合并入口的共同来源。`templates` 是待填写参数和数据结构，null、空列表与 available=false 均不代表有效运行配置。动作记录中的 `action_record_shape` 用于说明单条 step_results 结构，实际运行时复制结构填值并去掉此说明项。

生成手册与上传包：

```sh
python3 proactive/build_delivery.py
python3 proactive/validate_delivery.py
```

输出在 dist。三个独立 Skill 和合并 Skill 二选一。另上传随包的 information-steward 基线。压缩包包含自足的协议、模板和引用，不依赖本地源码路径。

构建不调用 AIME、不启动定时任务、不修改授权。离线结构检查和文字行为回放的边界见 [验证报告](../docs/PROACTIVE_VALIDATION.md)。

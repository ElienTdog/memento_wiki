# GitHub 发布清单

发布 `v2.0` 前，建议按以下清单检查。

## 应提交到仓库的内容

建议提交：

- `README.md`
- `docs/`
- `information-steward/`
- `aime-proactive-wiki/`
- `dist/aime-upload-notes/skill-upload-fields.md`
- `.gitignore`

## 不建议直接提交的内容

不建议提交：

- `.DS_Store`
- `dist/*.zip`
- `dist/jiyi-dashi-skill/`
- 任何真实飞书链接；
- 任何真实群名、人员名、项目名；
- token、cookie、密钥；
- 真实扫描结果或内部会议内容。

Skill zip 可以在 GitHub Release 中上传，或让用户根据 `docs/SETUP.md` 本地打包。

## 发布前检查命令

```bash
git status --short
rg -n "larkoffice.com|bytedance.larkoffice|token|cookie|secret|password|张艺献|Alien" . --glob '!dist/*.zip'
```

如果第二条命令没有输出，说明没有命中常见敏感内容。

## 建议的首个 release 标题

```text
v2.0.0 - 主动工作情报 Wiki 配置方案
```

## 建议的 release 描述

```md
记忆大师 v2.0.0 提供一套可复用的办公 AI 主动工作情报 Wiki 配置方案，包括：

- information-steward Skill；
- AIME 助理配置模板；
- 飞书多维表格数据模型；
- Wiki 页面规范；
- 每 10 分钟扫描、每日摘要、每周周报定时任务；
- 初始化、测试和健康检查流程。

本版本适合个人或小团队在飞书/AIME 环境中试运行。部署前请根据组织权限和安全要求调整扫描范围。
```


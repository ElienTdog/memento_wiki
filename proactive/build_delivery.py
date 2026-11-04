"""Build local AIME handoff artifacts from canonical Markdown and templates."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "proactive"
DIST = ROOT / "dist"
NAMES = ("memento-action-planner", "memento-task-executor", "memento-task-reviewer")


def read(path):
    return path.read_text(encoding="utf-8")


def body(text):
    return re.sub(r"\A---\n.*?\n---\n", "", text, count=1, flags=re.S).strip()


def common_links(text, prefix):
    return text.replace("../../protocol.md", prefix + "protocol.md").replace(
        "../../task-model.md", prefix + "task-model.md")


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text.rstrip() + "\n", encoding="utf-8")


def zip_tree(folder, output):
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            if path.is_file() and path.name != ".DS_Store" and "__pycache__" not in path.parts:
                archive.write(path, path.relative_to(folder))


def full_scan():
    return read(ROOT / "aime-proactive-wiki/ten-minute-scan-task.md").split(
        "## 开放分析与执行衔接")[0].rstrip() + "\n\n" + read(SRC / "dispatch-task.md")


def full_rules():
    return read(ROOT / "aime-proactive-wiki/AGENT.md").split(
        "## 9.")[0].rstrip() + "\n\n" + read(SRC / "workspace-addendum.md")


def make_manual():
    sections = [read(SRC / "config-intro.md")]
    sources = [
        ("A. 完整工作区规则", full_rules()),
        ("B. 共同协议", read(SRC / "protocol.md")),
        ("C. 建表字段与模块接口", read(SRC / "task-model.md")),
        ("D. 能力核验与外部接口缺口", read(SRC / "adapter-contract.md")),
    ]
    for title, content in sources:
        sections.append("\n# 附录 " + title + "\n\n" + content)
    for path in sorted((SRC / "templates").iterdir()):
        sections.append(f"\n## 配置模板：{path.name}\n\n```{path.suffix[1:]}\n{read(path).rstrip()}\n```\n")
    for name in NAMES:
        text = common_links(read(SRC / "skills" / name / "SKILL.md"), "../proactive/")
        sections.append(f"\n# 附录 Skill：{name}\n\n以下正文也包含在对应上传包中。\n\n```markdown\n{text.rstrip()}\n```\n")
    for title, text in [
        ("每 10 分钟扫描任务完整正文", full_scan()),
        ("日报任务完整正文", read(ROOT / "aime-proactive-wiki/daily-brief-task.md")),
        ("周报任务完整正文", read(ROOT / "aime-proactive-wiki/weekly-lint-task.md")),
    ]:
        sections.append(f"\n# 附录 {title}\n\n```markdown\n{text.rstrip()}\n```\n")
    sections.append("\n# 附录 行为与上线验收\n\n" + read(SRC / "acceptance-cases.md"))
    write(ROOT / "docs/AIME_PROACTIVE_WIKI_CONFIG.md", "\n".join(sections))


def copy_refs(folder):
    refs = folder / "references"
    refs.mkdir(parents=True, exist_ok=True)
    for name in ("protocol.md", "task-model.md", "adapter-contract.md", "acceptance-cases.md"):
        shutil.copy2(SRC / name, refs / name)
    shutil.copytree(SRC / "templates", refs / "templates")


def main():
    DIST.mkdir(exist_ok=True)
    make_manual()
    with tempfile.TemporaryDirectory(prefix="memento-delivery-") as temp:
        stage = Path(temp)
        for name in NAMES:
            folder = stage / name
            shutil.copytree(SRC / "skills" / name, folder)
            write(folder / "SKILL.md", common_links(read(folder / "SKILL.md"), "references/"))
            copy_refs(folder)
            zip_tree(folder, DIST / f"{name}.zip")
        combined = stage / "memento-proactive"
        copy_refs(combined)
        for name, route in zip(NAMES, ("planner", "executor", "reviewer")):
            text = common_links(body(read(SRC / "skills" / name / "SKILL.md")), "")
            write(combined / "references" / f"{route}.md", text)
        write(combined / "SKILL.md", '''---
name: memento-proactive
description: "Route Memento persisted project events and tasks through open planning, authorized execution, and evidence-based acceptance. Use when AIME reliably supports only one explicit skill entry."
---

# Memento 主动工作入口

先读 [共同协议](references/protocol.md) 和 [执行单接口](references/task-model.md)。由指定调度依据持久状态显式选择阶段；不要仅靠关键词自动切换。

1. 新证据、补查完成、计划失效：完整读取并执行 [规划模块](references/planner.md)。
2. 有有效计划的排队任务或有效唤醒：完整读取并执行 [执行模块](references/executor.md)。
3. 步骤结果、未知写入或关闭条件：完整读取并执行 [验收模块](references/reviewer.md)。

三个模块与独立包由相同正文构建。不得跳过模块输入输出与回执。验收失败按明确缺项续办，实质新条件交规划，等待状态持久保存后结束本轮。无后台互斥和持久化能力时自动业务写入关闭。模板见 references/templates，能力核验见 [适配接口](references/adapter-contract.md)，完整样例见 [行为验收](references/acceptance-cases.md)。
''')
        write(combined / "agents/openai.yaml", '''interface:
  display_name: "Memento 主动工作"
  short_description: "按阶段进行开放规划、授权执行、结果验收与跨轮续办"
  default_prompt: "使用 $memento-proactive，依据持久任务阶段加载规划、执行或验收模块并保存结果。"
''')
        zip_tree(combined, DIST / "memento-proactive.zip")
        zip_tree(ROOT / "information-steward", DIST / "jiyi-dashi-skill.zip")
        handoff = stage / "handoff"
        for rel in ("docs", "proactive", "aime-proactive-wiki", "information-steward"):
            shutil.copytree(ROOT / rel, handoff / rel, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"))
        (handoff / "uploads").mkdir()
        for name in (*NAMES, "memento-proactive", "jiyi-dashi-skill"):
            shutil.copy2(DIST / f"{name}.zip", handoff / "uploads" / f"{name}.zip")
        write(handoff / "START_HERE.md", '''# 发给 AIME 的交接包

请先阅读 docs/AIME_PROACTIVE_WIKI_CONFIG.md，按其中实施指令盘点现有 Memento，填写真实项目、身份和能力，更新配置并验证。

- docs/PROACTIVE_AGENT_DESIGN.md：完整方案。
- docs/AIME_PROACTIVE_WIKI_CONFIG.md：包含建表、规则、授权、三个模块和定时任务完整正文。
- uploads：三个独立主动 Skill 或 memento-proactive 合并入口二选一；另使用 jiyi-dashi-skill.zip 更新 information-steward。
- proactive/templates：参数模板；proactive/acceptance-cases.md：15 个开放/异常案例和三条原工作流回归。
- docs/PROACTIVE_VALIDATION.md：离线验证结果与线上待验项。模式初始 off，真实 ID/授权由部署时核实。
- docs/THREE_LAYER_WIKI_CONFIG.md：需要时补齐既有三层基线。

本包是可配置交接产物，未连接 AIME 执行线上任务。正式启用依据已确认项目范围与实际验收结果。历史 AIME_PROACTIVE_ACTIONS_PILOT.md 只供迁移查阅，使用新手册的开放任务协议。
''')
        manifest = {str(p.relative_to(handoff)): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in sorted(handoff.rglob("*")) if p.is_file()}
        write(handoff / "MANIFEST.sha256.json", json.dumps(manifest, ensure_ascii=False, indent=2))
        zip_tree(handoff, DIST / "memento-aime-handoff.zip")
    print(json.dumps({"manual": "docs/AIME_PROACTIVE_WIKI_CONFIG.md", "packages": [p.name for p in sorted(DIST.glob("*.zip"))]}, ensure_ascii=False))


if __name__ == "__main__":
    main()

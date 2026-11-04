"""Validate generated package integrity and local references, not AIME runtime."""
from pathlib import Path, PurePosixPath
import hashlib
import json
import re
import zipfile

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("memento-action-planner", "memento-task-executor", "memento-task-reviewer",
         "memento-proactive", "jiyi-dashi-skill")


def check_links(text, source, exists):
    # Code fences contain runtime paths and examples, not navigable Markdown links.
    text = re.sub(r"```.*?```", "", text, flags=re.S)
    for target in re.findall(r"\[[^\]]*\]\(([^)]+)\)", text):
        target = target.split("#", 1)[0]
        if not target or "://" in target or target.startswith("mailto:"):
            continue
        assert exists(source.parent / target), f"Broken reference: {source} -> {target}"


def main():
    stats = {"skill_packages": 0, "json_files": 0, "markdown_files": 0, "manifest_entries": 0}
    for name in NAMES:
        with zipfile.ZipFile(ROOT / "dist" / f"{name}.zip") as archive:
            assert archive.testzip() is None
            entries = set(archive.namelist())
            assert {"SKILL.md", "agents/openai.yaml"} <= entries
            for entry in entries:
                path = PurePosixPath(entry)
                assert not path.is_absolute() and ".." not in path.parts
                if entry.endswith(".json"):
                    json.loads(archive.read(entry))
                    stats["json_files"] += 1
                if entry.endswith(".md"):
                    def exists(candidate):
                        # All generated skill links must stay inside their package.
                        parts = []
                        for part in candidate.parts:
                            if part == "..":
                                if not parts:
                                    return False
                                parts.pop()
                            elif part != ".":
                                parts.append(part)
                        return "/".join(parts) in entries
                    check_links(archive.read(entry).decode(), path, exists)
                    stats["markdown_files"] += 1
            if name.startswith("memento-"):
                assert "references/protocol.md" in entries
                assert archive.read("references/protocol.md") == (ROOT / "proactive/protocol.md").read_bytes()
                assert archive.read("references/task-model.md") == (ROOT / "proactive/task-model.md").read_bytes()
            stats["skill_packages"] += 1
    with zipfile.ZipFile(ROOT / "dist/memento-aime-handoff.zip") as archive:
        assert archive.testzip() is None
        manifest = json.loads(archive.read("MANIFEST.sha256.json"))
        assert set(archive.namelist()) == set(manifest) | {"MANIFEST.sha256.json"}
        for name, digest in manifest.items():
            assert hashlib.sha256(archive.read(name)).hexdigest() == digest, name
        stats["manifest_entries"] = len(manifest)
        assert archive.read("docs/AIME_PROACTIVE_WIKI_CONFIG.md") == (ROOT / "docs/AIME_PROACTIVE_WIKI_CONFIG.md").read_bytes()
    for folder in (ROOT / "proactive",):
        for path in folder.rglob("*.md"):
            check_links(path.read_text(), path, lambda p: p.resolve().exists())
    for name in ("AIME_PROACTIVE_WIKI_CONFIG.md", "PROACTIVE_AGENT_DESIGN.md", "PROACTIVE_VALIDATION.md"):
        path = ROOT / "docs" / name
        check_links(path.read_text(), path, lambda p: p.resolve().exists())
    print(json.dumps({"status": "passed", **stats, "scope": "offline package structure and integrity only"}, ensure_ascii=False))


if __name__ == "__main__":
    main()

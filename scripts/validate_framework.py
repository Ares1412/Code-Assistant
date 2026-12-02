"""Validate this framework's local conventions using only Python's standard library."""

import json
from pathlib import Path
import re
import sys


ROOT = Path(__file__).resolve().parents[1]


def validate(root):
    errors = []
    required = (
        "AGENTS.md", "README.md", "CHANGELOG.md", "user/PROFILE.md",
        "skills/INDEX.md", "memory/INDEX.md", "memory/decisions.md",
        "knowledge/INDEX.md", "batch/README.md", "batch/tasks.json",
        "batch/runs/README.md", "docs/WORKFLOW.md", "docs/MAINTENANCE.md",
        "docs/ADOPTION.md", "templates/skill/SKILL.md", "templates/PROJECT.md",
        "templates/MEMORY.md", "templates/KNOWLEDGE.md", "templates/BATCH-RUN.md",
    )
    for name in required:
        if not (root / name).is_file():
            errors.append(f"Missing file: {name}")

    # This repository uses plain one-line name/description values, not a full YAML schema.
    skills = sorted((root / "skills").glob("*/SKILL.md"))
    index_path = root / "skills/INDEX.md"
    index = index_path.read_text(encoding="utf-8") if index_path.exists() else ""
    for path in skills:
        relative = path.relative_to(root)
        if (path.parent / "scripts").is_dir():
            errors.append(f"Move skill scripts to tools/: {relative.parent}/scripts")
        content = path.read_text(encoding="utf-8")
        header = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", content, re.S)
        if not header:
            errors.append(f"Missing frontmatter: {relative}")
            continue
        fields = dict(re.findall(r"^(name|description):\s*(\S[^\r\n]*)$", header[1], re.M))
        name = fields.get("name", "")
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 63:
            errors.append(f"Invalid skill name: {relative}")
        if name != path.parent.name or not fields.get("description"):
            errors.append(f"Skill metadata mismatch: {relative}")
        if f"({path.parent.name}/SKILL.md)" not in index:
            errors.append(f"Skill missing from index: {relative}")
        if "replace-skill-name" in content:
            errors.append(f"Unfilled skill template: {relative}")

    # Check local Markdown links, excluding code fences and remote/anchor-only URLs.
    for path in root.rglob("*.md"):
        if any(part.startswith(".") for part in path.relative_to(root).parts):
            continue
        content = re.sub(r"```.*?```", "", path.read_text(encoding="utf-8"), flags=re.S)
        for link in re.findall(r"\[[^\]]*\]\(([^)]+)\)", content):
            if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:", link) or link.startswith("#"):
                continue
            target = link.split("#", 1)[0].strip("<>")
            if target and not (path.parent / target).exists():
                errors.append(f"Broken link: {path.relative_to(root)} -> {target}")

    try:
        data = json.loads((root / "batch/tasks.json").read_text(encoding="utf-8"))
        if not isinstance(data, dict) or data.get("schema_version") != 1 or not isinstance(data.get("tasks"), list):
            errors.append("Unsupported batch schema")
            return errors
        ids = set()
        for task in data["tasks"]:
            if not isinstance(task, dict):
                errors.append("Task must be an object")
                continue
            task_id = task.get("id")
            if not isinstance(task_id, str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", task_id):
                errors.append("Invalid task ID")
                continue
            if task_id in ids:
                errors.append(f"Duplicate task ID: {task_id}")
            ids.add(task_id)
            checks = {
                "enabled": type(task.get("enabled")) is bool,
                "cadence": task.get("cadence") in ("weekly", "monthly"),
                "timezone": task.get("timezone") == "Asia/Tokyo",
                "target": task.get("target") == ".",
                "mode": task.get("mode") == "inspect-and-report",
                "allowed_writes": task.get("allowed_writes") == ["batch/runs/"],
                "timeout_minutes": type(task.get("timeout_minutes")) is int and task["timeout_minutes"] > 0,
                "max_retries": type(task.get("max_retries")) is int and task["max_retries"] == 0,
                "instructions": isinstance(task.get("instructions"), list) and bool(task["instructions"]) and all(isinstance(s, str) and s.strip() for s in task["instructions"]),
            }
            for field, valid in checks.items():
                if not valid:
                    errors.append(f"Invalid {field}: {task_id}")
    except (OSError, ValueError) as exc:
        errors.append(f"Cannot read batch/tasks.json: {exc}")
    return errors


if __name__ == "__main__":
    findings = validate(ROOT)
    for finding in findings:
        print(f"ERROR: {finding}")
    print(f"Framework validation: {'FAIL' if findings else 'PASS'} ({len(findings)} errors)")
    sys.exit(bool(findings))

#!/usr/bin/env python3
"""Validate the Project Continuity plugin and generated project documents."""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


FRONTMATTER_KEYS = {"name", "description"}
REQUIRED_TEMPLATES = {
    "AGENTS.md",
    "DESIGN.md",
    "PLANS.md",
    "commit-message.txt",
}
PROJECT_REQUIREMENTS = {
    "AGENTS.md": ("# AGENTS.md", "## Scope", "## Commands", "## Completion"),
    "DESIGN.md": ("## Purpose", "## Goals", "## Non-goals", "## System overview"),
    "PLANS.md": (
        "## Purpose / Big Picture",
        "## Current State",
        "## Progress",
        "## Remaining Milestones",
        "## Validation and Acceptance",
        "## Idempotence and Recovery",
    ),
}
SECRET_PATTERNS = {
    "OpenAI-style API key": re.compile(r"\bsk-[A-Za-z0-9_-]{20,}\b"),
    "GitHub token": re.compile(r"\bgh[oprsu]_[A-Za-z0-9]{20,}\b"),
    "AWS access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
}
SCAFFOLD_MARKER = "[" + "TODO:"
CONFLICT_MARKERS = (("<" * 7) + " ", ("=" * 7) + "\n", (">" * 7) + " ")


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, [f"{path}: missing opening YAML frontmatter delimiter"]

    end = text.find("\n---\n", 4)
    if end < 0:
        return {}, [f"{path}: missing closing YAML frontmatter delimiter"]

    values: dict[str, str] = {}
    for raw_line in text[4:end].splitlines():
        if not raw_line.strip():
            continue
        if ":" not in raw_line:
            errors.append(f"{path}: invalid frontmatter line: {raw_line}")
            continue
        key, value = raw_line.split(":", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        values[key] = value

    extra = set(values) - FRONTMATTER_KEYS
    missing = FRONTMATTER_KEYS - set(values)
    if extra:
        errors.append(f"{path}: unsupported frontmatter keys: {', '.join(sorted(extra))}")
    if missing:
        errors.append(f"{path}: missing frontmatter keys: {', '.join(sorted(missing))}")
    return values, errors


def text_safety_errors(path: Path, text: str) -> list[str]:
    errors: list[str] = []
    if SCAFFOLD_MARKER in text:
        errors.append(f"{path}: scaffold TODO marker remains")
    if any(marker in text for marker in CONFLICT_MARKERS):
        errors.append(f"{path}: merge conflict marker remains")
    for label, pattern in SECRET_PATTERNS.items():
        if pattern.search(text):
            errors.append(f"{path}: possible {label} found")
    return errors


def validate_plugin(plugin_root: Path) -> list[str]:
    errors: list[str] = []
    manifest_path = plugin_root / ".codex-plugin" / "plugin.json"
    if not manifest_path.is_file():
        return [f"{manifest_path}: required plugin manifest is missing"]

    try:
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{manifest_path}: invalid JSON: {exc}"]

    for key in ("name", "version", "description", "author", "skills", "interface"):
        if not manifest.get(key):
            errors.append(f"{manifest_path}: missing required value {key!r}")
    if manifest.get("name") != plugin_root.name:
        errors.append(
            f"{manifest_path}: plugin name {manifest.get('name')!r} does not match folder {plugin_root.name!r}"
        )
    if not re.fullmatch(r"\d+\.\d+\.\d+", str(manifest.get("version", ""))):
        errors.append(f"{manifest_path}: version must use strict semantic versioning")

    skills_dir = plugin_root / "skills"
    skill_dirs = sorted(path for path in skills_dir.iterdir() if path.is_dir()) if skills_dir.is_dir() else []
    if not skill_dirs:
        errors.append(f"{skills_dir}: no bundled skills found")

    for skill_dir in skill_dirs:
        skill_path = skill_dir / "SKILL.md"
        if not skill_path.is_file():
            errors.append(f"{skill_path}: required skill file is missing")
            continue
        metadata, metadata_errors = parse_frontmatter(skill_path)
        errors.extend(metadata_errors)
        if metadata.get("name") != skill_dir.name:
            errors.append(f"{skill_path}: skill name must match folder {skill_dir.name!r}")
        if len(metadata.get("description", "")) < 40:
            errors.append(f"{skill_path}: description is too short to define useful triggers")

        ui_path = skill_dir / "agents" / "openai.yaml"
        if not ui_path.is_file():
            errors.append(f"{ui_path}: UI metadata is missing")
        else:
            ui_text = ui_path.read_text(encoding="utf-8")
            if f"${skill_dir.name}" not in ui_text:
                errors.append(f"{ui_path}: default_prompt must mention ${skill_dir.name}")
            errors.extend(text_safety_errors(ui_path, ui_text))

    template_dir = plugin_root / "assets" / "templates"
    present_templates = {path.name for path in template_dir.iterdir()} if template_dir.is_dir() else set()
    for missing in sorted(REQUIRED_TEMPLATES - present_templates):
        errors.append(f"{template_dir / missing}: required shared template is missing")

    for path in sorted(plugin_root.rglob("*")):
        if not path.is_file() or ".git" in path.parts:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        errors.extend(text_safety_errors(path, text))

    return errors


def validate_project(project_root: Path) -> list[str]:
    errors: list[str] = []
    for filename, required_fragments in PROJECT_REQUIREMENTS.items():
        path = project_root / filename
        if not path.is_file():
            if filename == "PLANS.md":
                continue
            errors.append(f"{path}: required project document is missing")
            continue
        text = path.read_text(encoding="utf-8")
        errors.extend(text_safety_errors(path, text))
        if re.search(r"\{\{[^{}]+\}\}", text):
            errors.append(f"{path}: unresolved template marker remains")
        for fragment in required_fragments:
            if fragment not in text:
                errors.append(f"{path}: required section matching {fragment!r} is missing")
        if filename == "PLANS.md":
            progress_match = re.search(
                r"(?ms)^## Progress\s*$\n(.*?)(?=^## |\Z)",
                text,
            )
            progress = progress_match.group(1) if progress_match else ""
            if not re.search(r"(?m)^\s*[-*]\s+\[ \]\s+", progress):
                errors.append(
                    f"{path}: active plan must contain at least one unchecked progress item; "
                    "delete the plan after all work is archived"
                )
            if re.search(r"(?mi)^\s*[-*]\s+\[x\]\s+", progress):
                errors.append(
                    f"{path}: completed progress belongs in an archived commit, not the active plan"
                )
    return errors


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--plugin-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Plugin root to validate (defaults to the parent of scripts/).",
    )
    parser.add_argument(
        "--project-root",
        type=Path,
        help="Also validate generated AGENTS.md, DESIGN.md, and PLANS.md in this project.",
    )
    args = parser.parse_args(argv)

    errors = validate_plugin(args.plugin_root.resolve())
    if args.project_root:
        errors.extend(validate_project(args.project_root.resolve()))

    if errors:
        for error in sorted(set(errors)):
            print(f"ERROR: {error}")
        return 1

    checked = f"plugin {args.plugin_root.resolve()}"
    if args.project_root:
        checked += f" and project {args.project_root.resolve()}"
    print(f"OK: validated {checked}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

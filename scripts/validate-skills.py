#!/usr/bin/env python3
"""Validate the skill registry: paths, names, descriptions, and display groups.

Usage: python3 scripts/validate-skills.py [repo-root]
"""
import json
import re
import sys
from pathlib import Path

DESCRIPTION_LIMIT = 1024


def frontmatter(text):
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    return match.group(1) if match else None


def field(block, name):
    block_scalar = re.search(rf"^{name}:[ \t]*([>|])[-+]?[ \t]*\n((?:[ \t]+.*\n?)+)", block, re.M)
    if block_scalar:
        lines = [line.strip() for line in block_scalar.group(2).splitlines() if line.strip()]
        return (" " if block_scalar.group(1) == ">" else "\n").join(lines)
    plain = re.search(rf"^{name}:[ \t]*(\S.*)$", block, re.M)
    return plain.group(1).strip().strip("\"'") if plain else None


def validate(root):
    errors = []
    registry = json.loads((root / "directory.json").read_text())["skills"]
    registered = {}
    for key, entry in registry.items():
        path = root / entry["path"]
        registered[path.resolve()] = key
        if not path.is_file():
            errors.append(f"directory.json: {key} -> {entry['path']} does not exist")
        elif not re.fullmatch(r"skills/[^/]+/SKILL\.md", entry["path"]):
            errors.append(f"directory.json: {key} -> {entry['path']} must be skills/<name>/SKILL.md")

    for skill_file in sorted(root.glob("skills/*/SKILL.md")):
        folder = skill_file.parent.name
        if skill_file.resolve() not in registered:
            errors.append(f"{skill_file.relative_to(root)}: not registered in directory.json")
        block = frontmatter(skill_file.read_text())
        if block is None:
            errors.append(f"{folder}: missing YAML frontmatter")
            continue
        if field(block, "name") != folder:
            errors.append(f"{folder}: frontmatter name must equal the folder name")
        description = field(block, "description")
        if not description:
            errors.append(f"{folder}: missing description")
        elif len(description) > DESCRIPTION_LIMIT:
            errors.append(f"{folder}: description is {len(description)} chars (max {DESCRIPTION_LIMIT})")

    groups = json.loads((root / "skills.sh.json").read_text()).get("groupings", [])
    for group in groups:
        for name in group.get("skills", []):
            if name not in registry:
                errors.append(f"skills.sh.json: {name} is not in directory.json")
    return errors


def main():
    root = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent)
    errors = validate(root)
    for error in errors:
        print(f"FAIL {error}")
    print(f"{'FAILED' if errors else 'OK'}: {len(errors)} problem(s)")
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()

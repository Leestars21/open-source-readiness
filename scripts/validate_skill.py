"""Validate this skill's metadata, required files, and local documentation links."""

import argparse
from pathlib import Path
import re
from urllib.parse import unquote

try:
    import yaml
except ImportError:
    raise SystemExit("Validation requires PyYAML: python -m pip install PyYAML==6.0.3")


REQUIRED_FILES = (
    "SKILL.md",
    "LICENSE",
    "README.md",
    "README.en.md",
    "agents/openai.yaml",
    "references/audit-checklist.md",
    "references/report-template.md",
    "references/release-gate.md",
)


def validate_skill(root):
    root = root.resolve()
    errors = []
    for relative_path in REQUIRED_FILES:
        if not (root / relative_path).is_file():
            errors.append(f"Missing required file: {relative_path}")
    if errors:
        return errors, 0

    skill_text = (root / "SKILL.md").read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|$)", skill_text, re.DOTALL)
    metadata = None
    if frontmatter is None:
        errors.append("SKILL.md: missing or malformed YAML frontmatter")
    else:
        try:
            metadata = yaml.safe_load(frontmatter.group(1))
        except yaml.YAMLError:
            errors.append("SKILL.md: frontmatter is not valid YAML")
    if not isinstance(metadata, dict):
        errors.append("SKILL.md: frontmatter must be a mapping")
    else:
        if metadata.get("name") != "open-source-readiness":
            errors.append("SKILL.md: unexpected skill name")
        description = metadata.get("description")
        if not isinstance(description, str) or not description.strip() or len(description) > 1024:
            errors.append("SKILL.md: description must contain 1 to 1024 characters")
        if metadata.get("license") != "MIT":
            errors.append("SKILL.md: license must match the approved MIT license")

    if not (root / "LICENSE").read_text(encoding="utf-8").startswith("MIT License\n"):
        errors.append("LICENSE: expected the approved MIT license")
    try:
        ui = yaml.safe_load((root / "agents/openai.yaml").read_text(encoding="utf-8"))
    except yaml.YAMLError:
        ui = None
        errors.append("agents/openai.yaml: invalid YAML")
    interface = ui.get("interface") if isinstance(ui, dict) else None
    if not isinstance(interface, dict):
        errors.append("agents/openai.yaml: interface must be a mapping")
    else:
        if not isinstance(interface.get("display_name"), str) or not interface["display_name"].strip():
            errors.append("agents/openai.yaml: display_name must be a nonempty string")
        short_description = interface.get("short_description")
        if not isinstance(short_description, str) or not 25 <= len(short_description) <= 64:
            errors.append("agents/openai.yaml: short_description must contain 25 to 64 characters")

    local_links = 0
    for path in sorted(root.rglob("*.md")):
        if any(part in {".git", ".venv", "__pycache__"} for part in path.relative_to(root).parts):
            continue
        text = path.read_text(encoding="utf-8")
        relative_path = path.relative_to(root).as_posix()
        for match in re.finditer(r"\[[^\]\n]*\]\(([^)\n]+)\)", text):
            target = match.group(1).strip().strip("<>")
            if target.startswith(("https://", "http://", "mailto:", "#")):
                continue
            local_links += 1
            destination = (path.parent / unquote(target.split("#", 1)[0])).resolve()
            line = text.count("\n", 0, match.start()) + 1
            if not destination.is_relative_to(root) or not destination.is_file():
                errors.append(f"{relative_path}:{line}: missing or out-of-package local link")

    report_text = (root / "references/report-template.md").read_text(encoding="utf-8")
    sections = re.findall(r"^## (\d+)\. ", report_text, re.MULTILINE)
    if sections != [str(number) for number in range(1, 13)]:
        errors.append("references/report-template.md: expected all 12 report sections in order")
    return errors, local_links


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", nargs="?", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        errors, local_links = validate_skill(args.directory)
    except (OSError, UnicodeError):
        errors, local_links = ["A required text file could not be read as UTF-8"], 0
    if errors:
        for error in errors:
            print(error)
        return 1
    print(f"Skill validation passed; {len(REQUIRED_FILES)} required files and {local_links} local links checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

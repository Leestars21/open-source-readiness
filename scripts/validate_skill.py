"""Validate skill metadata and local Markdown links without network access."""

import argparse
import html
from pathlib import Path
import re
import unicodedata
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
    "AGENTS.md",
    "agents/openai.yaml",
    "references/audit-checklist.md",
    "references/report-template.md",
    "references/release-gate.md",
    "references/documentation-engineering.md",
    "references/private-staging.md",
    "references/privacy-scan.md",
    "scripts/scan_privacy.py",
    "scripts/test_scan_privacy.py",
    "scripts/validate_skill.py",
    "scripts/test_validate_skill.py",
)


def mask_markdown(text, inline_code=True):
    """Hide code, frontmatter and comments while preserving line positions."""
    lines = text.splitlines(keepends=True)
    fence = None
    frontmatter = bool(re.match(r"\A---\r?\n.*?\r?\n---(?:\r?\n|$)", text, flags=re.DOTALL))
    masked = []
    for number, line in enumerate(lines):
        hide = False
        if frontmatter:
            hide = True
            if number and line.strip() == "---":
                frontmatter = False
        else:
            match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if fence:
                hide = True
                if match and match[1][0] == fence[0] and len(match[1]) >= fence[1] and not match[2].strip():
                    fence = None
            elif match:
                fence = (match[1][0], len(match[1]))
                hide = True
        masked.append(re.sub(r"[^\r\n]", " ", line) if hide else line)
    result = "".join(masked)
    result = re.sub(r"<!--.*?-->", lambda match: re.sub(r"[^\r\n]", " ", match[0]), result, flags=re.DOTALL)
    if inline_code:
        result = re.sub(r"(`+)(?!`)(.+?)(?<!`)\1(?!`)", lambda match: re.sub(r"[^\r\n]", " ", match[0]), result, flags=re.DOTALL)
    return result


def heading_slug(title):
    title = re.sub(r"!?\[([^\]]+)\]\([^)]*\)", r"\1", title)
    title = re.sub(r"!?\[([^\]]+)\]\[[^\]]*\]", r"\1", title)
    title = re.sub(r"(?<!\w)_{1,2}(.+?)_{1,2}(?!\w)", r"\1", title)
    title = html.unescape(re.sub(r"<[^>]*>", "", title)).lower()
    title = title.replace("`", "").replace("*", "")
    title = "".join(character for character in title if character in "_-" or character.isspace() or unicodedata.category(character)[0] in "LNM")
    return re.sub(r"\s", "-", title)


def document_anchors(text):
    visible = mask_markdown(text, inline_code=False)
    anchors = set(re.findall(r"\bid\s*=\s*['\"]([^'\"]+)['\"]", visible, flags=re.IGNORECASE))
    anchors.update(re.findall(r"<a\b[^>]*\bname\s*=\s*['\"]([^'\"]+)['\"]", visible, flags=re.IGNORECASE))
    used_slugs = set()
    lines = visible.splitlines()
    for number, line in enumerate(lines):
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)(?:\s+#+\s*)?$", line)
        title = match[1] if match else None
        if title is None and number + 1 < len(lines) and line.strip() and re.match(r"^ {0,3}(?:=+|-+)\s*$", lines[number + 1]):
            title = line.strip()
        if title is None:
            continue
        base = heading_slug(title)
        slug = base
        counter = 0
        while slug in used_slugs:
            counter += 1
            slug = f"{base}-{counter}"
        used_slugs.add(slug)
        anchors.add(slug)
    return anchors


def closing_bracket(text, start, opening="[", closing="]"):
    depth = 1
    index = start + 1
    while index < len(text):
        if text[index] == "\\":
            index += 2
            continue
        if text[index] == opening:
            depth += 1
        elif text[index] == closing:
            depth -= 1
            if not depth:
                return index
        index += 1
    return None


def link_destination(value):
    value = value.strip()
    if value.startswith("<"):
        end = value.find(">")
        return value[1:end] if end >= 0 else None
    match = re.match(r"((?:\\.|[^\s])*)", value)
    return re.sub(r"\\([\\()\[\]])", r"\1", match[1]) if match else None


def markdown_links(text):
    """Return local-check candidates, including defined shortcut references."""
    visible = mask_markdown(text)
    definitions = {}
    for match in re.finditer(r"^ {0,3}\[([^\]\n]+)\]:\s*(.+)$", visible, flags=re.MULTILINE):
        label = " ".join(match[1].split()).casefold()
        definitions.setdefault(label, link_destination(match[2]))
    visible = re.sub(r"^ {0,3}\[[^\]\n]+\]:.*$", lambda match: " " * len(match[0]), visible, flags=re.MULTILINE)
    links = []
    skipped_tails = {}
    index = 0
    while index < len(visible):
        if index in skipped_tails:
            index = skipped_tails[index]
            continue
        if visible[index] == "\\":
            index += 2
            continue
        if visible[index] != "[":
            index += 1
            continue
        end = closing_bracket(visible, index)
        if end is None:
            index += 1
            continue
        label = visible[index + 1:end]
        normalized = " ".join(label.split()).casefold()
        following = end + 1
        target = None
        missing_reference = False
        if following < len(visible) and visible[following] == "(":
            destination_end = closing_bracket(visible, following, "(", ")")
            if destination_end is not None:
                target = link_destination(visible[following + 1:destination_end])
                following = destination_end + 1
        elif following < len(visible) and visible[following] == "[":
            reference_end = closing_bracket(visible, following)
            if reference_end is not None:
                reference = visible[following + 1:reference_end] or label
                reference = " ".join(reference.split()).casefold()
                target = definitions.get(reference)
                missing_reference = reference not in definitions
                following = reference_end + 1
        elif normalized in definitions:
            target = definitions[normalized]
        if target is not None or missing_reference:
            links.append((text.count("\n", 0, index) + 1, target, index > 0 and visible[index - 1] == "!", missing_reference))
        if following > end + 1:
            skipped_tails[end + 1] = following
        # Inspect nested image/link labels too, such as a linked badge.
        index += 1
    return links


def validate_markdown(root):
    root = root.resolve()
    errors = []
    local_links = 0
    anchor_cache = {}
    for path in sorted(root.rglob("*.md")):
        if any(part in {".git", ".venv", "__pycache__"} for part in path.relative_to(root).parts):
            continue
        if not path.resolve().is_relative_to(root):
            errors.append(f"{path.relative_to(root).as_posix()}: out-of-package Markdown source")
            continue
        text = path.read_text(encoding="utf-8")
        relative_path = path.relative_to(root).as_posix()
        for match in re.finditer(r"^(?:<<<<<<< |>>>>>>> |\|\|\|\|\|\|\| ).*$", mask_markdown(text), flags=re.MULTILINE):
            errors.append(f"{relative_path}:{text.count(chr(10), 0, match.start()) + 1}: unresolved merge conflict")
        for line, target, image, missing_reference in markdown_links(text):
            if missing_reference:
                errors.append(f"{relative_path}:{line}: undefined link reference")
                continue
            if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) and not re.match(r"^[A-Za-z]:[\\/]", target):
                continue
            if target.startswith("//"):
                continue
            local_links += 1
            location, _, fragment = target.partition("#")
            location = unquote(location.split("?", 1)[0])
            destination = (path.parent / location).resolve() if location else path
            if not destination.is_relative_to(root) or not destination.exists() or (image and not destination.is_file()):
                errors.append(f"{relative_path}:{line}: missing or out-of-package local {'image' if image else 'link'}")
                continue
            if fragment and destination.suffix.lower() in {".md", ".html", ".htm"}:
                if destination not in anchor_cache:
                    anchor_cache[destination] = document_anchors(destination.read_text(encoding="utf-8"))
                fragment = unquote(fragment)
                anchors = anchor_cache[destination]
                if fragment not in anchors and not (fragment.startswith("user-content-") and fragment[13:] in anchors):
                    errors.append(f"{relative_path}:{line}: missing local document anchor")
    return errors, local_links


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

    markdown_errors, local_links = validate_markdown(root)
    errors.extend(markdown_errors)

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

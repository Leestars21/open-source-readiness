# Open Source Readiness

[中文](README.md) | English

Project: [Leestars21/open-source-readiness](https://github.com/Leestars21/open-source-readiness)

A Codex skill for software open-source readiness and release review. Use it for a first public release, a private repository preparing to become public, a release review of an existing open-source project, or a maturity assessment on GitHub, GitLab, or another hosting platform. It works across operating systems, languages, technology stacks, and project sizes.

Licensed under the [MIT License](LICENSE).

## Capabilities and modes

Reviews cover publication boundaries, privacy and credentials, Git history, LFS/submodules/Release assets, licenses and third-party materials, documentation and installation, tests and CI, community collaboration, and build provenance.

| Mode | Deliverable | Allowed operations |
| --- | --- | --- |
| A · Audit Only, default | Complete evidence report, file classification, prioritized recommendations | Read only; no project changes |
| B · Remediation Plan | File-level plan, dependencies, priorities, and acceptance criteria | Planning only |
| C · Remediation | Staged changes and verification records | Only the explicitly approved plan |
| D · Release Gate | Pass, fail, or insufficient-evidence readiness decision | Read only by default; publication authorization is separate |

Findings use P0–P3 priorities and a separate confirmed, suspected, or pending-verification status. A complete report has 12 sections. File classifications are Public As-Is, Public After Modification, Private Only, History Cleanup Required, and Needs Owner Decision.

## Requirements

Use a Codex environment that supports Agent Skills. The basic workflow adds no scripts or dependencies. Reviewing Git requires an existing Git installation or accessible history evidence. Missing hosting-platform access, LFS objects, release packages, or CI records are recorded as coverage gaps.

The skill does not require a particular scanner or use third-party scanning platforms by default. Building, testing, or validating installation requires explicit authorization and a suitable isolated environment.

## Installation and use across projects

### Option 1: Ask Codex to install

Copy this request into Codex:

```text
Install the skill at the repository root of https://github.com/Leestars21/open-source-readiness
as open-source-readiness in my user-level skill directory.
Check for an existing skill first. If one exists, describe it without overwriting it.
```

### Option 2: Install manually

Download or clone the repository. Copy the entire directory containing `SKILL.md` into the user-level skill directory as `open-source-readiness/`, keeping `agents/` and `references/`. Use the discovery path your Codex environment supports. Environments supporting `~/.codex/skills` can use `~/.codex/skills/open-source-readiness`; on Windows this is `%USERPROFILE%\.codex\skills\open-source-readiness`.

Start a new Codex session and check for `$open-source-readiness`. An existing chat can read this directory's `SKILL.md` directly, then use the requested mode and target project.

### Use from the source directory

You may keep the source directory and create a directory link to it from the user-level skill directory. Both paths then refer to the same files. Moving or deleting the source directory breaks the link. Check for an existing skill before creating a link; do not overwrite it.

## Examples

```text
Use $open-source-readiness in Mode A for this project before its first public release.
Review current files, all accessible history, and intended distribution contents.
Keep the project unchanged and provide the complete report.
```

```text
Use $open-source-readiness in Mode B based on the previous audit.
Provide a file-level remediation plan with dependencies and acceptance criteria.
Do not start editing.
```

```text
Use $open-source-readiness in Mode C.
I approve T-001 and T-002; change only their listed files and run the corresponding approved verification.
```

```text
Use $open-source-readiness in Mode D: Release Gate for the specified version.
Review remediation evidence and release assets, and list outstanding blockers.
```

“Assess whether this private repository is ready to become public” selects the default read-only audit. Ordinary feature development, a general code review, or editing release notes alone does not automatically trigger a full readiness review.

## Validation

Repository validation needs Python 3.11+ and PyYAML 6.0.3. Using the skill itself does not require these development dependencies.

```text
python -m pip install PyYAML==6.0.3
python scripts/validate_skill.py
```

The check covers YAML, license metadata, required files, local documentation links, and the 12-section report structure. GitHub Actions runs the same check on pushes and pull requests. Environments with Skill Creator may also use its `scripts/quick_validate.py`.

Behavioral review should cover mode authorization, positive and negative routing, and current-file cleanup versus history handling. Static validation does not replace evidence from an actual project audit.

## Contributing and feedback

Use [Issues](https://github.com/Leestars21/open-source-readiness/issues) to report routing mistakes, evidence gaps, or authorization-boundary issues. Pull requests are welcome. Keep the four modes and authorization boundaries clear, make references discoverable, synchronize Chinese and English user documentation, and run the validation command before submitting changes.

Public feedback must be redacted. Do not upload live credentials, private source code, personal data, full databases, paper attachments, or materials without distribution authorization.

# Open Source Readiness

Help Codex review open-source risks, design READMEs, and check release readiness against evidence.

[中文](README.md) · English · [Get started](#get-started) · [Install](#installation) · [Design guide](references/documentation-engineering.md) · [Feedback](https://github.com/Leestars21/open-source-readiness/issues)

## From a problem to an actionable recommendation

**Synthetic review example** · A self-contained input.

Request: review this README and identify what a new user needs to get started.

```markdown
# Sample Toolkit
A local file-conversion tool.

## Build
python -m build
```

- **Problem:** No first-use conversion step.
- **Evidence:** Only a purpose and build command.
- **Recommendation:** Verify installation; add a tested conversion command and output.
- **Not verified:** No execution or release review; this example does not establish publication readiness.

## Get started

After installation, state the task from your target project. Start with one README and one user path:

```text
Use $open-source-readiness to improve this project's README.
Show real outcomes suited to the project and a clear first-use path.
Read suitable open-source references and inspect both language versions,
narrow screens, and light and dark themes.
Change only documentation and necessary assets; preserve internal records.
Do not push or publish. Briefly report actual checks and unverified items.
```

You get a project-specific homepage, related documentation updates and checks you can review. Desktop apps use real interfaces, CLIs use commands and output, skills use requests and artifacts, and resource projects use categorized indexes. See [project types and evidence](references/documentation-engineering.md#按项目类型选择证明方式).

## Choose the scope

| What you need | How the skill handles it |
| --- | --- |
| Assess readiness for public distribution | Review files, history, privacy, licensing and distribution without editing; give evidence and priorities · Mode A |
| Plan remediation first | Propose file-level changes, dependencies and acceptance criteria without implementing them · Mode B |
| Organize or fix the project | Make scoped changes, update documentation and validate · Mode C |
| Review a specific release | Assess a fixed commit and assets as passed, failed or insufficiently evidenced · Mode D |
| Design a README and improve documentation | Rebuild the reader path, showcase and copy; inspect actual rendering |
| Prepare for open source | Organize privacy, structure and documentation, then review readiness; enter private upload only when requested |

Use it for a first public release, a private repository preparing to become public, or release preparation for an existing open-source project. Assessment requests default to read only; an explicit request to organize a project authorizes implementation within its scope. Ordinary feature work, general code review and polishing one document do not automatically trigger full governance.

<details>
<summary>Examples for read-only review and private upload</summary>

Read-only review:

```text
Use $open-source-readiness in Mode A.
Review current files, all accessible history and intended distribution contents.
Keep the project unchanged. Provide coverage, major risks, priorities and owner decisions.
```

Full preparation with a private upload:

```text
Use $open-source-readiness to prepare this project for a later public release.
Run local privacy scanning, review history, improve the README and necessary
documentation, and validate. Then upload to my GitHub account,
explicitly creating a Private repository.
Do not make it Public, publish a Release, choose a license or rewrite original history.
If history contains private material, create a clean repository separately
and preserve the original project.
```

Preparing for open source is a task; passing a review is a conclusion. Neither automatically authorizes upload, public visibility or a formal release. See [clean staging and private upload](references/private-staging.md).

</details>

## Installation

Use a Codex environment that supports Agent Skills. Install the repository root as a complete skill, keeping `SKILL.md`, `agents/`, `references/` and `scripts/`.

You can ask Codex:

```text
Install the open-source-readiness skill at the root of
https://github.com/Leestars21/open-source-readiness into my user-level skill directory.
Check for an existing installation first; describe and preserve existing content.
```

Alternatively, download or clone the repository into your environment's user-level skill directory. Environments supporting `~/.codex/skills` use `~/.codex/skills/open-source-readiness/`; on Windows this is `%USERPROFILE%\.codex\skills\open-source-readiness\`. A directory link can point to the source checkout; verify any existing installation and link target first.

Start a new chat to check for `$open-source-readiness`. An existing chat can explicitly read the installed `SKILL.md`.

## Privacy and authorization

Privacy includes model context. Scan, filter and redact locally before reading content into the model. Output only redacted locations, categories, counts and coverage gaps. Private uploads follow the same privacy standard as future public distribution.

The [local scanner](references/privacy-scan.md) uses the Python standard library to check the worktree, index, reachable Git history, commit messages and author-identity review needs. It makes no network requests, does not try credentials and does not execute the target project. Binaries, screenshots, LFS, submodules and missing history require separate checks. Candidates do not establish credential validity; zero matches do not establish readiness.

Keep original projects, histories and useful internal records outside distribution. `.gitignore` cannot remove tracked content or history. The owner chooses the license; private uploads, public visibility, history rewriting and formal Releases each need their own authorization.

## Explore the guidance

The [documentation guide](references/documentation-engineering.md) covers the first screen and copy, evidence for different project types, asset privacy, [downloads and installation](references/documentation-engineering.md#下载与安装的决策路径), [badges and licensing](references/documentation-engineering.md#徽章与许可), GitHub-native formatting, and concrete desktop, narrow-screen, light/dark and bilingual review. Read relevant sections, preserve the project's identity, and validate representative pilots before broader use.

| Document | When to read |
| --- | --- |
| [Skill entrypoint](SKILL.md) | Task routing, evidence and authorization boundaries |
| [Audit checklist](references/audit-checklist.md) | Privacy, history, licensing, engineering and distribution |
| [Report template](references/report-template.md) | When a complete 12-section audit is requested |
| [Release gate](references/release-gate.md) | Review a fixed commit and assets |
| [Repository rules](AGENTS.md) | Maintain the skill, documentation and checks |

Routine tasks return a brief chat response. Ongoing maintenance updates existing documentation.

## Development and feedback

The skill instructions need no installed dependencies. Local scanning needs Python 3.11+ and Git; documentation validation also needs PyYAML 6.0.3:

```text
python -m pip install PyYAML==6.0.3
python scripts/validate_skill.py
python -m unittest discover -s scripts -p "test_*.py"
```

GitHub Actions runs the same documentation checks and script tests. They cover metadata, required files, Markdown links and anchors, image references, redacted scanner output and history behavior. Runtime, privacy and visual checks of a target project remain separate.

Report routing mistakes, documentation problems or evidence gaps through [Issues](https://github.com/Leestars21/open-source-readiness/issues). Pull requests are welcome. Synchronize both READMEs and affected entrypoints, include appropriate validation evidence, and redact feedback.

This skill uses the [MIT License](LICENSE); it does not choose a license for the project under review.

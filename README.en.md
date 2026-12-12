# Open Source Readiness

[中文](README.md) · English

Help Codex assess and prepare software repositories for open source, improve documentation, check release readiness, and upload to a private GitHub repository when explicitly authorized.

[Repository](https://github.com/Leestars21/open-source-readiness) · [Examples](#examples) · [Installation](#installation) · [Documentation engineering](references/documentation-engineering.md) · [Privacy scanning](references/privacy-scan.md) · [Feedback](https://github.com/Leestars21/open-source-readiness/issues)

## Choose the work you need

| Task | Scope |
| --- | --- |
| Audit Only · Mode A | Review files, Git history, privacy, licenses and distribution; provide evidence and priorities |
| Remediation Plan · Mode B | Propose file-level changes, dependencies and acceptance criteria without editing |
| Remediation · Mode C | Make authorized changes, update documentation and run appropriate checks |
| Release Gate · Mode D | Assess a specific commit and assets as passed, failed or insufficiently evidenced |
| Documentation engineering | Improve the README, documentation structure and maintenance rules within a documentation-only scope |
| Full preparation | Organize privacy, structure and documentation, then check readiness; prepare a private repository only when uploading is requested |

Use it for a first public release, a private repository preparing to become public, or a release review of an existing open-source project. Ordinary feature work, general code review and polishing one document do not automatically trigger full governance.

## Examples

After installation, state the task and its boundaries from the target project.

Documentation only:

```text
Use $open-source-readiness to improve this project's README and public documentation.
Read suitable mature open-source repositories, organize user and developer navigation,
preserve useful internal records, update the project's AGENTS.md, and inspect the rendered README.
Change only documentation and necessary maintenance configuration.
Do not change business logic, push, or rewrite history.
Give a brief response in chat without creating a long governance report.
```

Full preparation with a private upload:

```text
Use $open-source-readiness to prepare this project for a later public release.
Perform local privacy scanning, review Git history, improve the README and necessary
documentation, and run appropriate checks. Then upload to my GitHub account,
explicitly creating a Private repository.
Do not make it Public, publish a Release, choose a license or rewrite the original history.
If history contains private material, create a clean repository in a separate directory
and preserve the original project.
```

Read-only assessment:

```text
Use $open-source-readiness in Mode A.
Review current files, all accessible history and intended distribution contents.
Keep the project unchanged. Provide coverage, major risks, priorities and owner decisions.
```

An explicit request to organize the project authorizes implementation within its scope without reapproving routine steps. Assessment requests default to read only; preparing for open source alone does not authorize upload, public visibility or a formal release.

## Installation

Use a Codex environment that supports Agent Skills. Install the repository root as a complete skill, keeping `SKILL.md`, `agents/`, `references/` and `scripts/`.

You can ask Codex:

```text
Install the open-source-readiness skill at the root of
https://github.com/Leestars21/open-source-readiness into my user-level skill directory.
Check for an existing installation first; describe and preserve any existing content.
```

Alternatively, download or clone the repository and copy it into the user-level skill directory supported by your environment. Environments supporting `~/.codex/skills` can use `~/.codex/skills/open-source-readiness/`; on Windows this is `%USERPROFILE%\.codex\skills\open-source-readiness\`. A directory link can also point to the source checkout; check for an existing installation before creating it.

Start a new chat to check for `$open-source-readiness`. An existing chat can explicitly read the installed `SKILL.md`.

## Privacy and authorization

Privacy includes model context. Scan, filter and redact locally before reading content into the model. Output only redacted locations, categories, counts and coverage gaps. Private uploads follow the same privacy standard as future public distribution.

The included [local scanner](references/privacy-scan.md) uses the Python standard library to review the worktree, reachable Git history, commit messages and author-identity review needs. It makes no network requests, does not validate credentials and does not execute the target project. Binaries, screenshots, LFS, submodules, missing history and size-limited content need separate review. Candidates do not establish credential validity; zero matches do not establish readiness.

`.gitignore` cannot remove tracked content or history. Preserve original projects and prepare an allowlisted source and resource tree separately when private material is present. The owner chooses the license; private uploads, public visibility, history rewriting and formal Releases require their own authorization.

## Documentation and maintenance

The README serves a new user. Organize detailed material around users, developers, contributors and AI Agents. The [documentation guide](references/documentation-engineering.md) covers reference-project selection, Diátaxis, real screenshots, concise writing, internal records and rendered-page inspection.

Routine tasks return a brief chat response. A 12-section template remains available for complete audits. Subsequent development updates existing documentation instead of accumulating task summaries and acceptance records.

- [Skill entrypoint and task routing](SKILL.md)
- [Detailed audit checklist](references/audit-checklist.md)
- [Complete report template](references/report-template.md)
- [Final release gate](references/release-gate.md)
- [Clean staging and private upload](references/private-staging.md)
- [Repository maintenance rules](AGENTS.md)

## Development and feedback

The skill instructions need no installed dependencies. Local scanning needs Python 3.11+ and Git; documentation validation also needs PyYAML 6.0.3. Run these commands with your environment's Python:

```text
python -m pip install PyYAML==6.0.3
python scripts/validate_skill.py
python -m unittest discover -s scripts -p "test_*.py"
```

GitHub Actions runs the same documentation checks and script tests. They cover metadata, required files, Markdown links and anchors, image references, redacted scanner output and history behavior. Static checks do not replace an actual review of the target project.

Report routing mistakes, documentation problems or evidence gaps through [Issues](https://github.com/Leestars21/open-source-readiness/issues). Pull requests are welcome. Synchronize both READMEs when task routing or boundaries change, keep references discoverable, and include appropriate validation evidence. Feedback must be redacted.

This skill uses the [MIT License](LICENSE); it does not choose a license for the project under review.

"""Scan locally and emit only redacted privacy candidates, never matched text.

Exit codes: 0 = complete, no candidates; 1 = complete, candidates found;
2 = incomplete coverage; 3 = invalid input or a tool failure.
This is a triage helper, not a proof that a repository is safe to publish.
"""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys


PATTERNS = {
    "private_key": re.compile(r"-----BEGIN (?:[A-Z0-9 ]* )?PRIVATE KEY-----"),
    "credential_assignment": re.compile(
        r"(?i)\b(?:api[ _-]?key|access[ _-]?token|refresh[ _-]?token|"
        r"auth[ _-]?token|password|passwd|secret|authorization|token)\b"
        r"[\"']?\s*(?:=|:)\s*[\"']?[^\s\"'`,;<>]{4,}"
    ),
    "credential_token": re.compile(
        r"\b(?:gh[pousr]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,}|"
        r"sk-(?:proj-)?[A-Za-z0-9_-]{20,}|AKIA[0-9A-Z]{16}|"
        r"xox[baprs]-[0-9A-Za-z-]{12,})\b"
    ),
    "authenticated_url": re.compile(r"(?i)https?://[^\s/:@]+:[^\s/@]+@"),
    "subscription_or_proxy_uri": re.compile(
        r"(?i)\b(?:ss|ssr|vmess|vless|trojan|hysteria2|hy2|tuic|socks5)://[^\s\"'<>]+"
    ),
    "sensitive_url_parameter": re.compile(
        r"(?i)https?://[^\s\"'<>]*[?&](?:token|key|password|auth|uuid)=[^\s\"'<>]+"
    ),
    "local_absolute_path": re.compile(
        r"(?<!\w)(?:[A-Za-z]:[\\/][^\s\"'<>]+|\\\\[^\s\\]+\\[^\s\"'<>]+|"
        r"/(?:home|Users|private|tmp|var/lib|mnt|opt)/[^\s\"'<>]+)"
    ),
    "private_network_address": re.compile(
        r"(?i)(?<![\w.])(?:10(?:\.\d{1,3}){3}|192\.168(?:\.\d{1,3}){2}|"
        r"172\.(?:1[6-9]|2\d|3[01])(?:\.\d{1,3}){2}|127(?:\.\d{1,3}){3}|"
        r"localhost|\[?::1\]?|[\w-]+(?:\.[\w-]+)*\.(?:local|internal|lan))(?![\w.])"
    ),
    "email_address": re.compile(r"[A-Za-z0-9_.+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}"),
    "personal_identifier": re.compile(r"(?<!\d)1[3-9]\d{9}(?!\d)"),
    "device_identifier": re.compile(r"(?i)(?<![0-9a-f])(?:[0-9a-f]{2}:){5}[0-9a-f]{2}(?![0-9a-f])"),
}

# Unknown path components are fingerprinted even when no pattern matches. A
# person's name or a secret in a filename need not resemble a known token.
SAFE_COMPONENTS = {
    "README.md", "README.en.md", "SKILL.md", "LICENSE", "AGENTS.md",
    "CHANGELOG.md", "CONTRIBUTING.md", "SECURITY.md", ".gitignore",
    ".gitattributes", ".github", "workflows", "scripts", "references",
    "agents", "docs", "src", "tests", "test", "assets", "examples",
    "package.json", "pyproject.toml", "requirements.txt", "Cargo.toml",
    "Cargo.lock", "go.mod", "go.sum", "CMakeLists.txt",
}
SAFE_SUFFIXES = {
    ".md", ".py", ".json", ".txt", ".toml", ".yaml", ".yml", ".js",
    ".ts", ".tsx", ".rs", ".go", ".c", ".cpp", ".png", ".jpg",
    ".jpeg", ".svg", ".pdf", ".db", ".sqlite", ".sqlite3", ".log",
}
LOCAL_DIRECTORIES = {".idea", ".vscode", ".codex", ".claude", ".tavily", ".playwright-mcp"}
GENERATED_SUFFIXES = {".db", ".sqlite", ".sqlite3", ".log", ".exe", ".msi", ".dmg", ".apk", ".zip", ".7z", ".tar", ".gz", ".pyc"}
OID = re.compile(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?\Z")


def redacted_path(path):
    """Keep common public names; replace all other components with fingerprints."""
    result = []
    for component in str(path).replace("\\", "/").split("/"):
        if not component or component == ".":
            continue
        if component in SAFE_COMPONENTS:
            result.append(component)
        else:
            fingerprint = hashlib.sha256(component.encode("utf-8", "surrogatepass")).hexdigest()[:12]
            suffix = Path(component).suffix.lower()
            result.append(f"[redacted-{fingerprint}]" + (suffix if suffix in SAFE_SUFFIXES else ""))
    return "/".join(result) or "."


class ScanFailure(Exception):
    def __init__(self, kind, code=None):
        self.kind = kind
        self.code = code


class SafeArgumentParser(argparse.ArgumentParser):
    def error(self, message):
        # argparse normally repeats the invalid argument, including private paths.
        raise ScanFailure("invalid_arguments")


class Scanner:
    def __init__(self, args):
        self.args = args
        self.root = args.repo.resolve()
        self.findings = []
        self.categories = Counter()
        self.gaps = Counter()
        self.counts = Counter()
        self.git_command = ["git", "--no-replace-objects", "-c", f"safe.directory={self.root.as_posix()}", "-c", "protocol.allow=never", "-C", str(self.root)]
        self.git_environment = dict(os.environ, GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")

    def git(self, *arguments, input_data=None):
        try:
            process = subprocess.run(
                self.git_command + list(arguments), input=input_data,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30,
                env=self.git_environment,
            )
        except FileNotFoundError:
            raise ScanFailure("git_not_found") from None
        except subprocess.TimeoutExpired:
            raise ScanFailure("git_timeout") from None
        except OSError:
            raise ScanFailure("git_execution_failed") from None
        if process.returncode:
            raise ScanFailure("git_command_failed", process.returncode)
        return process.stdout

    def add(self, location, category, count=1, line=None):
        self.categories[category] += count
        self.counts["candidate_count"] += count
        if len(self.findings) >= self.args.max_findings:
            self.gaps["finding_output_limit"] += count
            return
        item = dict(location, category=category, count=count, status="candidate")
        if line is not None:
            item["line"] = line
        self.findings.append(item)

    def scan_text(self, data, location):
        if data.startswith((b"\xff\xfe", b"\xfe\xff")):
            encoding = "utf-16"
        else:
            encoding = "utf-8-sig"
            if b"\x00" in data:
                self.gaps["binary_content_not_inspected"] += 1
                return
        try:
            text = data.decode(encoding)
        except UnicodeError:
            self.gaps["unsupported_text_encoding"] += 1
            return
        for category, pattern in PATTERNS.items():
            lines = Counter(text.count("\n", 0, match.start()) + 1 for match in pattern.finditer(text))
            for line, count in sorted(lines.items()):
                self.add(location, category, count, line)
        if text.startswith("version https://git-lfs.github.com/spec/v1\n"):
            self.gaps["lfs_content_not_inspected"] += 1

    def scan_name(self, path, location):
        parts = str(path).replace("\\", "/").split("/")
        name = parts[-1].lower()
        suffix = Path(name).suffix
        if (name.startswith(".env") and name not in {".env.example", ".env.sample", ".env.template"}) or name in {"id_rsa", "id_ed25519", "credentials", ".pypirc"} or suffix in {".pem", ".key", ".p12", ".pfx"}:
            self.add(location, "sensitive_configuration_file")
        if suffix in GENERATED_SUFFIXES or any(part in {"node_modules", "__pycache__", ".venv", "dist", "build", "cache", "logs"} for part in parts):
            self.add(location, "generated_or_runtime_file")
        if any(part in LOCAL_DIRECTORIES for part in parts):
            self.add(location, "local_development_material")
        if any(pattern.search(str(path)) for pattern in PATTERNS.values()):
            self.add(location, "sensitive_filename")

    def scan_file(self, path, location):
        if path.is_symlink():
            self.gaps["symlink_target_not_inspected"] += 1
            return
        try:
            if path.stat().st_size > self.args.max_file_bytes:
                self.gaps["file_size_limit"] += 1
                return
            # Read a bounded amount in case the file grows during the scan.
            with path.open("rb") as stream:
                data = stream.read(self.args.max_file_bytes + 1)
            if len(data) > self.args.max_file_bytes:
                self.gaps["file_size_limit"] += 1
                return
        except OSError:
            self.gaps["unreadable_file"] += 1
            return
        self.scan_text(data, location)

    def worktree(self):
        def walk_error(error):
            self.gaps["unreadable_directory"] += 1

        for directory, directories, files in os.walk(self.root, followlinks=False, onerror=walk_error):
            directories.sort()
            for name in list(directories):
                child = Path(directory) / name
                if child == self.root / ".git":
                    directories.remove(name)
                elif child.is_symlink():
                    directories.remove(name)
                    self.gaps["symlink_target_not_inspected"] += 1
            for name in sorted(files):
                path = Path(directory) / name
                if path == self.root / ".git":
                    continue  # Linked worktree metadata is handled by Git.
                self.counts["worktree_files"] += 1
                if self.counts["worktree_files"] > self.args.max_worktree_files:
                    self.gaps["worktree_file_limit"] += 1
                    continue
                relative = path.relative_to(self.root).as_posix()
                location = {"scope": "worktree", "path": redacted_path(relative)}
                self.scan_name(relative, location)
                self.scan_file(path, location)

    def verify_git_root(self):
        top = Path(os.fsdecode(self.git("rev-parse", "--show-toplevel").strip())).resolve()
        if top != self.root:
            raise ScanFailure("target_is_not_repository_root")

    def index(self):
        self.verify_git_root()
        entries = self.git("ls-files", "--stage", "-z").split(b"\x00")
        locations = {}
        for entry in entries:
            if not entry:
                continue
            metadata, raw_path = entry.split(b"\t", 1)
            mode, object_id, stage = metadata.split(b" ")
            if not OID.fullmatch(object_id) or stage not in {b"0", b"1", b"2", b"3"}:
                raise ScanFailure("unexpected_git_output")
            self.counts["index_entries"] += 1
            path = os.fsdecode(raw_path)
            location = {"scope": "index", "path": redacted_path(path), "stage": int(stage)}
            self.scan_name(path, location)
            if mode == b"160000":
                self.gaps["index_submodule_content_not_inspected"] += 1
            elif mode == b"040000":
                self.gaps["sparse_index_tree_not_inspected"] += 1
            else:
                locations.setdefault(object_id, location)
        self.counts["index_blobs"] = len(locations)
        object_ids = list(locations)
        if len(object_ids) > self.args.max_index_blobs:
            self.gaps["index_blob_limit"] += len(object_ids) - self.args.max_index_blobs
            object_ids = object_ids[:self.args.max_index_blobs]
        if not object_ids:
            return
        checked = self.git("cat-file", "--batch-check", input_data=b"\n".join(object_ids) + b"\n")
        objects = []
        for line in checked.splitlines():
            fields = line.split(b" ")
            if len(fields) == 2 and fields[1] == b"missing":
                self.gaps["missing_index_object"] += 1
                continue
            if len(fields) != 3 or not OID.fullmatch(fields[0]) or fields[1] != b"blob" or not fields[2].isdigit():
                raise ScanFailure("missing_or_invalid_git_object")
            size = int(fields[2])
            if size > self.args.max_file_bytes:
                self.gaps["index_object_size_limit"] += 1
            else:
                objects.append((fields[0], fields[1], size))
        self.read_objects(objects, locations, namespace="index")

    def history(self):
        self.verify_git_root()
        if self.git("rev-parse", "--is-shallow-repository").strip() == b"true":
            self.gaps["shallow_history"] += 1
        configuration = self.git("config", "--local", "--null", "--list").lower().split(b"\x00")
        if any(item.startswith(b"extensions.partialclone\n") or re.match(rb"remote\..*\.promisor\ntrue\Z", item) for item in configuration):
            self.gaps["partial_clone_configured"] += 1
        refs = self.git("for-each-ref", "--format=%(objectname)%00%(refname)").splitlines()
        self.counts["local_refs"] = len(refs)
        for reference in refs:
            object_id, ref_name = reference.split(b"\x00", 1)
            if not OID.fullmatch(object_id):
                raise ScanFailure("unexpected_git_output")
            name = os.fsdecode(ref_name)
            if any(pattern.search(name) for pattern in PATTERNS.values()):
                self.add({"scope": "ref", "path": redacted_path(name), "object": object_id.decode("ascii")}, "sensitive_ref_name")
        config_path = Path(os.fsdecode(self.git("rev-parse", "--git-path", "config").strip()))
        if not config_path.is_absolute():
            config_path = self.root / config_path
        self.scan_file(config_path, {"scope": "git-config", "path": "[git-config]"})
        commit_ids = self.git("rev-list", "--all").splitlines()
        self.counts["reachable_commits"] = len(commit_ids)
        if len(commit_ids) > self.args.max_history_commits:
            self.gaps["history_commit_limit"] += len(commit_ids) - self.args.max_history_commits
        selected_commits = commit_ids[:self.args.max_history_commits]
        blob_locations = {}
        seen_names = set()
        for commit in selected_commits:
            if not OID.fullmatch(commit):
                raise ScanFailure("unexpected_git_output")
            commit_text = commit.decode("ascii")
            entries = self.git("ls-tree", "-r", "-z", "--full-tree", commit_text).split(b"\x00")
            for entry in entries:
                if not entry:
                    continue
                metadata, raw_path = entry.split(b"\t", 1)
                mode, kind, object_id = metadata.split(b" ")
                path = os.fsdecode(raw_path)
                location = {"scope": "history", "path": redacted_path(path), "commit": commit_text}
                if raw_path not in seen_names:
                    self.scan_name(path, location)
                    seen_names.add(raw_path)
                if mode == b"160000":
                    self.gaps["submodule_content_not_inspected"] += 1
                if kind == b"blob":
                    blob_locations.setdefault(object_id, location)
        object_ids = list(dict.fromkeys(self.git("rev-list", "--objects", "--all", "--no-object-names").splitlines()))
        if any(not OID.fullmatch(object_id) for object_id in object_ids):
            raise ScanFailure("unexpected_git_output")
        if not object_ids:
            return
        check = self.git("cat-file", "--batch-check", input_data=b"\n".join(object_ids) + b"\n")
        selected_objects = []
        blobs = 0
        for line in check.splitlines():
            fields = line.split(b" ")
            if len(fields) == 2 and fields[1] == b"missing":
                self.gaps["missing_history_object"] += 1
                continue
            if len(fields) != 3 or not OID.fullmatch(fields[0]) or not fields[2].isdigit():
                raise ScanFailure("missing_or_invalid_git_object")
            object_id, kind, size_bytes = fields
            size = int(size_bytes)
            if kind == b"blob":
                blobs += 1
                if blobs > self.args.max_history_blobs:
                    self.gaps["history_blob_limit"] += 1
                    continue
            elif kind == b"commit":
                if object_id not in selected_commits:
                    continue
            elif kind != b"tag":
                continue
            if size > self.args.max_file_bytes:
                self.gaps["history_object_size_limit"] += 1
                continue
            selected_objects.append((object_id, kind, size))
        self.counts["reachable_blobs"] = blobs
        self.read_objects(selected_objects, blob_locations)

    def read_objects(self, objects, locations, namespace="history"):
        try:
            process = subprocess.Popen(
                self.git_command + ["cat-file", "--batch"], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                env=self.git_environment,
            )
        except OSError:
            raise ScanFailure("git_execution_failed") from None
        try:
            for object_id, kind, expected_size in objects:
                process.stdin.write(object_id + b"\n")
                process.stdin.flush()
                fields = process.stdout.readline().strip().split(b" ")
                if fields != [object_id, kind, str(expected_size).encode("ascii")]:
                    raise ScanFailure("missing_or_invalid_git_object")
                data = process.stdout.read(expected_size)
                if len(data) != expected_size or process.stdout.read(1) != b"\n":
                    raise ScanFailure("incomplete_git_object_read")
                object_text = object_id.decode("ascii")
                if kind == b"blob":
                    self.counts[f"{namespace}_blobs_scanned"] += 1
                    location = dict(locations.get(object_id, {"scope": namespace, "path": "[unmapped-blob]"}), object=object_text)
                    self.scan_text(data, location)
                else:
                    scope = "commit" if kind == b"commit" else "tag"
                    self.counts[f"history_{scope}s_scanned"] += 1
                    location = {"scope": scope, "path": f"[{scope}-metadata]", "object": object_text}
                    if kind == b"commit":
                        location["commit"] = object_text
                    header, separator, message = data.partition(b"\n\n")
                    if kind == b"commit" or b"\ntagger " in b"\n" + header:
                        self.add(location, "author_identity_review")
                    self.scan_text(message if separator else b"", location)
        except (OSError, ValueError):
            raise ScanFailure("git_object_read_failed") from None
        finally:
            if process.stdin:
                process.stdin.close()
            if process.stdout:
                process.stdout.close()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def result(self, failure=None):
        status = "error" if failure else "incomplete" if self.gaps else "completed"
        result = {
            "schema_version": 1, "status": status, "scope": self.args.scope,
            "summary": dict(sorted(self.counts.items())),
            "categories": dict(sorted(self.categories.items())),
            "findings": self.findings,
            "coverage_gaps": [{"type": kind, "count": count} for kind, count in sorted(self.gaps.items())],
            "notes": [
                "Candidates need local review; matches do not establish validity or lack of publication consent.",
                "Unknown path components are fingerprinted; no matched values or source excerpts are emitted.",
                "History covers reachable local refs without fetching; deleted remote refs and unreachable objects are outside scope.",
                "The all scope also scans indexed blobs, including staged content that differs from files on disk.",
                "Git lazy fetching, interactive prompts and optional locks are disabled; network protocols are prohibited.",
                "Binary, image, archive, LFS and submodule contents need separate local inspection.",
                "Names, arbitrary secrets, device details and all personal information cannot be exhaustively recognized by patterns.",
            ],
        }
        if failure:
            result["error"] = {"type": failure.kind}
            if failure.code is not None:
                result["error"]["exit_code"] = failure.code
        return result


def main(argv=None):
    scanner = None
    try:
        parser = SafeArgumentParser(description=__doc__)
        parser.add_argument("--repo", type=Path, required=True, help="Local project root; never echoed in output.")
        parser.add_argument("--scope", choices=("worktree", "history", "all"), default="all")
        parser.add_argument("--max-file-bytes", type=int, default=2 * 1024 * 1024)
        parser.add_argument("--max-worktree-files", type=int, default=10000)
        parser.add_argument("--max-history-commits", type=int, default=1000)
        parser.add_argument("--max-history-blobs", type=int, default=10000)
        parser.add_argument("--max-index-blobs", type=int, default=10000)
        parser.add_argument("--max-findings", type=int, default=1000)
        args = parser.parse_args(argv)
        if any(value < 1 for key, value in vars(args).items() if key.startswith("max_")):
            raise ScanFailure("invalid_limits")
        scanner = Scanner(args)
        if not scanner.root.is_dir():
            raise ScanFailure("project_directory_not_found")
        if args.scope in {"all", "worktree"}:
            scanner.worktree()
        if args.scope == "all":
            scanner.index()
        if args.scope in {"all", "history"}:
            scanner.history()
        result = scanner.result()
        code = 2 if scanner.gaps else 1 if scanner.counts["candidate_count"] else 0
    except ScanFailure as failure:
        result = scanner.result(failure) if scanner else {"schema_version": 1, "status": "error", "error": {"type": failure.kind}}
        code = 3
    except Exception:
        # Do not let tracebacks or exception messages expose paths or content.
        failure = ScanFailure("unexpected_local_failure")
        result = scanner.result(failure) if scanner else {"schema_version": 1, "status": "error", "error": {"type": failure.kind}}
        code = 3
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())

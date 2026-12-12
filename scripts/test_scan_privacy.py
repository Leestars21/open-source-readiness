"""Exercise privacy output and history coverage using disposable local repos."""

import json
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
import runpy
from types import SimpleNamespace


SCANNER = Path(__file__).with_name("scan_privacy.py")


class PrivacyScannerTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.repo = Path(self.temporary.name) / "project"
        self.repo.mkdir()
        self.canaries = []

    def git(self, *arguments):
        result = subprocess.run(
            ["git", "-c", f"safe.directory={self.repo.as_posix()}", "-C", str(self.repo), *arguments],
            capture_output=True, check=False,
        )
        self.assertEqual(result.returncode, 0, "Disposable Git fixture command failed")
        return result.stdout

    def init_git(self):
        self.git("init", "--quiet")
        self.git("config", "user.name", "Synthetic Private Person")
        self.git("config", "user.email", "synthetic-private-person@internal.example")
        self.canaries.extend(["Synthetic Private Person", "synthetic-private-person@internal.example"])

    def scan(self, *arguments, expected_code=None, environment=None):
        result = subprocess.run(
            [sys.executable, str(SCANNER), "--repo", str(self.repo), *arguments],
            capture_output=True, text=True, encoding="utf-8", env=environment,
        )
        combined = result.stdout + result.stderr
        for canary in self.canaries + [str(self.repo), str(self.temporary.name)]:
            self.assertTrue(canary not in combined, "Scanner exposed a synthetic canary or private root path")
        self.assertEqual(result.stderr, "", "Scanner emitted unexpected stderr")
        if expected_code is not None:
            self.assertEqual(result.returncode, expected_code, "Unexpected scanner exit code")
        try:
            report = json.loads(result.stdout)
        except json.JSONDecodeError:
            self.fail("Scanner did not return a single JSON report")
        return report

    def test_clean_text_worktree_completes_without_candidates(self):
        (self.repo / "README.md").write_text("# Demonstration\nA small local example.\n", encoding="utf-8")
        report = self.scan("--scope", "worktree", expected_code=0)
        self.assertEqual(report["status"], "completed")
        self.assertEqual(report["findings"], [])

    def test_worktree_values_and_unknown_names_are_never_echoed(self):
        canary = "ghp_" + "SyntheticSecretOnly" * 3
        private_name = "SyntheticPrivateName.txt"
        self.canaries.extend([canary, private_name, "C:\\Users\\SyntheticPrivateName\\configuration"])
        (self.repo / private_name).write_text(
            f"api_key = '{canary}'\nlocal_path = C:\\Users\\SyntheticPrivateName\\configuration\n"
            "server = http://192.168.2.15\n", encoding="utf-8",
        )
        report = self.scan("--scope", "worktree", expected_code=1)
        self.assertIn("credential_token", report["categories"])
        self.assertIn("local_absolute_path", report["categories"])
        self.assertIn("private_network_address", report["categories"])
        self.assertTrue(all("[redacted-" in item["path"] for item in report["findings"]))

    def test_deleted_history_commit_message_and_author_are_checked(self):
        self.init_git()
        token = "github_pat_" + "SyntheticHistorySecret" * 3
        message_secret = "SyntheticCommitSecretValue"
        filename = token + ".txt"
        self.canaries.extend([token, message_secret, filename])
        path = self.repo / filename
        path.write_text(f"access_token = '{token}'\n", encoding="utf-8")
        self.git("add", "--", filename)
        self.git("commit", "--quiet", "-m", f"token: {message_secret}")
        self.git("rm", "--quiet", "--", filename)
        (self.repo / "README.md").write_text("# Local example\n", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "--quiet", "-m", "Remove private fixture")
        report = self.scan(expected_code=1)
        self.assertEqual(report["summary"]["reachable_commits"], 2)
        self.assertEqual(report["summary"]["history_commits_scanned"], 2)
        self.assertTrue(any(item["scope"] == "history" and item["category"] == "credential_token" for item in report["findings"]))
        self.assertTrue(any(item["scope"] == "commit" and item["category"] == "credential_assignment" for item in report["findings"]))
        self.assertEqual(report["categories"]["author_identity_review"], 2)

    def test_non_current_branch_and_tag_are_included(self):
        self.init_git()
        (self.repo / "README.md").write_text("# Example\n", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "--quiet", "-m", "Initial")
        original_branch = self.git("symbolic-ref", "--short", "HEAD").strip().decode("ascii")
        self.git("checkout", "--quiet", "-b", "old-private-fixture")
        secret = "SyntheticTaggedTokenValue"
        self.canaries.append(secret)
        (self.repo / "old.txt").write_text(f"token: {secret}\n", encoding="utf-8")
        self.git("add", "old.txt")
        self.git("commit", "--quiet", "-m", "Older branch fixture")
        self.git("tag", "-a", "fixture-tag", "-m", f"password: {secret}")
        self.git("checkout", "--quiet", original_branch)
        report = self.scan("--scope", "history", expected_code=1)
        self.assertEqual(report["summary"]["reachable_commits"], 2)
        self.assertTrue(any(item["scope"] == "tag" and item["category"] == "credential_assignment" for item in report["findings"]))
        self.assertTrue(any(item["scope"] == "history" and item["category"] == "credential_assignment" for item in report["findings"]))

    def test_staged_only_blob_is_checked_in_all_scope(self):
        self.init_git()
        (self.repo / "README.md").write_text("# Example\n", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "--quiet", "-m", "Fixture")
        token = "ghp_" + "SyntheticStagedOnlySecret" * 2
        self.canaries.append(token)
        staged_path = self.repo / "config.txt"
        staged_path.write_text(f"token: {token}\n", encoding="utf-8")
        self.git("add", "config.txt")
        staged_path.write_text("A harmless working copy.\n", encoding="utf-8")
        index_before = (self.repo / ".git" / "index").read_bytes()
        report = self.scan(expected_code=1)
        self.assertTrue(any(item["scope"] == "index" and item["category"] == "credential_token" for item in report["findings"]))
        self.assertEqual((self.repo / ".git" / "index").read_bytes(), index_before, "Scanner modified the Git index")
        self.assertEqual(staged_path.read_text(encoding="utf-8"), "A harmless working copy.\n", "Scanner modified a project file")
        history_report = self.scan("--scope", "history", expected_code=1)
        self.assertTrue("credential_token" not in history_report["categories"], "History-only scan included staged-only content")

    def test_partial_clone_is_an_explicit_gap_without_fetching(self):
        self.init_git()
        self.git("config", "remote.origin.promisor", "true")
        report = self.scan("--scope", "history", expected_code=2)
        self.assertTrue(any(item["type"] == "partial_clone_configured" for item in report["coverage_gaps"]))

    def test_all_git_processes_receive_noninteractive_readonly_environment(self):
        module = runpy.run_path(str(SCANNER), run_name="scanner_test_module")
        scanner = module["Scanner"](SimpleNamespace(repo=self.repo))
        environment_names = ("GIT_NO_LAZY_FETCH", "GIT_TERMINAL_PROMPT", "GIT_OPTIONAL_LOCKS")
        with mock.patch.object(subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"")) as run:
            scanner.git("rev-parse", "--show-toplevel")
        environment = run.call_args.kwargs["env"]
        self.assertEqual(tuple(environment[name] for name in environment_names), ("1", "0", "0"))
        object_id = b"a" * 40
        data = b"Small fixture.\n"
        process = SimpleNamespace(stdin=io.BytesIO(), stdout=io.BytesIO(object_id + b" blob " + str(len(data)).encode("ascii") + b"\n" + data + b"\n"), wait=lambda timeout=None: 0)
        with mock.patch.object(subprocess, "Popen", return_value=process) as popen:
            scanner.read_objects([(object_id, b"blob", len(data))], {})
        environment = popen.call_args.kwargs["env"]
        self.assertEqual(tuple(environment[name] for name in environment_names), ("1", "0", "0"))

    def test_binary_and_size_limits_are_explicit_coverage_gaps(self):
        (self.repo / "image.png").write_bytes(b"\x89PNG\x00fixture")
        (self.repo / "large.txt").write_bytes(b"x" * 128)
        report = self.scan("--scope", "worktree", "--max-file-bytes", "32", expected_code=2)
        gaps = {item["type"] for item in report["coverage_gaps"]}
        self.assertIn("binary_content_not_inspected", gaps)
        self.assertIn("file_size_limit", gaps)
        self.assertEqual(report["status"], "incomplete")

    def test_history_limit_is_not_reported_as_complete(self):
        self.init_git()
        for number in range(2):
            (self.repo / "README.md").write_text(f"# Fixture {number}\n", encoding="utf-8")
            self.git("add", "README.md")
            self.git("commit", "--quiet", "-m", "Fixture commit")
        report = self.scan("--scope", "history", "--max-history-commits", "1", expected_code=2)
        self.assertTrue(any(item["type"] == "history_commit_limit" for item in report["coverage_gaps"]))

    def test_finding_limit_retains_counts_and_marks_partial_output(self):
        (self.repo / "config.txt").write_text("password: SyntheticValueOne\napi_key: SyntheticValueTwo\n", encoding="utf-8")
        self.canaries.extend(["SyntheticValueOne", "SyntheticValueTwo"])
        report = self.scan("--scope", "worktree", "--max-findings", "1", expected_code=2)
        self.assertEqual(len(report["findings"]), 1)
        self.assertEqual(report["summary"]["candidate_count"], 2)
        self.assertTrue(any(item["type"] == "finding_output_limit" for item in report["coverage_gaps"]))

    def test_invalid_arguments_do_not_repeat_private_argument(self):
        private_argument = "SyntheticPrivateArgument"
        self.canaries.append(private_argument)
        report = self.scan("--scope", private_argument, expected_code=3)
        self.assertEqual(report["error"]["type"], "invalid_arguments")

    def test_ref_names_are_checked_without_being_echoed(self):
        self.init_git()
        (self.repo / "README.md").write_text("# Example\n", encoding="utf-8")
        self.git("add", "README.md")
        self.git("commit", "--quiet", "-m", "Fixture")
        private_ref = "ghp_" + "SyntheticPrivateBranch" * 2
        self.canaries.append(private_ref)
        self.git("branch", private_ref)
        report = self.scan("--scope", "history", expected_code=1)
        self.assertTrue(any(item["scope"] == "ref" and item["category"] == "sensitive_ref_name" for item in report["findings"]))

    def test_empty_repository_config_is_still_scanned(self):
        self.init_git()
        report = self.scan("--scope", "history", expected_code=1)
        self.assertEqual(report["summary"]["reachable_commits"], 0)
        self.assertTrue(any(item["scope"] == "git-config" and item["category"] == "email_address" for item in report["findings"]))

    def test_utf16_configuration_is_scanned_without_exposing_values(self):
        secret = "SyntheticUtf16SecretValue"
        self.canaries.append(secret)
        (self.repo / ".env.local").write_text(f"password: {secret}\n", encoding="utf-16")
        report = self.scan("--scope", "worktree", expected_code=1)
        self.assertIn("sensitive_configuration_file", report["categories"])
        self.assertIn("credential_assignment", report["categories"])

    def test_missing_git_returns_safe_error_without_traceback(self):
        environment = dict(os.environ, PATH="")
        report = self.scan("--scope", "history", expected_code=3, environment=environment)
        self.assertEqual(report["error"]["type"], "git_not_found")


if __name__ == "__main__":
    unittest.main()

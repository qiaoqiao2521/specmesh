import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GATE = ROOT / "tools" / "public_release_gate.py"
PERSONAL_USER = "mu" + "qiao"
SLOT_NAME = "qiaoqiao" + "2521"


def join(*parts):
    return "".join(parts)


def ip(*octets):
    return ".".join(str(part) for part in octets)


def run_git(repo, *args):
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert result.returncode == 0, result.stderr
    return result.stdout


def write_file(repo, rel, content):
    target = repo / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")


def init_repo(base, name, files=None):
    repo = base / name
    repo.mkdir(parents=True)
    run_git(repo, "init", "-q")
    run_git(repo, "symbolic-ref", "HEAD", "refs/heads/main")
    run_git(repo, "config", "user.name", "Gate Test")
    run_git(repo, "config", "user.email", "gate@example.invalid")
    for rel, content in (files or {}).items():
        write_file(repo, rel, content)
    run_git(repo, "add", "-f", "-A")
    run_git(repo, "commit", "-q", "-m", "baseline")
    base_sha = run_git(repo, "rev-parse", "HEAD").strip()
    run_git(repo, "update-ref", "refs/remotes/origin/main", base_sha)
    return repo


def commit_all(repo, message):
    run_git(repo, "add", "-f", "-A")
    run_git(repo, "commit", "-q", "-m", message)
    return run_git(repo, "rev-parse", "HEAD").strip()


def run_gate(repo, *extra, env=None):
    return subprocess.run(
        [
            sys.executable,
            str(GATE),
            "--repo",
            str(repo),
            "--base",
            "origin/main",
            "--json",
            *extra,
        ],
        cwd=repo,
        env=env,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )


class PublicReleaseGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def test_gate_is_executable(self):
        self.assertTrue(os.access(GATE, os.X_OK))

    def test_p1_personal_home_paths_all_variants_and_generic_safety(self):
        home_path = join("/", "home/", PERSONAL_USER, "/notes.txt")
        mac_path = join("/", "Users/", PERSONAL_USER, "/notes.txt")
        win_path = join("C:", "\\", "Users", "\\", PERSONAL_USER, "\\notes.txt")
        repo = init_repo(
            self.base,
            "paths",
            {
                "docs/paths.md": "\n".join((home_path, mac_path, win_path)) + "\n",
                "tests/test_generic.py": "print('/home/alice/project', '/tmp/demo.txt')\n",
                "docs/generic.md": "user=/home/user/project\n",
            },
        )
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        worktree_p1 = [
            item
            for item in payload["findings"]
            if item["phase"] == "worktree" and item["rule"] == "P1"
        ]
        self.assertEqual({item["path"] for item in worktree_p1}, {"docs/paths.md"})
        self.assertEqual(len(worktree_p1), 3)
        self.assertEqual(
            {item["category"] for item in worktree_p1}, {"personal_home_path"}
        )
        for raw in (home_path, mac_path, win_path):
            self.assertNotIn(raw, result.stdout)
        failed = run_gate(repo, "--fail-on-error")
        self.assertEqual(failed.returncode, 1)

    def test_p2_secret_email_ip_and_slot_detection_with_redacted_output(self):
        private_key = join("-----BEGIN RSA ", "PRIVATE KEY-----", "\n", "BODY")
        sk_token = join("sk-", "A" * 28)
        ghp_token = join("ghp_", "B" * 28)
        aiza_token = join("AIza", "C" * 28)
        xoxb_token = join("xoxb-", "1234567890-abcdef")
        email_address = join("real.person", "@", "gmail.com")
        private_ip = ip(192, 168, 50, 23)
        lan_ip = ip(10, 2, 3, 4)
        tailscale_ip = ip(100, 74, 111, 55)
        public_ip = ip(8, 8, 8, 8)
        repo = init_repo(
            self.base,
            "secrets",
            {
                "secrets/sample.txt": "\n".join(
                    (
                        private_key,
                        f"sk={sk_token}",
                        f"ghp={ghp_token}",
                        f"aiza={aiza_token}",
                        f"slack={xoxb_token}",
                        f"mail={email_address}",
                        f"private={private_ip}",
                        f"lan={lan_ip}",
                        f"tailscale={tailscale_ip}",
                        f"public={public_ip}",
                        f"slot={SLOT_NAME}",
                    )
                )
                + "\n"
            },
        )
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        p2 = [
            item
            for item in payload["findings"]
            if item["phase"] == "worktree" and item["rule"] == "P2"
        ]
        categories = [item["category"] for item in p2]
        self.assertEqual(categories.count("private_key"), 1)
        self.assertEqual(categories.count("api_token"), 4)
        self.assertEqual(categories.count("personal_email"), 1)
        self.assertEqual(categories.count("disallowed_ipv4"), 4)
        self.assertEqual(categories.count("personal_slot_name"), 1)
        for raw in (
            sk_token,
            ghp_token,
            aiza_token,
            xoxb_token,
            email_address,
            private_ip,
            lan_ip,
            tailscale_ip,
            public_ip,
            SLOT_NAME,
            "BODY",
        ):
            self.assertNotIn(raw, result.stdout)

    def test_p3_tracked_junk_and_lockfile_allowlist(self):
        junk = [
            "artifacts/run.log",
            "artifacts/db.sqlite",
            "artifacts/db.sqlite-wal",
            "artifacts/backup.bak",
            "artifacts/backup.bak-20260101",
            "artifacts/server.pid",
            "artifacts/data.db",
            "artifacts/module.pyc",
            "artifacts/__pycache__/note.txt",
            "artifacts/cache.lock",
        ]
        allowed = [
            "artifacts/package-lock.json",
            "artifacts/uv.lock",
            "artifacts/poetry.lock",
        ]
        files = {path: "placeholder\n" for path in junk + allowed}
        repo = init_repo(self.base, "junk", files)
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        p3 = [
            item
            for item in payload["findings"]
            if item["phase"] == "worktree" and item["rule"] == "P3"
        ]
        found_paths = {item["path"] for item in p3}
        self.assertEqual(found_paths, set(junk))
        self.assertFalse(found_paths & set(allowed))
        self.assertEqual(len(p3), len(junk))
        self.assertEqual(payload["summary"]["P3"], len(junk))

    def test_p4_catches_reverted_leaks_and_commit_message_leak(self):
        repo = init_repo(self.base, "history", {"README.md": "clean baseline\n"})
        leak_home = join("/", "home/", PERSONAL_USER, "/private-note.txt")
        write_file(repo, "docs/history-leak.md", f"home={leak_home}\n")
        write_file(repo, "artifacts/history.log", "old log\n")
        leak_commit = commit_all(repo, f"add leaks {SLOT_NAME}")
        run_git(repo, "rm", "-q", "docs/history-leak.md", "artifacts/history.log")
        run_git(repo, "commit", "-q", "-m", "remove leaks in later commit")

        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(len(payload["unpushed_commits"]), 2)
        self.assertEqual(payload["summary"]["unpushed_commit_count"], 2)
        self.assertIn(leak_commit, payload["summary"]["offending_commits"])
        worktree_leaks = [
            item
            for item in payload["findings"]
            if item["phase"] == "worktree"
            and item["path"] in {"docs/history-leak.md", "artifacts/history.log"}
        ]
        self.assertEqual(worktree_leaks, [])
        history_leaks = [
            item for item in payload["findings"] if item["phase"] == "P4"
        ]
        self.assertTrue(
            any(
                item["rule"] == "P1"
                and item["category"] == "personal_home_path"
                and item["commit"] == leak_commit
                and item["path"] == "docs/history-leak.md"
                for item in history_leaks
            )
        )
        self.assertTrue(
            any(
                item["rule"] == "P3"
                and item["category"] == "tracked_junk"
                and item["commit"] == leak_commit
                and item["path"] == "artifacts/history.log"
                for item in history_leaks
            )
        )
        self.assertTrue(
            any(
                item["rule"] == "P2"
                and item["category"] == "personal_slot_name"
                and item["commit"] == leak_commit
                and item["path"] == "<commit-message>"
                for item in history_leaks
            )
        )
        self.assertNotIn(leak_home, result.stdout)
        self.assertNotIn(SLOT_NAME, result.stdout)

    def test_false_positive_safety_for_loopback_examples_versions_and_generic_paths(self):
        safe_content = "\n".join(
            (
                "loopback=127.0.0.1",
                "bind=0.0.0.0",
                "rfc1=192.0.2.10",
                "rfc2=198.51.100.7",
                "rfc3=203.0.113.9",
                "user=user@example.com",
                "example=example@example.com",
                "home=/home/alice/project",
                "mac=/Users/alice/project",
                "win=C:\\Users\\alice\\project",
                "tmp=/tmp/work/demo.txt",
                "version 1.2.3.4",
                "v1.2.3.4",
                f"public=https://github.com/{SLOT_NAME}/specmesh",
                f"agent=https://github.com/{SLOT_NAME}/AgentTraceMesh",
            )
        )
        repo = init_repo(
            self.base, "safe", {"docs/safe.md": safe_content + "\n"}
        )
        result = run_gate(repo, "--fail-on-error")
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        self.assertEqual(payload["findings"], [])
        self.assertEqual(payload["summary"]["total"], 0)
        for rule in ("P1", "P2", "P3", "P4", "R4"):
            self.assertEqual(payload["summary"][rule], 0)

    def test_self_calibrate_is_isolated_and_detects_all_mutations(self):
        env = os.environ.copy()
        env["TMPDIR"] = str(self.base)
        human = subprocess.run(
            [sys.executable, str(GATE), "--self-calibrate"],
            cwd=self.base,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(human.returncode, 0, human.stdout + human.stderr)
        match = re.search(r"(\d+)/(\d+) detected", human.stdout)
        self.assertIsNotNone(match)
        detected, total = int(match.group(1)), int(match.group(2))
        self.assertEqual(detected, total)
        self.assertGreaterEqual(total, 12)
        self.assertEqual(list(self.base.glob("public-release-gate-*")), [])

        payload_proc = subprocess.run(
            [sys.executable, str(GATE), "--self-calibrate", "--json"],
            cwd=self.base,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        )
        self.assertEqual(payload_proc.returncode, 0, payload_proc.stdout)
        payload = json.loads(payload_proc.stdout)
        self.assertTrue(payload["passed"])
        self.assertEqual(payload["detected"], payload["total"])
        self.assertGreaterEqual(payload["detected"], 12)
        self.assertTrue(all(check["detected"] for check in payload["checks"]))
        self.assertEqual(payload["safe_baseline_false_positives"], [])
        self.assertEqual(list(self.base.glob("public-release-gate-*")), [])

    def test_allowed_public_repos_only_specmesh_and_agenttracemesh(self):
        allowed_dir = self.base / "allowed"
        allowed = "\n".join(
            (
                f"https://github.com/{SLOT_NAME}/AgentTraceMesh",
                f"https://github.com/{SLOT_NAME}/AgentTraceMesh.git",
                f"https://github.com/{SLOT_NAME}/specmesh",
                f"`{SLOT_NAME}/specmesh`",
                f'"id": "{SLOT_NAME}/AgentTraceMesh"',
            )
        )
        repo = init_repo(allowed_dir, "repo", {"docs/public.md": allowed + "\n"})
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["findings"], [])

        leak_dir = self.base / "leaks"
        personal_names = (
            join("weiyu", "yang"),
            join("dar", "ring", "treherne"),
            join("dar", "ring"),
        )
        private_repos = (
            join("Control", "Mesh"),
            join("Codex-Claude-History-", "Viewer"),
            "ops",
            "CapMesh",
        )
        leak_lines = [
            f"private{index}={SLOT_NAME}/{repo_name}"
            for index, repo_name in enumerate(private_repos, 1)
        ] + [f"name={name}" for name in personal_names]
        repo = init_repo(
            leak_dir, "repo", {"docs/leaks.md": "\n".join(leak_lines) + "\n"}
        )
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        p2 = [
            item
            for item in payload["findings"]
            if item["phase"] == "worktree" and item["rule"] == "P2"
        ]
        self.assertEqual(len(p2), len(leak_lines))
        self.assertTrue(
            all(item["category"] == "personal_slot_name" for item in p2)
        )
        for raw in [SLOT_NAME, *personal_names]:
            self.assertNotIn(raw, result.stdout)

    def test_r4_readme_relative_links_exist_and_broken_links_flagged(self):
        good_readme = "\n".join(
            (
                "# Demo",
                "[guide](docs/guide.md)",
                "![image](docs/image.png)",
                "[angle](<docs/guide.md>)",
                "[anchor](#section)",
                "[external](https://example.com/page)",
            )
        ) + "\n"
        repo = init_repo(
            self.base,
            "good-readme",
            {
                "README.md": good_readme,
                "docs/guide.md": "# Guide\n",
                "docs/image.png": "placeholder\n",
            },
        )
        result = run_gate(repo, "--fail-on-error")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["findings"], [])

        broken_readme = "\n".join(
            (
                "# Demo",
                "[missing](docs/missing.md)",
                "[escape](../outside.md)",
                "[ok](docs/guide.md)",
            )
        ) + "\n"
        repo = init_repo(
            self.base,
            "broken-readme",
            {"README.md": broken_readme, "docs/guide.md": "# Guide\n"},
        )
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        r4 = [
            item
            for item in payload["findings"]
            if item["phase"] == "worktree" and item["rule"] == "R4"
        ]
        self.assertEqual(len(r4), 2)
        self.assertEqual({item["line"] for item in r4}, {2, 3})
        self.assertTrue(
            all(item["category"] == "broken_readme_link" for item in r4)
        )
        self.assertEqual(payload["summary"]["R4"], 2)
        failed = run_gate(repo, "--fail-on-error")
        self.assertEqual(failed.returncode, 1)

    def test_redaction_test_fixtures_exempt_synthetic_tokens_only(self):
        home_leak = join("/", "home/", PERSONAL_USER, "/notes.txt")
        synthetic_token = join("sk-", "A" * 10, "1234567890")
        real_looking = join("sk-", "Z" * 24)
        private_key_line = join(
            "-----BEGIN ", "PRIVATE KEY-----", " ", "PRIVATE_BODY_"
        )
        ip_value = ip(100, 74, 111, 55)
        test_file = "\n".join(
            (
                f"synthetic={synthetic_token}",
                f'assert "{ip_value}" not in cleaned',
                private_key_line,
                f"home={home_leak}",
                f"real={real_looking}",
            )
        ) + "\n"
        repo = init_repo(
            self.base,
            "redaction",
            {
                "tests/test_public_release_gate.py": test_file,
                "src/config.py": f"synthetic={synthetic_token}\n",
            },
        )
        result = run_gate(repo)
        self.assertEqual(result.returncode, 0, result.stderr)
        payload = json.loads(result.stdout)
        test_findings = [
            item
            for item in payload["findings"]
            if item["path"] == "tests/test_public_release_gate.py"
        ]
        self.assertTrue(
            any(
                item["rule"] == "P1" and item["category"] == "personal_home_path"
                for item in test_findings
            )
        )
        self.assertTrue(
            any(
                item["rule"] == "P2"
                and item["category"] == "api_token"
                and item.get("line") == 5
                for item in test_findings
            )
        )
        self.assertFalse(
            any(item["category"] == "private_key" for item in test_findings)
        )
        self.assertFalse(
            any(item["category"] == "disallowed_ipv4" for item in test_findings)
        )
        self.assertFalse(
            any(item.get("line") == 1 for item in test_findings)
        )
        src_findings = [
            item for item in payload["findings"] if item["path"] == "src/config.py"
        ]
        self.assertTrue(
            any(
                item["rule"] == "P2" and item["category"] == "api_token"
                for item in src_findings
            )
        )
        for raw in (home_leak, synthetic_token, real_looking, ip_value):
            self.assertNotIn(raw, result.stdout)


if __name__ == "__main__":
    unittest.main()

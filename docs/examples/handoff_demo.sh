#!/usr/bin/env bash
# Run from the SpecMesh source root. The Python body is a disposable CLI demo.
set -euo pipefail
test -f specmesh_port/__main__.py || { echo 'Run from the SpecMesh source checkout root.' >&2; exit 2; }
python3 -B - <<'PY_DEMO'
"""Reproduce a lost dirty constraint in two disposable Git checkouts (no network)."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

SOURCE = Path.cwd()
TASK = "plans/ship"
SCOPE = f"{TASK}/approved-limit.txt"
ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}


def git(root: Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(root), "-c", "core.hooksPath=/dev/null", *args],
        env=ENV, check=True, capture_output=True, text=True, timeout=20,
    )
    return result.stdout.strip()


def write(root: Path, name: str, value: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8")


def call(root: Path, *args: str, payload: dict | None = None) -> tuple[int, dict]:
    command = [sys.executable, "-B", "-m", "specmesh_port", "--allowed-root", str(root), *args]
    result = subprocess.run(command, cwd=SOURCE, input=json.dumps(payload) if payload else None,
                            text=True, capture_output=True, timeout=20)
    if result.stderr:
        raise RuntimeError(result.stderr)
    return result.returncode, json.loads(result.stdout)


def main() -> None:
    with tempfile.TemporaryDirectory(prefix="specmesh-demo-") as temp:
        root = Path(temp)
        sender = root / "sender"
        sender.mkdir()
        git(sender, "init", "-q")
        for name, content in {
            "README.md": "# Demo\n",
            "AGENTS.md": "# Project instructions\nRead PROJECT.md and plans/ship/task_plan.md.\n",
            "CLAUDE.md": "@AGENTS.md\n",
            "PROJECT.md": "# Demo\n\n## Why\nShip a batch-export tool.\n\n## Constraints\n- Keep exports local.\n",
            "docs/ARCHITECTURE.md": "# Architecture\nLocal exporter.\n",
            "docs/DECISIONS.md": "# Decisions\n\n## Local-only\nNo external upload.\n",
            f"{TASK}/task_plan.md": "# Batch limits\n\n## Goal\nApply the approved batch limit.\n\n## Status\nin progress\n\n## Next\nImplement the limit recorded in approved-limit.txt.\n",
            f"{TASK}/findings.md": "# Findings\n\n## Evidence\n- Baseline recorded.\n",
            f"{TASK}/progress.md": "# Progress\n\n## Current\nin progress\n",
        }.items():
            write(sender, name, content)
        git(sender, "add", ".")
        git(sender, "-c", "user.name=Demo", "-c", "user.email=demo@example.invalid",
            "commit", "-qm", "Synthetic project baseline")
        head = git(sender, "rev-parse", "HEAD")
        # The reviewer-approved limit was written after commit (untracked).
        write(sender, SCOPE, "max_batch=20\n")
        request = {
            "contract_version": "specmesh.port.v1-draft", "operation": "prepare_handoff",
            "repo_root": str(sender), "expected_head": head, "task_path": TASK, "mode": "read_only",
        }
        status, check = call(sender, payload={**request, "operation": "check"})
        assert status == 0 and check["status"] == "pass", check
        status, packet = call(sender, "--handoff", "json", "--scope-path", SCOPE, payload=request)
        assert status == 0 and packet["state"] == "ready" and packet["executable"], packet
        retained = next(row for row in packet["dirty_coverage"]["entries"] if row["path"] == SCOPE)
        assert retained["kind"] == "untracked" and retained["retained_content"] == "max_batch=20\n"
        print("Source structural check:", check["status"])
        print("Handoff:", packet["state"], "| next:", packet["next_step"]["statement"]["text"])
        print("Scoped material:", retained["path"], f"[{retained['kind']}]")
        print("Outside scope:", packet["dirty_coverage"]["scope"]["outside_scope"])
        handoff = root / "handoff.json"
        handoff.write_text(json.dumps(packet), encoding="utf-8")
        receiver = root / "receiver"
        git(root, "clone", "-q", "--no-hardlinks", str(sender), str(receiver))
        same_head = git(receiver, "rev-parse", "HEAD") == head
        missing = not (receiver / SCOPE).exists()
        assert same_head and missing
        print("\nBEFORE | Git HEAD matches:", same_head, "| approved limit missing:", missing)
        status, before = call(receiver, "--task-path", TASK, "--scope-path", SCOPE,
                              "--verify-handoff", str(handoff))
        codes = [issue["code"] for issue in before["issues"]]
        assert status == 3 and before["state"] == "blocked" and not before["executable"]
        assert "dirty_file_missing" in codes, before
        print("Verify:", before["state"], "| executable:", before["executable"], "| exit:", status)
        print("Issue codes:", ", ".join(codes))
        # Simulate separately authorized transfer of the exact fixture bytes.
        # SpecMesh itself does not write the receiver's project.
        write(receiver, SCOPE, retained["retained_content"])
        status, after = call(receiver, "--task-path", TASK, "--scope-path", SCOPE,
                             "--verify-handoff", str(handoff))
        assert status == 0 and after["verified"] and after["executable"], after
        print("\nAFTER | exact file restored:", (receiver / SCOPE).read_text().strip())
        print("Verify:", after["state"], "| executable:", after["executable"], "| exit:", status)
        print("Verified handoff material, not implemented behavior or external acceptance.")


if __name__ == "__main__":
    main()
PY_DEMO

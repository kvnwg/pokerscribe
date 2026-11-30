"""A benchmark run's files (tools/gtowizard/job.py marks its folder with benchmark-only.json)
are an exam's, never training or tuning data: no other run may reuse them through
REUSE_ARTIFACTS. The supervisor refuses such a run before its trainer starts."""
from __future__ import annotations

import json
import os
import subprocess
import sys

from tools.cloud import local_test
from tools.cloud import supervisor as sup
from tools.cloud.supervisor import LocalStore, STATE, read_json


def test_a_benchmark_runs_artifacts_are_never_reused(tmp_path):
    runs = tmp_path / "bucket" / "runs"
    bench = LocalStore(str(runs / "hu-phase7-gtowizard"))
    bench.put_bytes(sup.ARTIFACTS + sup.BENCHMARK_MARK, b'{"use": "benchmark_only"}\n')
    bench.put_bytes(sup.ARTIFACTS + "gtowizard-001.jsonl", b'{"type": "hand"}\n')
    other = LocalStore(str(runs / "hu-phase7-checks"))
    other.put_bytes(sup.ARTIFACTS + "decision.json", b"{}\n")
    fake = tmp_path / "fake.json"
    fake.write_text(json.dumps({"iterations": 20, "iteration_seconds": 0.001}))

    def run(reuse, machine):
        run_json = local_test.run_config(str(tmp_path), machine, str(runs / machine), str(fake),
                                         artifact_patterns=["*.json", "*.jsonl"],
                                         reuse_artifacts=reuse)
        p = subprocess.run([sys.executable, local_test.SUPERVISOR, "--run-config", run_json],
                           capture_output=True, text=True, timeout=120)
        assert p.returncode == 0, p.stderr
        return read_json(LocalStore(str(runs / machine)), STATE), tmp_path / machine

    state, mdir = run([{"run": "hu-phase7-gtowizard", "pattern": "*.jsonl"}], "m1")
    assert state["state"] == "failed" and "a benchmark run" in state["detail"]
    assert not os.path.exists(mdir / "checkpoints" / "gtowizard-001.jsonl")
    assert not os.path.exists(mdir / "checkpoints" / "fake.ckpt")     # the trainer never ran
    # Reusing an ordinary run is as before.
    state, mdir = run([{"run": "hu-phase7-checks", "pattern": "decision.json"}], "m2")
    assert state["state"] == "done"
    assert os.path.exists(mdir / "checkpoints" / "decision.json")

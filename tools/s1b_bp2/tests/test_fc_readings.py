"""The free check's readings split by item (route_l/free_check/readings.sh, ONLY; plan.json,
amendment 3): unset, the script checks every file and build as before; with ONLY it checks the
ones its items use and no other, and refuses an item it doesn't know. The script runs here on
stand-in files up to its first check that fails (a stand-in build can't have the pinned
sha256), so nothing is played."""
import hashlib
import json
import os
import re
import shutil
import subprocess

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(
    __file__)))))
FC = os.path.join(ROOT, "docs", "research", "runs", "s1b", "blueprint2", "route_l", "free_check")
ITEMS = ["i", "ii", "iii", "iv", "v", "vi"]


def setup(tmp_path, files):
    """readings.sh and plan.json seven folders down (the script finds the repo that far up),
    stand-in stage files `files` (RUN, UNTIL) with their records, stand-in builds."""
    w = tmp_path.joinpath("a", "b", "c", "d", "e", "f", "g", "free_check")
    w.mkdir(parents=True)
    for n in ("readings.sh", "plan.json"):
        shutil.copy(os.path.join(FC, n), w / n)
    data, rec = tmp_path / "fc", tmp_path / "rec"
    for run, until in files:
        f = data / "runs" / run / f"strategy-{until}.bps"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(f"{run} {until}".encode())
        r = rec / run / "train.jsonl"
        r.parent.mkdir(parents=True, exist_ok=True)
        with open(r, "a", encoding="utf-8") as out:
            out.write(json.dumps({"done": until,
                                  "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}) + "\n")
    for b in ("bin/blueprint", "bin/lbr6", "pe/pokerscribe_engine.abi3.so", "v/bin/search",
              "v/pe/pokerscribe_engine.abi3.so"):
        p = data / b
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(b"a stand-in build")
    return w, data, rec


def readings(w, data, rec, only=None):
    env = dict(os.environ, FC=str(data), REC=str(rec), K10=str(data / "k10"))
    env.pop("ONLY", None)
    env.pop("DRY", None)
    if only is not None:
        env["ONLY"] = only
    return subprocess.run(["bash", str(w / "readings.sh")], env=env, capture_output=True,
                          text=True, timeout=120)


ONE = [("Vlm", 1_024_000_000), ("C", 1_024_000_000)]
ALL = ONE + [("Vlm", 16_000_000), ("C", 16_000_000)]


@pytest.mark.skipif(shutil.which("sha256sum") is None, reason="readings.sh needs sha256sum")
@pytest.mark.parametrize("only, files, stop", [
    # Unset: all six items, every file and build checked, in the old order of the builds.
    (None, ONE + [("Vlm", 16_000_000)], "C/strategy-16000000.bps: sha256 differs"),
    (None, ALL, "STOP: blueprint differs from plan.json"),
    # The second container's item: Vlm's 1,024M file only, then the reading build.
    ("v", [("Vlm", 1_024_000_000)], "STOP: search differs from plan.json"),
    ("v", [("C", 1_024_000_000)], "Vlm/strategy-1024000000.bps: sha256 differs"),
    # This container's items: both 1,024M files and both 16M files (vi), the training build.
    ("i ii iii iv vi", ONE + [("Vlm", 16_000_000)], "C/strategy-16000000.bps: sha256 differs"),
    ("i ii iii iv vi", ALL, "STOP: blueprint differs from plan.json"),
    ("ii", ONE, "STOP: lbr6 differs from plan.json"),
    ("i", ONE, "STOP: the training build's bindings differ from plan.json"),
    ("vi", ALL, "STOP: the training build's bindings differ from plan.json"),
])
def test_only_checks_the_files_and_builds_its_items_use(tmp_path, only, files, stop):
    w, data, rec = setup(tmp_path, files)
    r = readings(w, data, rec, only)
    assert r.returncode == 2, r.stdout + r.stderr
    assert stop in r.stdout, r.stdout + r.stderr
    steps = [json.loads(x) for x in (w / "results" / "readings" / "steps.jsonl").read_text()
             .splitlines()]
    assert len(steps) == 1 and steps[0]["step"].startswith("STOP: ")


def test_only_refuses_an_item_it_does_not_know(tmp_path):
    w, data, rec = setup(tmp_path, ALL)
    r = readings(w, data, rec, "v vii")
    assert r.returncode == 2 and "ONLY: no item 'vii'" in r.stdout
    assert not (w / "results").exists()


def test_every_inline_python_program_compiles():
    # A program inside a shell string keeps the string's indentation: one moved in with its item
    # fails, and a failed check reads as the check's own stop (the split's dry run caught (ii)'s).
    sh = open(os.path.join(FC, "readings.sh"), encoding="utf-8").read()
    progs = re.findall(r'"\$PY" -c "\n(.*?)"\)?(?: \|\||$)', sh, flags=re.S | re.M)
    assert len(progs) == 2
    for p in progs:
        # as the shell hands it over: its variables in, its escaped quotes plain
        p = re.sub(r"\$[A-Za-z_]+", "0", p).replace('\\"', '"')
        compile(p, "readings.sh", "exec")


def test_every_item_is_guarded_and_all_six_is_the_default():
    sh = open(os.path.join(FC, "readings.sh"), encoding="utf-8").read()
    assert "ONLY=${ONLY:-i ii iii iv v vi}" in sh
    lines = sh.splitlines()
    heads = [n for n, x in enumerate(lines) if x.startswith("# --- (")]
    assert [lines[n].split("(")[1].split(")")[0] for n in heads] == ITEMS
    for n, item in zip(heads, ITEMS):
        assert lines[n + 1] == f"if on {item}; then"
    # Between the guards nothing plays: every step's command is inside its item's guard.
    body = lines[heads[0]:]
    depth, outside = 0, []
    for x in body:
        if x.startswith("if on "):
            depth += 1
        elif x == "fi":
            depth -= 1
        elif depth == 0 and x.strip() and not x.startswith("#"):
            outside.append(x)
    assert outside == ['log "readings done" "\\"only\\":\\"$ONLY\\""',
                       'echo "readings done ($ONLY): $OUT"']

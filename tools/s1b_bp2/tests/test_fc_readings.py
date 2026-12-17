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
import sys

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


# Amendment 5 (plan.json; Kevin's decision (c1) after the stop on item (v)): S is S_off, the same
# searcher with multi=off, on fresh seeds; amendment 4's mcache=32 goes with the multiway search.
# A table or count saved before it is set aside, unread, and played again.

def _sh():
    return open(os.path.join(FC, "readings.sh"), encoding="utf-8").read()


def _plan():
    return json.load(open(os.path.join(FC, "plan.json"), encoding="utf-8"))


def _a(plan, n):
    a = [x for x in plan["amendments"] if x["number"] == n]
    assert len(a) == 1
    return a[0]


def test_the_searcher_is_s_off_wherever_s_plays():
    sh = _sh()
    names = re.findall(r'^searcher\(\) \{ echo "(.*)"; \}$', sh, flags=re.M)
    assert len(names) == 1
    name = names[0]
    assert name == "search6:$1?tables=$K10&read=$RULES&$S_OPTS&leaf=$1.leaf&map=1"
    # S at the seven tables and S's counts both name the searcher through it.
    assert '"$REPO/tools/compare.py" "$(searcher "$VLM")"' in sh
    assert '--strategies "$VLM?read=$RULES,$(searcher "$VLM")"' in sh
    assert sh.count("search6:") == 1
    plan = _plan()
    # Item (v)'s entry keeps the options registered first; amendment 5's are D4's S_off: the same
    # with multi=off and without the multiway options (no mcache=, which search6 refuses then).
    first = plan["items"]["v"]["search_options"]
    assert "multi=average" in first and "mcache" not in first
    opts = _a(plan, 5)["item_v"]["search_options"]
    assert opts == "iters=400/300/1000&min=32&multi=off"
    assert opts.split("&")[:2] == first.split("&")[:2]
    assert 'S_OPTS=$(want "$A5[\'search_options\']")' in sh


def test_the_tools_pins_follow_the_amendments():
    plan = _plan()
    a4, a5 = _a(plan, 4), _a(plan, 5)
    for f in ("readings.sh", "summarize.py"):
        pin = f"docs/research/runs/s1b/blueprint2/route_l/free_check/{f}"
        now = hashlib.sha256(open(os.path.join(FC, f), "rb").read()).hexdigest()
        assert a5["tools_sha256"][pin]["now"] == plan["tools_sha256"][pin] == now
        assert a5["tools_sha256"][pin]["was"] != now
    rs = "docs/research/runs/s1b/blueprint2/route_l/free_check/readings.sh"
    assert a5["tools_sha256"][rs]["was"] == a4["tools_sha256"][rs]["now"]


def test_s_off_plays_on_the_amendments_seeds_registered_before_use():
    sh, plan = _sh(), _plan()
    a5 = _a(plan, 5)["item_v"]
    assert '--seed $(( S_SEED + k ))' in sh and '--seed "$COUNT_SEED"' in sh
    assert 'S_SEED=$(want "$A5[\'seed\']")' in sh and 'COUNT_SEED=$(want "$A5[\'count_seed\']")' in sh
    first = a5["seed"]
    used = set(range(first, first + 7)) | {a5["count_seed"]}
    assert len(used) == 8
    # fresh: none of item (v)'s first seeds, and all in the amendment's own allocation
    old = {plan["items"]["i"]["seed"] + k for k in range(7)} | {plan["items"]["v"]["count_seed"]}
    assert not used & old
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "seeds.py"), "check", str(min(used)),
                        str(max(used)), "--use", "s1b-route-l-free-check-amendment5"],
                       capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    # summarize.py checks the tables against the same seeds
    sys.path.insert(0, FC)
    try:
        import summarize
    finally:
        sys.path.remove(FC)
    assert summarize.seed_base(plan, "S") == first
    assert summarize.seed_base(plan, "T") == plan["items"]["i"]["seed"]
    before = dict(plan, amendments=[x for x in plan["amendments"] if x["number"] != 5])
    assert summarize.seed_base(before, "S") == plan["items"]["i"]["seed"]


def _guard(tmp_path, other):
    """readings.sh's amended() and its S-table guard, run for one table whose saved result
    names `other` as the searcher (None: no saved result); prints "play" when it would play."""
    sh = _sh()
    amended = re.findall(r"^amended\(\) \{.*\}$", sh, flags=re.M)
    assert len(amended) == 1
    start = sh.index('    if [ -f "$OUT/S-$t.json" ]; then\n')
    guard = sh[start:sh.index("\n    fi\n", start) + len("\n    fi\n")]
    out = tmp_path / "readings"
    out.mkdir()
    if other is not None:
        (out / "S-mixed.json").write_text(json.dumps({"args": {"other": other}}))
        (out / "S-mixed.out").write_text("first out")
        (out / "S-mixed.err").write_text("")
    script = f'set -euo pipefail\nPY=python3\nOUT={out}\n{amended[0]}\nfor t in mixed; do\n{guard}    echo play\ndone\n'
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout.split(), sorted(p.name for p in out.iterdir())


A4 = ("search6:/root/fc-v/runs/Vlm/strategy-1024000000.bps?tables=/k10&read=r&iters=400/300/1000&min=32"
      "&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=x.leaf&map=1")
A5 = "search6:/root/fc-v/runs/Vlm/strategy-1024000000.bps?tables=/k10&read=r&iters=400/300/1000&min=32&multi=off&leaf=x.leaf&map=1"


def test_a_table_saved_under_amendment_5_is_kept(tmp_path):
    # on either container: the name's paths differ (/root/fc-v there, /root/fc-cloud here)
    played, files = _guard(tmp_path, A5.replace("/root/fc-v/", "/root/fc-cloud/"))
    assert played == [] and files == ["S-mixed.err", "S-mixed.json", "S-mixed.out"]


def test_a_table_saved_before_amendment_5_is_set_aside_and_played_again(tmp_path):
    played, files = _guard(tmp_path, A4)
    assert played == ["play"]
    assert files == ["S-mixed.before-amendment5.err", "S-mixed.before-amendment5.json",
                     "S-mixed.before-amendment5.out"]
    assert json.loads((tmp_path / "readings" / "S-mixed.before-amendment5.json").read_text()) == {
        "args": {"other": A4}}


def test_a_table_not_saved_is_played(tmp_path):
    played, files = _guard(tmp_path, None)
    assert played == ["play"] and files == []


def _count_guard(tmp_path, strategies):
    """readings.sh's counted() and the counting run's guard, for a saved count whose last line
    names `strategies`; prints "count" when it would count again."""
    sh = _sh()
    counted = re.findall(r"^counted\(\) \{.*\}$", sh, flags=re.M)
    assert len(counted) == 1
    start = sh.index('  if [ -f "$OUT/S-count.json" ] && ! counted "$OUT/S-count.out"; then\n')
    guard = sh[start:sh.index("\n  fi\n", start) + len("\n  fi\n")]
    out = tmp_path / "readings"
    out.mkdir()
    (out / "S-count.json").write_text("{}")
    (out / "S-count.out").write_text("loading\n" + json.dumps({"strategies": strategies}) + "\n")
    (out / "S-count.err").write_text("")
    script = (f'set -euo pipefail\nPY=python3\nOUT={out}\n{counted[0]}\n{guard}'
              f'[ -f "$OUT/S-count.json" ] || echo count\n')
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=60)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout.split(), sorted(p.name for p in out.iterdir())


def test_a_count_saved_under_amendment_5_is_kept(tmp_path):
    played, files = _count_guard(tmp_path, ["/root/fc-cloud/v.bps?read=r", A5])
    assert played == [] and files == ["S-count.err", "S-count.json", "S-count.out"]


def test_a_count_saved_before_amendment_5_is_set_aside_and_counted_again(tmp_path):
    played, files = _count_guard(tmp_path, ["/root/fc-v/v.bps?read=r", A4])
    assert played == ["count"]
    assert files == ["S-count.before-amendment5.err", "S-count.before-amendment5.json",
                     "S-count.before-amendment5.out"]


@pytest.mark.skipif(shutil.which("sha256sum") is None, reason="readings.sh needs sha256sum")
@pytest.mark.parametrize("leaf, ok", [(b"the recorded tables", True), (b"other tables", False),
                                      (None, False)])
def test_s_plays_with_the_leaf_file_its_record_names(tmp_path, leaf, ok):
    sh = _sh()
    start = sh.index('  if [ -f "$OUT/leaf-file.json" ] && [ "$DRY" != 1 ]; then\n')
    guard = sh[start:sh.index("\n  fi\n", start) + len("\n  fi\n")]
    out, vlm = tmp_path / "readings", tmp_path / "v.bps"
    out.mkdir()
    rec = hashlib.sha256(b"the recorded tables").hexdigest()
    (out / "leaf-file.json").write_text(json.dumps({"sha256": rec, "bytes": 19}))
    if leaf is not None:
        (tmp_path / "v.bps.leaf").write_bytes(leaf)
    script = (f'set -euo pipefail\nPY=python3\nOUT={out}\nVLM={vlm}\nDRY=0\nW={tmp_path}\n'
              'sha() { sha256sum "$1" | cut -c1-64; }\n'
              'want() { "$PY" -c "import sys; print(eval(sys.argv[1]))" "$1"; }\n'
              'stop() { echo "STOP: $*"; exit 2; }\n'
              f'{guard}echo plays\n')
    r = subprocess.run(["bash", "-c", script], capture_output=True, text=True, timeout=60)
    if ok:
        assert r.returncode == 0 and r.stdout.split() == ["plays"], r.stdout + r.stderr
    else:
        assert r.returncode == 2 and "differs from leaf-file.json's record" in r.stdout

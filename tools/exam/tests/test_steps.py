"""The job with a list of steps (tools/exam/steps.py) on stand-ins: each step alone, one that fails, a stop and a restart, no time left, what is refused."""
import hashlib
import json
import os
import shutil
import signal
import subprocess
import sys
import threading
import time

import pytest

from tools.exam import job as J
from tools.exam import steps as S

ROWS = [[1.5, -2.25], [0.1 + 0.2, 7.0]]
# A stand-in for every program. ``rows``: sessions as ``seats`` prints them. ``files``: a script that makes three files, one after the other, and skips what is there.
TOOL = f"""#!{sys.executable}
import json, os, sys, time
what, *args = sys.argv[1:]
with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "calls.log"), "a") as f:
    f.write(" ".join([what, *args, os.environ.get("WORD", "")]).strip() + "\\n")
if what == "rows":
    for i, r in enumerate(json.loads(args[0])):
        print(json.dumps({{"session": i, "bb_per_100": r}}))
elif what == "files":
    for name in ("a/one", "a/two", "three"):
        p = os.path.join(args[0], name)
        if not os.path.exists(p):
            os.makedirs(os.path.dirname(p), exist_ok=True)
            open(p + ".part", "w").write(name + " made in " + str(os.getpid()))
            os.rename(p + ".part", p)
            time.sleep(float(args[1]))
elif what == "make":
    open(args[0], "w").write("small")
elif what == "sleep":
    time.sleep(float(args[0]))
elif what == "fail":
    sys.exit("told to fail")
else:
    print(what, *args)
"""


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


class Lab:
    def __init__(self, tmp):
        self.tmp, self.dir, self.bins = tmp, tmp / "run", tmp / "bins"
        for x in (self.dir, self.bins, tmp / "k200"):
            x.mkdir()
        for b in ("exam", "tool"):
            (self.bins / b).write_text(TOOL)
            (self.bins / b).chmod(0o755)
        (tmp / "k200" / "river.abs").write_text("river")
        (self.dir / "big.bps").write_text("big")
        self.cfg = {
            "format": S.FORMAT, "name": "lab", "engine": {}, "python": {}, "cargo": {}, "threads": 2, "trained": {}, "fetched": [], "processed": {},
            "cards": {"k200": {"dir": str(tmp / "k200"), "files": {"river.abs": sha("river")}}},
            "files": {"big": {"file": "big.bps", "bytes": 3, "sha256": sha("big"), "cards": "k200", "read": "never-all-in"}},
            "agents": {"big": "blueprint:{big}&map=1"}, "steps": []}

    def step(self, name, *runs, **more):
        s = {"name": name, "about": name, "on": "yes", "minutes": 1, "limit": 1, "needs": ["big"], "build": [["folk", "example", "tool"]],
             "runs": [{"to": f"{i}.txt", "cmd": ["{program:tool}", *r]} for i, r in enumerate(runs)], **more}
        self.cfg["steps"].append(s)
        return s

    def job(self, **more):
        text = json.dumps(self.cfg)
        return S.Steps(json.loads(text), str(self.dir), text=text, bins=str(self.bins), tick=0.01, out=open(self.tmp / "out", "a"), err=open(self.tmp / "err", "a"), **more)

    def state(self, name):
        return json.loads((self.dir / f"after-{name}.json").read_text())

    def calls(self):
        p = self.bins / "calls.log"
        return p.read_text().splitlines() if p.exists() else []


@pytest.fixture
def lab(tmp_path):
    return Lab(tmp_path)


def test_a_step_that_fails_or_is_off_never_stops_the_next_one(lab):
    lab.step("one", ["says", "{agent:big}", "{file:big}", "{cards:big}", "{threads}"])
    lab.step("two", ["first"], ["fail"], ["never"])
    lab.step("three", ["never"], on="no", **{"why off": "nobody has written it"})
    lab.step("four", ["last"])
    assert lab.job().run() == 0
    assert [lab.state(n)["state"] for n in ("one", "two", "three", "four")] == ["done", "failed", "off", "done"]
    at, k = lab.dir / "big.bps", lab.tmp / "k200"
    assert (lab.dir / "after-one--0.txt").read_text() == f"says blueprint:{at}?tables={k}&read=never-all-in&map=1 {at} {k} 2\n"
    assert "told to fail" in lab.state("two")["why"] and lab.state("three")["why"] == "nobody has written it"
    assert (lab.dir / "after-two--0.txt").read_text() == "first\n"      # what it had finished is kept
    assert not any(x.startswith("never") for x in lab.calls())
    n = len(lab.calls())
    assert lab.job().run() == 0 and len(lab.calls()) == n       # nothing is played twice, and what failed isn't tried again


def test_a_step_can_build_on_what_an_earlier_one_found(lab):
    lab.step("one", ["says", "0.15"])
    lab.step("two", ["says", "{results}/after-one--0.txt"])
    assert lab.job().run() == 0
    at = lab.dir / "after-one--0.txt"
    assert (lab.dir / "after-two--0.txt").read_text().split() == ["says", str(at)] and at.read_text().split() == ["says", "0.15"]


def test_a_step_starts_only_if_its_time_still_fits_and_is_ended_at_its_limit(lab):
    lab.step("long", ["never"], minutes=50, limit=60)
    lab.step("hung", ["sleep", "30"], minutes=0.001, limit=0.005)
    lab.step("short", ["yes"], minutes=2, limit=3)
    assert lab.job(stop_at=time.time() + 49 * 60).run() == 0
    assert lab.state("long")["state"] == "no time" and "it needs 50" in lab.state("long")["why"]
    assert lab.state("hung")["state"] == "failed" and "still running" in lab.state("hung")["why"] and lab.state("short")["state"] == "done"
    # A new machine with more time left plays it after all.
    assert lab.job(stop_at=time.time() + 51 * 60).run() == 0
    assert lab.state("long")["state"] == "done"


def test_a_wrong_file_ends_only_the_steps_that_need_it(lab):
    lab.cfg["files"]["bad"] = {**lab.cfg["files"]["big"], "file": "bad.bps"}
    lab.step("a", ["never"], needs=["big", "bad"])
    lab.step("b", ["yes"])
    (lab.dir / "bad.bps").write_text("bag")
    assert lab.job().run() == 0
    assert "checksum is another one" in lab.state("a")["why"] and lab.state("b")["state"] == "done" and not any(x.startswith("never") for x in lab.calls())


def test_a_known_reading_that_differs_in_the_last_digit_ends_only_its_own_step(lab):
    known = {"name": "people", "cmd": ["{program:tool}", "rows", json.dumps(ROWS)], "rows": ROWS}
    lab.step("folk", ["yes"], known=[known])
    lab.step("next", ["yes"])
    assert lab.job().run() == 0 and lab.state("folk")["state"] == "done"
    assert json.loads((lab.dir / "after-folk-known-people.json").read_text())["same"] is True

    other = Lab(lab.tmp / "other") if (lab.tmp / "other").mkdir() is None else None
    other.step("folk", ["never"], known=[{**known, "rows": [ROWS[0], [0.3, 7.0]]}])
    other.step("next", ["yes"])
    assert other.job().run() == 0 and other.state("folk")["state"] == "failed" and "didn't repeat" in other.state("folk")["why"]
    assert other.state("next")["state"] == "done" and json.loads((other.dir / "after-folk-known-people.json").read_text())["same"] is False
    n = len(other.calls())
    assert other.job().run() == 0 and len(other.calls()) == n       # tools/cloud starts it again: nothing is played a second time
    assert not any(x.startswith("never") for x in other.calls())


def test_a_known_reading_may_allow_a_few_sessions_to_differ_and_names_them(lab):
    then = [ROWS[0], [0.3, 7.0], *[[float(i), 1.0] for i in range(4)]]
    now = [ROWS[0], ROWS[1], *then[2:]]
    known = {"name": "people", "cmd": ["{program:tool}", "rows", json.dumps(now)], "rows": then, "differ": 1}
    lab.step("some", ["yes"], known=[known])
    lab.step("many", ["never"], known=[{**known, "rows": [[0.1], *then[1:]]}])
    lab.step("fewer", ["never"], known=[{**known, "rows": [*now, ROWS[0]]}])
    assert lab.job().run() == 0 and [lab.state(n)["state"] for n in ("some", "many", "fewer")] == ["done", "failed", "failed"]
    some, many = (json.loads((lab.dir / f"after-{n}-known-people.json").read_text()) for n in ("some", "many"))
    assert (some["same"], some["different"]) == (True, [1]) and (many["same"], many["different"]) == (False, [0, 1])
    assert "came out different in 1 of 6 sessions (rows 1), and 1 may" in (lab.tmp / "err").read_text()
    lab.cfg["steps"][0]["known"][0]["differ"] = 6
    with pytest.raises(S.Refused, match="known reading"):
        S.check_config(lab.cfg)


def test_the_outside_file_is_fetched_only_while_something_still_needs_it(lab, monkeypatch):
    fetched = []
    monkeypatch.setattr(S.Steps, "fetch", lambda self: fetched.append(self.where("b")["path"]))
    lab.cfg["fetched"], lab.cfg["agents"]["b"] = ["b"], "plcp:{b}"
    known = {"name": "b", "cmd": ["{program:tool}", "rows", json.dumps(ROWS), "{agent:b}"], "rows": ROWS, "needs": ["b"]}
    lab.step("folk", ["one"], ["two"], known=[known])
    assert lab.job().run() == 0 and lab.state("folk")["state"] == "done" and len(fetched) == 1 and any(fetched[0] in x for x in lab.calls())
    # A new machine: the reading came back from the bucket, one of the two results didn't, so the step goes on without the outside file.
    os.remove(lab.dir / "after-folk--1.txt")
    os.remove(lab.dir / "after-folk.json")
    shutil.rmtree(lab.dir / "work", ignore_errors=True)
    assert lab.job().run() == 0 and lab.state("folk")["state"] == "done" and len(fetched) == 1 and (lab.dir / "after-folk--1.txt").exists()
    lab.step("where", ["{file:b}"], needs=["b"])        # another step needs it for its own tables
    shutil.rmtree(lab.dir)
    lab.dir.mkdir()
    (lab.dir / "big.bps").write_text("big")
    assert lab.job().run() == 0 and lab.state("where")["state"] == "done" and len(fetched) == 2


def test_what_is_finished_goes_out_while_the_step_runs_and_comes_back_on_a_new_machine(lab, monkeypatch):
    monkeypatch.setattr(S, "SETTLED", 0.05)
    lab.step("script", runs=[{"cmd": ["{program:tool}", "files", "{out}", "0.6"], "env": {"WORD": "at {scratch}"}}])
    job, seen = lab.job(), {}

    def stop_after_one():
        for _ in range(1000):
            if (lab.dir / "after-script--a--one").exists():
                break
            time.sleep(0.01)
        seen["state"] = lab.state("script")
        job.on_signal(signal.SIGTERM, None)
    t = threading.Thread(target=stop_after_one)
    t.start()
    assert job.run() == J.EXIT_STOPPED
    t.join()
    assert seen["state"]["state"] == "started" and lab.state("script") == {**lab.state("script"), "state": "stopped", "tries": 0}
    first = (lab.dir / "after-script--a--one").read_text()
    # A new machine: only the files that go to storage are there.
    shutil.rmtree(lab.dir / "work")
    assert lab.job().run() == 0 and lab.state("script")["state"] == "done"
    assert (lab.dir / "after-script--a--one").read_text() == first and (lab.dir / "after-script--three").exists()
    assert not [x for x in os.listdir(lab.dir) if x.endswith((".part", ".tmp"))]
    assert lab.calls()[-1].endswith("scratch")


@pytest.mark.parametrize("clock", ["the job's own", "the supervisor's"])
def test_a_step_that_the_cap_ends_says_so(lab, clock):
    lab.step("script", minutes=0.001, runs=[{"cmd": ["{program:tool}", "files", "{out}", "30"], "env": {"WORD": "x"}}])
    job = lab.job(stop_at=time.time() + 2)
    if clock == "the supervisor's":
        threading.Timer(1, job.on_signal, (signal.SIGTERM, None)).start()
    assert job.run() == (0 if clock == "the job's own" else J.EXIT_STOPPED)
    got = lab.state("script")
    assert got["state"] == ("failed" if clock == "the job's own" else "stopped") and got["why"].endswith("the cap came")


def test_a_step_that_makes_a_big_file_hands_it_over_only_when_all_went_well(lab):
    keep = {"{scratch}/small.bps": "big-small.bps"}
    lab.step("bad", ["make", "{scratch}/small.bps"], ["fail"], keep={"{scratch}/small.bps": "bad.bps"}, whole=True)
    lab.step("good", ["make", "{scratch}/small.bps"], ["check"], keep=keep, whole=True)
    assert lab.job().run() == 0
    assert (lab.dir / "after-big-small.bps").read_text() == "small" and not (lab.dir / "after-bad.bps").exists()
    assert not (lab.dir / "work" / "steps" / "good" / "scratch").exists()


def test_a_whole_step_starts_over_and_one_that_never_ends_is_given_up(lab):
    lab.step("whole", ["one"], ["two"], whole=True)
    (lab.dir / "after-whole--0.txt").write_text("half of an earlier try")
    (lab.dir / "after-whole.json").write_text(json.dumps({"state": "started", "tries": 1}))       # the machine's memory ran out, say
    assert lab.job().run() == 0 and (lab.dir / "after-whole--0.txt").read_text() == "one\n"
    (lab.dir / "after-whole.json").write_text(json.dumps({"state": "started", "tries": 2}))
    assert lab.job().run() == 0 and "started 2 times" in lab.state("whole")["why"]


def test_memory_that_isnt_free_ends_the_step(lab, monkeypatch):
    lab.step("br6", ["never"], gb=113.6)
    monkeypatch.setattr(J, "free_memory", lambda: 100e9)
    assert lab.job().run() == 0 and "113.6 GB" in lab.state("br6")["why"]


@pytest.mark.parametrize("seed", ["1317861", "1,317,870", "1317880", "1_316_850"])
def test_sealed_people_and_seeds_are_refused_however_they_are_written(lab, seed):
    lab.step("folk", ["yes"])
    s = lab.step("sealed", ["play", "--seed", seed], on="no", **{"why off": "off, and refused all the same"})
    assert lab.job().run() == 2 and lab.calls() == []
    s["runs"][0]["cmd"][-1] = "1317860"
    assert lab.job().run() == 0


@pytest.mark.parametrize("change, why", [
    ({"on": "maybe"}, "on is yes"), ({"on": "no"}, "why off"), ({"runs": []}, "commands"), ({"minutes": 5}, "limit"), ({"needs": ["bag"]}, "nobody named"), ({"more": 1}, "more"),
    ({"runs": [{"to": "x", "cmd": ["{agent:nobody}"]}]}, "agent:nobody"), ({"runs": [{"to": "x", "cmd": ["{program:rm}"]}]}, "program:rm"), ({"needs": []}, "doesn't need"),
    ({"runs": [{"to": "a--b", "cmd": ["x"]}]}, "its own"), ({"runs": [{"to": "x", "cmd": ["lbr6", "--settings", "wide-H"]}]}, "wide-h"), ({"keep": {"/etc/passwd": "x"}}, "keep"),
])
def test_a_config_that_cant_run_is_refused_before_anything_starts(lab, change, why):
    s = lab.step("one", ["{agent:big}"])
    S.check_config(lab.cfg)
    s.update(change)
    with pytest.raises(J.Refused, match=why):
        S.check_config(lab.cfg)


def test_another_config_on_a_started_run_is_refused(lab):
    lab.step("one", ["yes"])
    assert lab.job().run() == 0
    lab.step("two", ["never"])
    assert lab.job().run() == 2


# --- what only a plain script of the repo needs (docs/research/runs/lab_machine/) ---

SCRIPT = """#!/bin/bash
set -eu
cd "$OUT"
for s in "$@"; do case $s in
  build) mkdir -p target; echo built >> target/tool; echo built >> built.log;;
  rows) [ -s target/tool ]; for i in 1 2 3; do [ -s rows/$i ] || { mkdir -p rows; echo "$i $(cat "$FILE")" > rows/$i; }; done; rm -f notes.txt;;
  notes) echo mine > notes.txt; echo no > rows/x.log; echo half > rows/y.part;;
  around) echo "$HOME"; command -v python3; cat "$(cd "$(dirname "$0")/.." && pwd)/engine/Cargo.lock"; ls "$CARDS";;
  break) echo "why it broke" >&2; exit 4;;
esac; done
"""


@pytest.fixture
def scripts(lab):
    """The lab with a script of the repo, all steps in one folder."""
    engine, repo = lab.tmp / "engine", lab.tmp / "bundle"
    (repo / "docs").mkdir(parents=True)
    engine.mkdir()
    (engine / "Cargo.lock").write_text("the engine\n")
    (repo / "docs" / "play.sh").write_text(SCRIPT)
    lab.cfg.update(engine={"path": str(engine)}, cargo={"path": str(lab.bins / "cargo"), "env": {}}, repo={"dir": str(repo), "files": {"docs/play.sh": sha(SCRIPT)}})

    def step(name, *words, **more):
        return lab.step(name, **{"build": [], "shares": "all", "only": ["rows/*", "*.txt", "!*.log"], "runs": [
            {"to": f"said-{name}.txt", "cmd": ["bash", "{repo}/docs/play.sh", *words], "env": {"OUT": "{out}", "FILE": "{names}/big.bps", "CARDS": "{names}/big.cards"}}], **more})
    lab.script = step
    return lab


def there(lab):
    return sorted(x[len("after-all--"):] for x in os.listdir(lab.dir) if x.startswith("after-all--"))


def test_steps_of_one_script_share_a_folder_and_only_what_is_named_is_kept(scripts):
    scripts.script("build", "build")
    scripts.script("rows", "rows", "notes")
    scripts.script("around", "around")
    assert scripts.job().run() == 0
    assert there(scripts) == ["notes.txt", "rows--1", "rows--2", "rows--3", "said-around.txt", "said-build.txt", "said-rows.txt"]
    assert (scripts.dir / "after-all--rows--2").read_text() == "2 big\n"       # the file under its plain name
    home, python, engine, cards = (scripts.dir / "after-all--said-around.txt").read_text().splitlines()
    assert home == str(scripts.dir / "work") and os.path.dirname(python) == os.path.dirname(sys.executable) and (engine, cards) == ("the engine", "river.abs")


def test_nothing_goes_on_after_a_step_that_stops_the_job(scripts):
    scripts.script("one", "rows", build=[], stops=True)         # there is no program yet, so it fails
    scripts.script("two", "build")
    scripts.step("off", ["never"], on="no", **{"why off": "nobody has written it"})
    assert scripts.job().run() == 0
    assert [scripts.state(n)["state"] for n in ("one", "two", "off")] == ["failed", "left out", "off"] and scripts.state("two")["why"] == "nothing goes on without one"
    other = scripts.cfg["steps"]
    shutil.rmtree(scripts.dir)
    scripts.dir.mkdir()
    (scripts.dir / "big.bps").write_text("big")
    other[0]["stops"] = False
    assert scripts.job().run() == 0 and scripts.state("two")["state"] == "done"


def test_a_step_that_stops_the_job_and_has_no_time_left_does_so_too(scripts):
    scripts.script("one", "build", minutes=50, limit=60, stops=True)
    scripts.script("two", "build")
    assert scripts.job(stop_at=time.time() + 49 * 60).run() == 0
    assert [scripts.state(n)["state"] for n in ("one", "two")] == ["no time", "left out"]
    assert scripts.job(stop_at=time.time() + 51 * 60).run() == 0        # a machine with more time plays both
    assert [scripts.state(n)["state"] for n in ("one", "two")] == ["done", "done"]


def test_a_failed_step_leaves_its_last_words(scripts):
    scripts.script("one", "build", "break")
    assert scripts.job().run() == 0 and "exit 4: why it broke" in scripts.state("one")["why"]
    assert "why it broke" in (scripts.dir / "after-one-last-words.txt").read_text()


def test_a_build_is_made_again_on_a_new_machine_but_only_if_something_still_needs_it(scripts):
    scripts.script("build", "build", **{"each machine": True})
    scripts.script("rows", "rows")
    scripts.script("last", "notes")
    built = lambda: (scripts.dir / "work" / "steps" / "all" / "out" / "built.log").read_text().split()
    assert scripts.job().run() == 0 and built() == ["built"]
    os.remove(scripts.dir / "after-rows.json")
    os.remove(scripts.dir / "after-all--rows--2")
    assert scripts.job().run() == 0 and built() == ["built"]        # the same disk
    os.remove(scripts.dir / "after-rows.json")
    os.remove(scripts.dir / "after-all--said-rows.txt")
    (scripts.dir / "after-all--rows--1").write_text("1 from the machine before\n")
    shutil.rmtree(scripts.dir / "work")
    assert scripts.job().run() == 0 and built() == ["built"] and scripts.state("rows")["state"] == "done"
    assert (scripts.dir / "after-all--rows--1").read_text() == "1 from the machine before\n"
    shutil.rmtree(scripts.dir / "work")
    assert scripts.job().run() == 0 and not (scripts.dir / "work" / "steps").exists()       # all is played: nothing is built


def test_a_file_that_the_script_took_away_stays_away(scripts):
    scripts.script("one", "build", "rows", "notes")
    scripts.script("two", "rows")       # it takes the notes away
    scripts.script("three", "build")
    assert scripts.job().run() == 0 and not (scripts.dir / "work" / "steps" / "all" / "out" / "notes.txt").exists()


def test_another_script_than_the_launched_one_is_refused(scripts):
    scripts.script("one", "build")
    (scripts.tmp / "bundle" / "docs" / "play.sh").write_text(SCRIPT + "echo more\n")
    assert scripts.job().run() == 2 and "play.sh: not the launch commit's" in (scripts.tmp / "err").read_text()


@pytest.mark.parametrize("change, why", [({"shares": "one"}, "shares"), ({"shares": "a--b"}, "shares"), ({"whole": True}, "shares")])
def test_a_shared_folder_needs_a_name_of_its_own(scripts, change, why):
    s = scripts.script("one", "build")
    S.check_config(scripts.cfg)
    s.update(change)
    with pytest.raises(J.Refused, match=why):
        S.check_config(scripts.cfg)
    del scripts.cfg["repo"], s["shares"]
    s.pop("whole", None)
    with pytest.raises(J.Refused, match="without scripts"):
        S.check_config(scripts.cfg)


def test_as_a_program_with_a_real_signal(lab):
    lab.step("one", ["yes"])
    lab.step("two", ["sleep", "20"])
    path = lab.tmp / "config.json"
    path.write_text(json.dumps(lab.cfg))
    cmd = [sys.executable, "-m", "tools.exam.steps", "--config", str(path), "--checkpoint-dir", str(lab.dir), "--bins", str(lab.bins), "--tick", "0.01"]
    p = subprocess.Popen(cmd, cwd=J.ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    for _ in range(1000):
        if any(x.startswith("sleep") for x in lab.calls()):
            break
        time.sleep(0.01)
    p.send_signal(signal.SIGTERM)
    out, err = p.communicate(timeout=20)
    assert p.returncode == J.EXIT_STOPPED, err
    assert lab.state("one")["state"] == "done" and lab.state("two")["state"] == "stopped"

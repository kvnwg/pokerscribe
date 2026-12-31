"""A second told exam right behind the first one (docs/research/runs/exam/told/PLAN.md, "A second exam behind it"): EXAM=safe has settings, rows, a folder, headlines and a start text of its own, waits until the
first one has ended on a machine, and leaves it and its rows alone. What the first exam does is tested in test_told.py."""
import hashlib
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import time

import pytest

from tools.exam.tests import test_told as T
from tools.exam.tests.test_told import clean, raw          # noqa: F401 (fixtures)

X, K, ROOT, J = T.X, T.K, T.ROOT, "docs/research/runs/exam/told"
NEXT = {"words": T.X.B.TODAY + "&agree=on&shared=off", "parts": ["the first one"]}
SAFE = {"words": T.X.B.TODAY + "&agree=on", "told": False, "parts": ["the second one"]}


@pytest.fixture
def two_exams(raw):
    """Both settings: the first exam's bot is chosen, and then the second one's."""
    first = X.choose(T.with_typed(raw, next=NEXT, safe=SAFE), ["next"], T.HAD)
    return first, X.choose(X.second(first, "safe"), ["safe"], T.HAD)


def test_the_second_exams_settings(two_exams):
    first, safe = two_exams
    open_ = X.second(first, "safe")
    assert open_["open"] == ["who sits"] and open_["words"] is None and "who sits" not in open_ and open_["somebody who fakes weakness"] is None
    assert X.second({**first, "somebody who fakes weakness": T.OWNER}, "safe")["somebody who fakes weakness"] is None      # what the owner said about the one says nothing about the other
    assert safe["who sits"] == ["safe"] and safe["judging"] == first["judging"] and {k: safe[k] for k in ("hands", "limits", "noise", "seconds", "files")} == {k: first[k] for k in ("hands", "limits", "noise", "seconds", "files")}
    assert len(safe["tries before"]) == len(first["tries before"]) + 1 and "`next`" in safe["tries before"][-1]
    assert K.made_by(X.chosen(first))["settings"] != K.made_by(X.chosen(safe))["settings"]
    text = T.page(T.small(X.chosen(safe)), T.WIN)
    assert text.startswith("# The told exam of safe: passes") and "`next` in the told exam right before this one" in text
    with pytest.raises(SystemExit, match="first choose who sits in the first exam"):
        X.second(open_, "safe")


def test_nothing_of_one_is_the_others(two_exams, monkeypatch, tmp_path):
    first, safe = map(X.chosen, two_exams)
    monkeypatch.setenv("W", str(tmp_path))
    names = lambda: (os.path.basename(X.settings_at()), os.path.basename(K.rows_at()), os.path.basename(K.of_exam("rows")), K.of_exam("rows-practice"), X.Others(first, 1, []).path)
    one = names()
    monkeypatch.setenv("EXAM", "safe")
    other = names()
    assert one == ("settings.json", "rows", "rows", "rows-practice", f"{J}/rows") and other == ("settings-safe.json", "rows-safe", "rows-safe", "rows-practice-safe", f"{J}/rows-safe")
    # Whoever looks for the braver exam's rows finds them, whichever exam asks.
    monkeypatch.setattr(X, "_braver_exam", lambda: os.environ.get("EXAM"))
    assert X.braver_exam() is None and os.environ["EXAM"] == "safe"


def test_the_second_start_text(two_exams, monkeypatch):
    first, safe = map(X.chosen, two_exams)
    names = [f"claude/m-{i}" for i in range(1, 19)]
    before = X.start_text(first, "c" * 40, names)
    monkeypatch.setenv("EXAM", "safe")
    text = X.start_text(safe, "d" * 40, names)
    assert not re.search(r"\{[A-Z]+\}", text) and "\u2014" not in text
    assert f"git show {'d' * 40}:{J}/second.sh | EXAM=safe COMMIT={'d' * 40} MACHINE=NUMBER/18 BRANCHES=\"{' '.join(names)}\" bash" in text and "git checkout -q" not in text
    assert "~/told-exam-safe/B/" in text and "~/braver-exam/B/" not in text and "TOLD EXAM, safe: MACHINE NUMBER OF 18: ALL ITS ROWS ARE THERE" in text and "rows-safe/" in text
    assert "EXAM=" not in before and "safe" not in before and "told-exam-safe" not in before


def test_what_is_missing_is_said_with_the_exams_name(two_exams, monkeypatch, tmp_path):
    safe = X.chosen(two_exams[1])
    said = {}
    for exam in ("", "safe"):
        monkeypatch.setenv("EXAM", exam) if exam else monkeypatch.delenv("EXAM", raising=False)
        monkeypatch.setattr(X, "load", lambda cfg: {})
        said[exam] = [x for x in X.missing(K, safe, str(tmp_path)).splitlines() if "SHARE=" in x]
    assert said[""] and all(x.startswith("SHARE=") for x in said[""]) and said["safe"] == ["EXAM=safe " + x for x in said[""]]


@pytest.mark.parametrize("name", ["practice", "Safe", "a/b", "a b"])
def test_a_name_that_mixes_something_up_is_refused(name, tmp_path):
    env = {**os.environ, "EXAM": name, "W": str(tmp_path)}
    for call in ([sys.executable, f"{J}/told.py", "plan"], ["bash", f"{J}/free.sh", "look"], ["bash", f"{J}/second.sh"]):
        out = subprocess.run(call, cwd=ROOT, env=env, capture_output=True, text=True)
        assert out.returncode and "EXAM=safe" in out.stdout + out.stderr


# --- two pretended machines, from the first exam to the second by themselves --------------------------------

FORKS = """#!/usr/bin/env python3
import json, os, sys, time
get = lambda k: sys.argv[sys.argv.index(k) + 1]
began, first = time.time(), int(get("--first"))
time.sleep(float(os.environ.get("SLOW", 0)))
for n in range(first, first + int(get("--count"))):
    arm = {"chips": 0.0, "ways": [0.0, 0.0, 0.0], "forks": 0, "odd": 0, "thinking": 0.0, "pricing": 0.0}
    print(json.dumps({"number": n, "hands": int(get("--hands")), "seconds": 0.1, "arms": [arm] * len(get("--arms").split(",")), "each": []}))
with open(os.path.join(os.environ["HOME"], "calls"), "a") as f:
    f.write(json.dumps([os.environ.get("EXAM", ""), began, time.time()]) + "\\n")
"""


class Night:
    """A repository with both exams' commits, and machines with a home, a clone and a branch each. All files are small stand-ins with their own sums."""

    def __init__(self, at, exams):
        self.at, self.there = at, str(at / "there")
        self.git("init", "-q", "--bare", self.there)
        self.git("-C", self.there, "config", "uploadpack.allowAnySHA1InWant", "true")
        for x in ("cards", "bots"):
            os.makedirs(at / x)
        one = at / "one"
        self.git("init", "-q", str(one))
        for x in (f"{J}/told.py", f"{J}/free.sh", f"{J}/second.sh", f"{J}/START.md", f"{J}/START_SECOND.md", "docs/research/runs/exam/braver/braver.py", "docs/research/runs/exam/thinker/kit/kit.py",
                  "docs/research/runs/exam/thinker/rented/play.py", "tools/exam/make_config.py", "app/play/bots.py", "docs/research/runs/exam/thinker/FROZEN_FIVE.md"):
            os.makedirs(os.path.dirname(one / x), exist_ok=True)
            shutil.copy(os.path.join(ROOT, x), one / x)
        for x in ("engine/x", ".gitignore"):
            os.makedirs(os.path.dirname(one / x), exist_ok=True)
            (one / x).write_text("__pycache__/\n")
        first, safe = (self.stand_ins(x) for x in exams)
        X.B.write(first, str(one / J / "settings.json"))
        self.commits = [self.commit(one, "the first exam")]
        X.B.write(safe, str(one / J / "settings-safe.json"))
        with open(one / J / "told.py", "a") as f:       # the kit went on in between: the second exam plays from another one
            f.write("# a later kit\n")
        self.commits.append(self.commit(one, "the second exam"))
        self.git("-C", str(one), "push", "-q", self.there, "HEAD:refs/heads/main")
        (at / "bin/examples").mkdir(parents=True)
        (at / "bin/examples/forks").write_text(FORKS)
        (at / "bin/examples/forks").chmod(0o755)

    @staticmethod
    def git(*what):
        return subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@t", *what], check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, at, text):
        self.git("-C", str(at), "add", "-Af")
        self.git("-C", str(at), "commit", "-qm", text)
        return self.git("-C", str(at), "rev-parse", "HEAD")

    def stand_ins(self, cfg):
        cfg = {**cfg, "files": {k: dict(v) for k, v in cfg["files"].items()}, "cards": {k: v if k == "about" else {**v, "sha256": dict(v["sha256"])} for k, v in cfg["cards"].items()}}
        made = lambda text: hashlib.sha256(text.encode()).hexdigest()
        for name, f in cfg["files"].items():
            f["sha256"] = made(name)
        for name, c in cfg["cards"].items():
            if name != "about":
                c["sha256"] = {x: made(name + x) for x in c["sha256"]}
        return cfg

    def machine(self, i, cfg):
        home = self.at / f"home{i}"
        for name, f in cfg["files"].items():
            at = f["at"].replace("{W}", "~/thinker-exam").replace("~", str(home))
            os.makedirs(os.path.dirname(at), exist_ok=True)
            with open(at, "w") as g:
                g.write(name)
            if os.path.dirname(at).endswith("/B"):
                os.makedirs(os.path.join(os.path.dirname(at), "buckets-200"), exist_ok=True)
        for name, c in cfg["cards"].items():
            for x in c["sha256"] if name != "about" else ():
                os.makedirs(home / "thinker-exam/cards" / name, exist_ok=True)
                (home / "thinker-exam/cards" / name / x).write_text(name + x)
        (home / ".gitconfig").write_text("[user]\nname = t\nemail = t@t\n")
        self.git("clone", "-q", self.there, str(self.at / f"clone{i}"))
        return home

    def say(self, i, line, **more):
        """A line on machine i, as somebody types it there."""
        env = {k: v for k, v in os.environ.items() if k not in ("EXAM", "W", "SETTINGS")}
        env.update(HOME=str(self.at / f"home{i}"), PRACTICE="1", SMALL="2", BIN=str(self.at / "bin"), AGAIN="1", EVERY="4", STALE="30", T="1", PYTHONDONTWRITEBYTECODE="1", **more)
        out = subprocess.run(["bash", "-c", line], cwd=self.at / f"clone{i}", env=env, capture_output=True, text=True, timeout=60)
        return out.stdout + out.stderr

    def first(self, i, n=2):
        c, b = self.commits[0], " ".join(f"m{j}" for j in range(1, n + 1))
        return f'git fetch -q origin {c} && git checkout -q --detach {c} && COMMIT={c} MACHINE={i}/{n} BRANCHES="{b}" bash {J}/free.sh'

    def second(self, i, n=2):
        c, b = self.commits[1], " ".join(f"m{j}" for j in range(1, n + 1))
        return f'git fetch -q --no-write-fetch-head origin {c} && git show {c}:{J}/second.sh | EXAM=safe COMMIT={c} MACHINE={i}/{n} BRANCHES="{b}" bash'

    def steps(self, i, exam=""):
        at = self.at / f"home{i}/told-exam{exam and '-' + exam}/steps.txt"
        return at.read_text() if at.exists() else ""

    def until(self, said, seconds=150):
        end = time.time() + seconds
        while not said():
            assert time.time() < end, "\n".join(f"{i} {x}: {self.steps(i, x)[-900:]}" for i in (1, 2) for x in ("", "safe"))
            time.sleep(0.3)

    def kill(self):
        for path in self.at.glob("home*/told-exam*/pid"):
            subprocess.run(["bash", "-c", f"kill -- -$(cat {path})"], capture_output=True)


@pytest.fixture
def night(two_exams, tmp_path):
    made = Night(tmp_path, two_exams)
    for i in (1, 2):
        made.machine(i, X.chosen(made.stand_ins(two_exams[0])))
    yield made
    made.kill()


needs_git = pytest.mark.skipif(shutil.which("git") is None or not os.path.isdir("/proc/self"), reason="the machines run Linux")


@needs_git
def test_two_machines_go_from_the_first_exam_to_the_second_by_themselves(night):
    # Machine 2's branch holds older work that has nothing to do with the exam.
    Night.git("-C", str(night.at / "clone2"), "push", "-q", "origin", f"{night.commits[0]}:refs/heads/m2")
    for i in (1, 2):
        assert "started from" in night.say(i, night.first(i), SLOW="0.15")
    kit = lambda i: Night.git("-C", str(night.at / f"clone{i}"), "rev-parse", f"HEAD:{J}/told.py", "HEAD:engine")
    before = {i: kit(i) for i in (1, 2)}
    for i in (1, 2):
        said = night.say(i, night.second(i))        # given early
        assert "it waits until the first exam has ended here" in said, said
        assert "It runs already." in night.say(i, night.second(i))
        assert "It waits for the first exam" in night.say(i, f"EXAM=safe bash ~/told-exam-safe/tree/{J}/free.sh look") and "It runs." in night.say(i, f"bash {J}/free.sh look")
        assert kit(i) == before[i]                  # the first one's checkout is as it was
    night.until(lambda: all("ALL IS PUSHED" in night.steps(i, "safe") for i in (1, 2)))
    for i in (1, 2):
        assert "ALL IS PUSHED" in night.steps(i) and "DIED" not in night.steps(i, "safe") and "STOPPED" not in night.steps(i, "safe") and kit(i) == before[i]
        calls = [json.loads(x) for x in open(night.at / f"home{i}/calls")]
        assert {x for x, *_ in calls} == {"", "safe"} and max(end for x, _, end in calls if not x) < min(began for x, began, _ in calls if x)       # never both at once
        # The branch holds both, each in its own folder, and the first one's as they were at its last headline.
        log = Night.git("-C", night.there, "log", "--format=%H %s", f"m{i}").splitlines()
        assert any(f"TOLD EXAM, PRACTICE, MACHINE {i} OF 2: ALL ITS ROWS ARE THERE" in x for x in log) and any(f"TOLD EXAM, safe: PRACTICE, MACHINE {i} OF 2: ALL ITS ROWS ARE THERE" in x for x in log)
        last = next(x.split()[0] for x in log if re.search(rf"TOLD EXAM, PRACTICE, MACHINE {i} OF 2: (NOTHING|THROUGH)", x))
        assert Night.git("-C", night.there, "rev-parse", f"m{i}:{J}/rows-practice") == Night.git("-C", night.there, "rev-parse", f"{last}:{J}/rows-practice")
        assert Night.git("-C", night.there, "ls-tree", "--name-only", f"m{i}:{J}/rows-practice-safe")
    # The manager's side: each exam is collected by the program of its own commit, and nothing is missing or mixed.
    seen = {}
    for exam, c in zip(("", "safe"), night.commits):
        env = f"EXAM={exam} " if exam else ""
        said = night.say(1, f"git fetch -q origin main && git checkout -q -f --detach {c} && {env}python3 {J}/told.py collect m1 m2")
        assert "nothing is missing" in said and "NO ROWS" not in said, said
        folder = night.at / f"clone1/{J}/rows-practice{exam and '-' + exam}"
        seen[exam] = {h for f in sorted(folder.glob("*.tar.xz")) for h in subprocess.run(["bash", "-c", f"tar -xJOf {f} --wildcards '*.json'"], capture_output=True, text=True, check=True).stdout.splitlines()}
        page = night.say(1, f"{env}python3 {J}/told.py read")
        assert re.findall(r"^# The told exam of (\w+):", page, re.M) == [exam or "next"], page[:500]
    of = {x: {(json.loads(h)["settings"], json.loads(h)["commit"]) for h in heads} for x, heads in seen.items()}
    assert len(of[""]) == len(of["safe"]) == 1 and not {s for s, _ in of[""]} & {s for s, _ in of["safe"]} and [c for x in of.values() for _, c in x] == night.commits


@needs_git
def test_a_first_exam_that_died_is_waited_for_and_then_left(night):
    night.say(1, night.first(1), SLOW="0.3")
    night.say(1, night.second(1), GRACE="8")
    night.until(lambda: (night.at / "home1/calls").exists())
    subprocess.run(["bash", "-c", f"kill -9 -- -$(cat {night.at}/home1/told-exam/pid)"], check=True)
    night.until(lambda: "THE FIRST EXAM STOPPED HERE" in night.steps(1, "safe"), 20)
    assert "started from" in night.say(1, night.first(1), SLOW="0.3")       # somebody brings it back: the second one goes on waiting
    time.sleep(11)
    assert "started from" not in night.steps(1, "safe")
    subprocess.run(["bash", "-c", f"kill -9 -- -$(cat {night.at}/home1/told-exam/pid)"], check=True)
    night.until(lambda: "started from" in night.steps(1, "safe"), 40)       # and now nobody does
    # Killed itself, the same line goes on, and nothing that was played is played again.
    night.until(lambda: len(list((night.at / "home1/told-exam-safe/practice-safe").glob("*.jsonl"))) > 3, 40)
    subprocess.run(["bash", "-c", f"kill -9 -- -$(cat {night.at}/home1/told-exam-safe/pid)"], check=True)
    time.sleep(0.5)
    had = {f.name: f.stat().st_mtime_ns for f in (night.at / "home1/told-exam-safe/practice-safe").glob("*.jsonl")}
    assert "started from" in night.say(1, night.second(1)), night.steps(1, "safe")
    night.until(lambda: "ITS SHARE IS DONE" in night.steps(1, "safe"), 90)
    now = {f.name: f.stat().st_mtime_ns for f in (night.at / "home1/told-exam-safe/practice-safe").glob("*.jsonl")}
    assert had.items() <= now.items() and len(now) > len(had)

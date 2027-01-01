"""Three pretended machines for the next exam's kit (docs/research/runs/exam/kit/), for test_next_kit.py and by hand: a bare repository on this disk, a checkout and a home for each machine, made-up files and the
made-up engine fake_forks.py. What runs is the kit itself: play.sh, kit.py, collector.py and tools/exam's looks."""
import hashlib
import json
import os
import shutil
import signal
import stat
import subprocess
import sys
import time

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../.."))
KIT = "docs/research/runs/exam/kit"
TAKEN = [".gitignore", "engine/.gitignore", "tools/__init__.py", "tools/exam/__init__.py", "tools/exam/looks.py", "tools/exam/sizing.py", "tools/exam/bars.py", "app/play/bots.py"]
WORDS = "deals=2 margin=0.7 lean=0.5 lean-on=near lean-streets=turn+river lean-when=shut"


def sh(*what, **more):
    out = subprocess.run([str(x) for x in what], capture_output=True, text=True, **more)
    assert out.returncode == 0, f"{what}: {out.stdout[-500:]} {out.stderr[-1500:]}"
    return out.stdout.strip()


def files(home, but=()):
    """A machine's own copies of the made-up files, in the places that the kit's settings name."""
    with open(os.path.join(ROOT, KIT, "settings.json"), encoding="utf-8") as f:
        said = json.load(f)["files"]
    for name, f in said.items():
        at = f["at"].replace("~", home).replace("{W}", os.path.join(home, "thinker-exam"))         # an exam before this one left the outside bot there
        if name not in but:
            os.makedirs(os.path.dirname(at), exist_ok=True)
            with open(at, "w") as g:
                g.write(f"the file {name}")


def settings(**change):
    """The kit's own settings with a candidate, small tables, and the sha256s of the made-up files."""
    with open(os.path.join(ROOT, KIT, "settings.json"), encoding="utf-8") as f:
        said = json.load(f)
    said["cards"] = {k: {"build": ["--buckets", "2"], "sha256": {}} for k in said["cards"]}
    made = {name: {**f, "sha256": hashlib.sha256(f"the file {name}".encode()).hexdigest(), **({"cards": "k200"} if "cards" in f else {})} for name, f in said["files"].items()}
    said.update(files=made, exam="lab", open=["ready-to-go"], tried=None, hours=1000, judging={"deals": 1, "players": [2, 3]})
    said["first"]["sessions"] = {"strong": 8, "weak": 8, "fcpa6": 16, "wide-t": 4}
    said["candidate"] = {"name": "the lab's candidate", "strong": "next", "weak": "B", "words": WORDS, "reads": "small-folds"}
    said["leads"] = {"strong": 40.0, "formula": 40.0, "amateur": 40.0, "learned": 40.0}
    small = {"mixed": 4, "plain": 4, "dice": 4, "ruler": 4, "ruler chips": 4, "shown": 4, "chips": 8, "again": 4, "fcpa6": 8, "wide-t": 4}
    for case in ("a", "b", "both"):
        said["by case"][case]["sessions"].update({k: v for k, v in small.items() if k in said["by case"][case]["sessions"]})
        for k in said["by case"][case]["noise"]:
            said["by case"][case]["noise"][k] = 0.2
    said["noise"].update({k: 0.2 for k in ("fcpa6", "wide-t")})
    said["sessions"].update(small)
    for k, v in change.items():
        said[k] = {**said[k], **v} if isinstance(v, dict) and isinstance(said.get(k), dict) else v
    return said


def write(path, x):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        json.dump(x, f)


_made = {}


def closed(folder, change):
    """The kit's programs as they lie here, committed or not, in a repository of their own, with settings that the kit itself has tried and closed there, and their commit, as on the day. Made once for the same ``change``."""
    if (key := json.dumps(change, sort_keys=True)) in _made:
        return _made[key]
    seed, home, env = os.path.join(folder, "seed"), os.path.join(folder, "home"), {**ENV, "HOME": os.path.join(folder, "home"), "KIT_W": os.path.join(folder, "home", "w"), "BIN": os.path.join(folder, "bin"), "PAUSE": "1"}
    tracked = subprocess.run(["git", "-C", ROOT, "ls-files", "-co", "--exclude-standard", "docs/research/runs/exam", "engine/crates/search/src", "engine/crates/council/src", "engine/crates/exam/src", "engine/crates/blueprint/src"], capture_output=True, text=True).stdout.split("\n")
    for x in TAKEN + [x for x in tracked if x.startswith("engine/") or x.startswith("docs/") and x.count("/") < 8 and x.endswith((".py", ".sh", ".json", ".md")) and os.path.getsize(os.path.join(ROOT, x)) < 200_000]:
        os.makedirs(os.path.dirname(to := os.path.join(seed, x)), exist_ok=True)
        shutil.copy(os.path.join(ROOT, x), to)
    sh("git", "init", "-q", "-b", "main", seed)
    sh("git", "-C", seed, "add", "-A")
    sh("git", "-C", seed, "commit", "-q", "-m", "lab", env=env)
    write(os.path.join(seed, KIT, "settings.json"), settings(**change))
    files(home)
    programs(env["BIN"], {})
    said = [sh(sys.executable, "-B", os.path.join(seed, KIT, "kit.py"), what, env=env) for what in ("try", "ready-to-go")]
    sh("git", "-C", seed, "commit", "-q", "-a", "-m", "ready", env=env)
    _made[key] = folder, sh("git", "-C", seed, "rev-parse", "HEAD"), said
    return _made[key]


def programs(folder, fake):
    """The made-up engine, what it answers, and a cargo that builds nothing else."""
    for name in ("examples/forks", "abstraction-build"):
        os.makedirs(os.path.dirname(at := os.path.join(folder, name)), exist_ok=True)
        with open(os.path.join(ROOT, "tools/exam/tests/fake_forks.py"), encoding="utf-8") as f, open(at, "w") as g:
            g.write(f"#!{sys.executable} -B\n" + f.read())
        os.chmod(at, os.stat(at).st_mode | stat.S_IXUSR)
    with open(at := os.path.join(folder, "cargo"), "w") as g:
        g.write(f"#!/bin/bash\nmkdir -p target/release && cp -r {folder}/. target/release/\n")
    os.chmod(at, os.stat(at).st_mode | stat.S_IXUSR)
    write(os.path.join(folder, "fake.json"), {"leads": {}, "noise": {}, "seconds": {}, "sleep": 0.1, "judging": ["2", "3"], **fake})


ENV = {**{k: v for k, v in os.environ.items() if k not in ("PRACTICE", "SMALL", "SETTINGS", "W", "KIT_W", "BIN", "BRANCH", "BRANCHES", "MACHINE", "COMMIT", "REMOTE", "WHERE", "EXAM", "N", "T")},
       "GIT_AUTHOR_NAME": "lab", "GIT_AUTHOR_EMAIL": "lab@lab", "GIT_COMMITTER_NAME": "lab", "GIT_COMMITTER_EMAIL": "lab@lab", "GIT_CONFIG_GLOBAL": "/dev/null"}
WORDS_OF_THE_LINE = {"PRACTICE": "1", "PAUSE": "0.3", "EVERY": "3", "LATE": "90", "DEAD": "90", "PATIENCE": "5"}
QUICKLY = {"LATE": "4", "DEAD": "12"}          # where a machine dies, the others notice it soon


class Lab:
    """``folder``: this exam's own. ``base``: where closed settings are kept for all. ``machines``: how many. ``fake``: what the made-up engine answers. ``without``: {machine: files that it doesn't have}. ``counted``: not the
    practice, but everything as on the night, the build too. ``env``: other words of the line. ``change``: of the settings."""

    def __init__(self, folder, base, machines=3, fake=None, without=None, counted=False, env=None, **change):
        self.folder, self.n, self.without = str(folder), machines, without or {}
        self.branches = [f"claude/lab-{j}" for j in range(1, machines + 1)]
        made, self.at, (_, self.closed) = closed(str(base), change)
        self.env, self.rows = {**ENV, **WORDS_OF_THE_LINE, **(env or {}), "BIN": os.path.join(self.folder, "bin"), "BRANCHES": " ".join(self.branches)}, f"{KIT}/rows/lab" + "-try" * (not counted)
        programs(self.env["BIN"], fake or {})
        if counted:
            self.env = {**{k: v for k, v in self.env.items() if k not in ("PRACTICE", "BIN")}, "PATH": self.env["BIN"] + ":" + self.env["PATH"]}
        self.bare = os.path.join(self.folder, "bare.git")
        sh("git", "clone", "-q", "--bare", os.path.join(made, "seed"), self.bare)
        for k in ("uploadpack.allowFilter", "uploadpack.allowAnySHA1InWant"):
            sh("git", "-C", self.bare, "config", k, "true")

    def home(self, j):
        return os.path.join(self.folder, f"home-{j}")

    def machine(self, j):
        return {**self.env, "HOME": self.home(j), "KIT_W": os.path.join(self.home(j), "w"), "MACHINE": f"{j}/{self.n}", "BRANCH": self.branches[j - 1], "COMMIT": self.at, "REMOTE": "origin"}

    def checkout(self, j):
        """Machine j's own: a home with its files, and a checkout of the exam's commit."""
        tree = os.path.join(self.folder, f"tree-{j}")
        if not os.path.isdir(tree):
            sh("git", "clone", "-q", f"file://{self.bare}", tree)
            sh("git", "-C", tree, "checkout", "-q", "--detach", self.at)
        if not os.path.isdir(self.home(j)):
            files(self.home(j), self.without.get(j, ()))
        return tree

    def play(self, j, what=None, **more):
        """play.sh on machine j."""
        return subprocess.run(["bash", os.path.join(self.checkout(j), KIT, "play.sh"), *([what] if what else [])], capture_output=True, text=True, env={**self.machine(j), **more}).stdout

    def steps(self, j):
        with open(os.path.join(self.home(j), "w", "steps.txt"), encoding="utf-8") as f:
            return f.read()

    def dies(self, j):
        """The machine is gone in the middle of whatever it does, and everything that lay on it."""
        with open(os.path.join(self.home(j), "w", "pid")) as f:
            os.killpg(int(f.read()), signal.SIGKILL)
        time.sleep(0.5)
        shutil.rmtree(self.home(j), ignore_errors=True)
        shutil.rmtree(os.path.join(self.folder, f"tree-{j}"), ignore_errors=True)

    def file(self, j, name, first=False):
        """A file of machine j's branch, or nothing. ``first``: of the practice."""
        return self.git("show", f"refs/heads/{self.branches[j - 1]}:{self.rows}{'-first' * first}/{name}")

    def git(self, *what, **env):
        return subprocess.run(["git", "-C", self.bare, *what], capture_output=True, text=True, env={**ENV, **env}).stdout

    def heads(self, j):
        return self.git("log", "--format=%s", f"{self.at}..refs/heads/{self.branches[j - 1]}").splitlines()

    def branch(self, name, files):
        """A branch with these files and nothing else."""
        index = {"GIT_INDEX_FILE": os.path.join(self.folder, "index-of-the-list")}
        for path, text in files.items():
            blob = subprocess.run(["git", "-C", self.bare, "hash-object", "-w", "--stdin"], input=text, capture_output=True, text=True, check=True).stdout.strip()
            self.git("update-index", "--add", "--cacheinfo", f"100644,{blob},{path}", **index)
        self.git("update-ref", f"refs/heads/{name}", self.git("commit-tree", self.git("write-tree", **index).strip(), "-m", name).strip())

    def queue(self, j, its_list):
        """The machines' queue on machine j, working off this list."""
        tree = self.checkout(j)
        sh("git", "-C", tree, "fetch", "-q", "origin", its_list)
        self.git("update-ref", f"refs/heads/{self.branches[j - 1]}", self.at)            # a machine's own branch is there before its first job
        with open(at := os.path.join(self.folder, f"queue-{j}.sh"), "w") as f:
            f.write(sh("git", "-C", tree, "show", "FETCH_HEAD:docs/research/runs/queue/queue.sh") + "\n")
        env = {k: v for k, v in self.machine(j).items() if k not in ("KIT_W", "COMMIT", "BRANCHES", "EVERY")}
        sh("bash", at, cwd=tree, env={**env, "MACHINE": str(j), "LIST": its_list, "PAUSE": "0.5"})

    def kit(self, j, *what, **more):
        return subprocess.run([sys.executable, "-B", os.path.join(self.folder, f"tree-{j}", KIT, "kit.py"), *what], capture_output=True, text=True, env={**self.machine(j), **more})

    def state(self, first=False):
        """The newest word of any collector."""
        said = [json.loads(x) for j in range(1, self.n + 1) if (x := self.file(j, "state.json", first))]
        return max(said, key=lambda x: x["stage"], default=None)

    def until(self, what, seconds=240):
        end = time.time() + seconds
        while time.time() < end:
            if x := what():
                return x
            time.sleep(0.3)
        raise AssertionError("it takes too long: " + "\n".join(f"{j}: {self.play(j, 'look')}" for j in range(1, self.n + 1) if os.path.isdir(os.path.join(self.folder, f"tree-{j}"))))

    def over(self, machines=None, seconds=240):
        self.until(lambda: all("ALL ITS ROWS ARE THERE" in self.play(j, "look") for j in machines or range(1, self.n + 1)), seconds)

    def last(self, j=1):
        return self.kit(j, "last", *self.branches, KIT_W=os.path.join(self.folder, "reading"))

    def end(self):
        for j in range(1, self.n + 1):
            for at in ("queue", "w", "exam-kit/lab"):
                try:
                    with open(os.path.join(self.home(j), at, "pid")) as f:
                        os.killpg(int(f.read()), signal.SIGKILL)
                except (OSError, ValueError):
                    pass

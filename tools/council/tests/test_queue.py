"""The queue (docs/research/runs/queue): a free machine takes its next job by itself. Played in a little repository of its own."""

import os
import subprocess
import tarfile
import time
from pathlib import Path

QUEUE = Path(__file__).resolve().parents[3] / "docs/research/runs/queue"
AT = "docs/research/runs/queue"

KIT = """#!/bin/bash
# A kit: starts detached, and `look` says how it stands, if it is told of which set.
[ "${WHERE:-}" = "bot=1,2 small=3" ] || { echo "NOT STARTED: WHERE=..."; exit 1; }
if [ "${1:-}" = look ]; then if [ -e "$HOME/kit.over" ]; then echo "over: ALL ITS ROWS ARE THERE, 2 blocks"; echo "IT DOESN'T RUN."; else echo "It runs."; fi; exit 0; fi
[ "$MACHINE" = 3/17 ] && [ "$WHERE" = "bot=1,2 small=3" ] && [ "$COMMIT" = "$(git rev-parse HEAD)" ] && [ "$BRANCH" = mine ] && [ -z "${W:-}" ] || exit 1
echo started >> "$HOME/kit.starts"; (sleep 2; touch "$HOME/kit.over") > /dev/null 2>&1 &
"""


def git(at, *words):
    done = subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@y", "-C", str(at), *words], check=True, capture_output=True, text=True)
    return done.stdout.strip()


def put(repo, files, words):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", words)
    return git(repo, "rev-parse", "HEAD")


def wait(until, seconds=60):
    for _ in range(seconds * 5):
        if until():
            return True
        time.sleep(0.2)
    return False


def test_a_machine_does_its_jobs_one_after_the_other(tmp_path):
    home, remote, repo, lists = tmp_path / "home", tmp_path / "remote.git", tmp_path / "repo", tmp_path / "lists"
    home.mkdir()
    subprocess.run(["git", "init", "-q", "--bare", "-b", "main", str(remote)], check=True)
    subprocess.run(["git", "init", "-q", "-b", "main", str(repo)], check=True)
    old = put(repo, {"job.sh": 'echo "old $1 on $N" > "$OUT/said.txt"\n', "kit.sh": KIT}, "old")
    new = put(repo, {"job.sh": 'echo "new $1 on $N" > "$OUT/said.txt"; echo more >> job.sh; echo x > added; git add added\n'}, "new")
    git(repo, "remote", "add", "origin", str(remote))
    git(repo, "push", "-q", "origin", "main", "main:mine")
    jobs = "\n".join([
        "# a remark | 3 | and no job",
        f"first | 3 | {old} | job.sh one",
        f"not-mine | 4 13 | {old} | job.sh two",
        f"bad | 2 3 | {old} | @bad",
        f"second | all | {new} | job.sh three",
        f"again | 3 | {new} | job.sh four",
        f"kit | all | {old} | MACHINE={{N}}/17 WHERE=bot=1,2~~small=3 COMMIT={{COMMIT}} kit kit.sh",
        f"once | 3 | {old} | @once",
    ]) + "\n"
    subprocess.run(["git", "clone", "-q", str(remote), str(lists)], check=True)
    git(lists, "checkout", "-q", "-b", "list")
    once = 'echo x >> "$HOME/once"; [ "$(wc -l < "$HOME/once")" = 2 ] && echo good > "$OUT/said.txt"\n'
    put(lists, {f"{AT}/jobs.txt": jobs, f"{AT}/jobs/bad.sh": "echo it broke >&2; exit 1\n", f"{AT}/jobs/once.sh": once}, "the list")
    git(lists, "push", "-q", "origin", "list")

    env = dict(os.environ, HOME=str(home), MACHINE="3", BRANCH="mine", LIST="list", PAUSE="1", AFTER=f"test -e {home}/go")
    for who in ("AUTHOR", "COMMITTER"):
        env.update({f"GIT_{who}_NAME": "x", f"GIT_{who}_EMAIL": "x@y"})
    at = home / "queue"

    def say(*words):
        return subprocess.run(["bash", str(QUEUE / "queue.sh"), *words], cwd=repo, env=env, capture_output=True, text=True, timeout=60).stdout

    assert "started" in say()
    try:
        assert wait(lambda: "it waits for" in (at / "steps.txt").read_text())
        assert "It runs." in say("look") and "It runs already." in say()
        assert not list((at / "done").iterdir())
        (home / "go").touch()
        assert wait(lambda: "nothing to do" in (at / "steps.txt").read_text()), (at / "steps.txt").read_text()
        assert sorted(x.name for x in (at / "done").iterdir()) == ["again", "first", "kit", "once", "second"]
        assert (home / "kit.starts").read_text() == "started\n"
        order = [x.split()[1] for x in (at / "steps.txt").read_text().splitlines() if x.endswith(" begins")]
        assert order == ["first", "bad", "second", "again", "kit", "once", "bad", "once"]

        # It stops, and goes on where it was: with the next list, and to its end.
        assert "stopped on purpose" in say("stop") and "IT DOESN'T RUN" in say("look")
        put(lists, {f"{AT}/jobs.txt": jobs + f"last | 3 | {old} | job.sh five\nEND\n"}, "one more, and the end")
        git(lists, "push", "-q", "origin", "list")
        assert "started" in say()
        assert wait(lambda: (at / "ended").exists()), (at / "steps.txt").read_text()
        assert "THE QUEUE HAS ENDED." in say("look")
    finally:
        say("stop")

    git(repo, "fetch", "-q", "origin")
    said = git(repo, "log", "--format=%s", "origin/mine").splitlines()
    assert said[0] == "QUEUE, MACHINE 3: ALL ITS JOBS ARE DONE" and said[1] == "QUEUE, MACHINE 3: last IS THERE"
    assert any(x.startswith("QUEUE, MACHINE 3: bad FAILED TWICE: it broke") for x in said)
    assert sum(x.startswith("QUEUE, MACHINE 3: IT BEGINS, ") for x in said) == 2
    assert git(repo, "show", "origin/mine:job.sh") == git(repo, "show", f"{new}:job.sh")      # what the branch held stays
    for name, text in {"first": "old one on 3", "second": "new three on 3", "again": "new four on 3", "once": "good", "last": "old five on 3"}.items():
        pack = tmp_path / f"{name}.tar.xz"
        pack.write_bytes(subprocess.run(["git", "-C", str(repo), "show", f"origin/mine:{AT}/rows/{name}-3.tar.xz"], check=True, capture_output=True).stdout)
        with tarfile.open(pack) as rows:
            assert rows.extractfile("./said.txt").read().decode().strip() == text
    assert not git(repo, "status", "--porcelain")      # nothing of it touches the machine's own checkout

"""A page before the flop goes to the other machines as a locked copy (docs/research/runs/queue/jobs/page.sh): only with the owner's yes, without a key that is sent, and without saying what the store is called."""

import hashlib
import os
import subprocess
from pathlib import Path

JOB = Path(__file__).resolve().parents[3] / "docs/research/runs/queue/jobs/page.sh"
YES = "THE OWNER'S YES, 1 January 2027: the page before the flop may lie in the private store as a locked copy.\n"

# Stand-ins for the store's own two programs, called in the same way
LOCK = """set -eu
FILE=$1 NAME=$2 CLONE=$3; mkdir -p "$CLONE/held"; echo "secret-store: $KEY" >&2
PASS=$KEY openssl enc -aes-256-ctr -pbkdf2 -nosalt -pass env:PASS < "$FILE" > "$CLONE/held/$NAME"
"""
UNLOCK = """set -eu
NAME=$1 OUT=$2 FROM=${3:-secret/store}
FROM=${3:-secret/store}
echo "secret-store: $KEY" >&2; PASS=$KEY openssl enc -d -aes-256-ctr -pbkdf2 -nosalt -pass env:PASS < "$FROM/held/$NAME" > "$OUT"
"""


def git(at, *words):
    subprocess.run(["git", "-c", "user.name=x", "-c", "user.email=x@y", "-C", str(at), *words], check=True, capture_output=True)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def test_a_page_travels_locked_and_only_with_the_owners_yes(tmp_path):
    store, tree, ours, page = tmp_path / "store", tmp_path / "tree", b"our own file" * 99, b"a page" * 77
    store.mkdir()
    (store / "lock.sh").write_text(LOCK)
    git(store, "init", "-q", "-b", "main")
    git(store, "add", "-A")
    git(store, "commit", "-q", "-m", "the store")
    (tree / "docs/research/runs/book").mkdir(parents=True)
    homes = {}
    for who, file in (("maker", ours), ("other", ours), ("stranger", b"another file")):
        homes[who] = tmp_path / who
        (homes[who] / "bots/five").mkdir(parents=True)
        (homes[who] / "out").mkdir()
        (homes[who] / "bots/five/strategy.bps").write_bytes(file)
        (homes[who] / "unlock.sh").write_text(UNLOCK)
    (homes["maker"] / "queue/book").mkdir(parents=True)
    (homes["maker"] / "queue/book/lean75.book").write_bytes(page)

    def job(who, *words, file=ours):
        env = {**os.environ, "HOME": str(homes[who]), "OUT": str(homes[who] / "out"), "STORE": str(store), "OUR_SHA": sha(file)}
        done = subprocess.run(["bash", str(JOB), *words], cwd=tree, env=env, capture_output=True, text=True)
        said = done.stdout + done.stderr + "".join(p.read_text() for p in (homes[who] / "out").iterdir())
        assert "secret" not in said and str(store) not in said, said      # neither the key nor the store's name
        return done.returncode, done.stdout

    asked = tree / "docs/research/runs/book/STORED.md"
    for text in (None, "The owner is asked.\n", YES.replace("THE OWNER'S YES", "NO YES")):
        if text:
            asked.write_text(text)
        for words in (("lock", "lean75"), ("fetch", "lean75", sha(page))):
            code, said = job("maker", *words)
            assert code == 1 and "HASN'T SAID YES" in said
    assert not (store / "held").exists()

    asked.write_text("# What is stored\n\n" + YES)
    assert job("maker", "lock", "nothing")[0] == 1
    code, said = job("maker", "lock", "lean75")
    assert code == 0 and sha(page) in said, said
    held = (store / "held/page-lean75").read_bytes()
    assert held != page and len(held) == len(page)
    code, said = job("other", "fetch", "lean75", sha(page))
    assert code == 0 and (homes["other"] / "queue/book/lean75.book").read_bytes() == page, said
    assert "here already" in job("other", "fetch", "lean75", sha(page))[1]
    (homes["other"] / "queue/book/lean75.book").unlink()
    assert job("other", "fetch", "lean75", sha(b"another page"))[0] == 1
    assert not (homes["other"] / "queue/book/lean75.book").exists()
    assert job("stranger", "fetch", "lean75", sha(page))[0] == 1                                          # without our file no key
    assert job("stranger", "fetch", "lean75", sha(page), file=b"another file")[0] == 1                    # and with another one the wrong key
    assert not (homes["stranger"] / "queue/book/lean75.book").exists()

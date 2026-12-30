"""The kit's own command on small lab files and practice seeds, two candidates: the same sessions in one call, cut otherwise, and with other threads.

    KIT=~/braver L=~/lab MEND=mend.patch python3 docs/research/runs/exam/braver/check/cuts.py formula-1,small-1,alone-small-1,fcpa6 8      (KIT with its engine built; L and MEND: lab.sh makes them)"""
import os, sys, json, subprocess, time
os.environ["PRACTICE"] = "1"; L, MEND = (os.path.abspath(os.path.expanduser(os.environ[x])) for x in ("L", "MEND"))
import made; os.environ["PRACTICE"] = "1"; B, K = made.B, made.K
at = {"five": ("B.bps", "k10"), "big-tree": ("B.bps", "k10"), "small": ("S.bps", "k10s"), "second": ("S.bps", "k10s"), "bot": ("S.bps", "k10s"), "patch": (None, None)}
files = {n: {"at": f"{L}/{f}" if f else MEND, "sha256": "0"*64, **({"cards": f"{L}/{c}"} if c else {}), "how": ""} for n, (f, c) in at.items()}
c = K.chosen({**made.raw, "session": 20, "files": files, "cards": {}})
def go(part, first, count, threads):
    t = time.time(); p = subprocess.run(K.command(c, K.parts(c)[part], first, count, c["practice"], made.R + "/engine/target/release/examples/forks", threads), capture_output=True, text=True)
    if p.returncode: print(part, "FAILED", p.stderr[-300:]); return {}
    return {r["number"]: json.dumps(K.told(r)) for r in map(json.loads, p.stdout.splitlines())}, time.time() - t
for part in sys.argv[1].split(","):
    n = int(sys.argv[2]); (a, ta), (b, tb), (d, _) = go(part, 0, n, 4), go(part, n // 2, n - n // 2, 3), go(part, n - 1, 1, 1)
    moves = [json.loads(x)[2][0]["forks"] for x in a.values()]
    print(part, f"{ta:.0f} s,", "arms", len(json.loads(a[0])[2]), "| cut in half, 3 threads:", all(a[k] == b[k] for k in b), "| one alone, 1 thread:", all(a[k] == d[k] for k in d), "| moves that differ", sum(moves), flush=True)

"""The free check before the exam is paid for: the frozen settings at the exam's tables, on small files, $0::

    python3 docs/research/runs/exam/council/free_check.py EXAM BEST STRONG[,STRONG...] SESSIONS

EXAM: the built program (engine/target/release/exam). BEST and STRONG: FILE:CARDS, a strategy file and its card tables. BEST stands for today's
best, under the council. Each STRONG is one strong file: the council sits among five of it, then it sits among five councils. Then the three
weak kinds. A thread a core, one line a table. It says STOP if the council loses more than the exam's limits even with two errors in its
favour. It can only stop a launch, never adopt anything. Tuning seed 1,316,648. The settings come from settings.json, like the exam's."""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.exam import make_config as MC  # noqa: E402
from tools.exam import read as R  # noqa: E402

SEED = 1316648


def tables(best: str, strong: list, options: str) -> list:
    """What is played: (its name, the table, its two arms, whether more is worse, the exam's limit)."""
    def file(x: str) -> str:
        path, _, cards = x.rpartition(":")
        return f"{path}?tables={cards}&read={MC.READ}&map=1"
    arms, limits = [f"council:{file(best)}&{options}", f"blueprint:{file(best)}"], R.KINDS["file"]
    out = [(f"among five of {os.path.basename(x.rpartition(':')[0])}", f"strong:blueprint:{file(x)}", arms, False, limits["strong"]) for x in strong]
    out += [(f"five of it and one {os.path.basename(x.rpartition(':')[0])}, which wins more", f"lone:blueprint:{file(x)}", arms, True, limits["strong"])
            for x in strong]
    return out + [(k, k, arms, False, limits["weak"]) for k in R.WEAK]


def said(name: str, f: R.Fig, worse: bool, limit: float) -> str:
    bad = (-f.mean if worse else f.mean) + 2 * f.se < limit
    return f"{name}: {R.show(f)} (limit {-limit if worse else limit:+.2f}){'  STOP' if bad else ''}"


def main(argv: list) -> int:
    exam, best, strong, sessions = argv
    stop = False
    for i, (name, table, arms, worse, limit) in enumerate(tables(best, strong.split(","), MC.council_settings()["options"])):
        got = subprocess.run([exam, "play", "--seed", str(SEED), "--stream", str(i), "--table", table, "--arms", ",".join(arms),
                              "--sessions", sessions], capture_output=True, text=True, check=True)
        line = {**json.loads(got.stdout.strip().splitlines()[-1]), "names": arms}
        words = said(name, R.minus(line, *arms), worse, limit)
        stop |= words.endswith("STOP")
        print(words, flush=True)
    print("STOP: don't launch. The owner hears it first." if stop else "Nothing here stops the launch.")
    return int(stop)


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    raise SystemExit(main(sys.argv[1:]))

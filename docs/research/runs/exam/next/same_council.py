"""Does another build of the engine still play the frozen council's very hands? ($0)::

    python3 docs/research/runs/exam/next/same_council.py CONFIG DIR OLD_EXAM
    python3 docs/research/runs/exam/next/same_council.py play CONFIG DIR EXAM   # only the council's tables of CONFIG, played by EXAM into DIR

CONFIG and DIR are a finished small whole run (dry_run.py): its council's tables were played by the code to be launched. If the engine has changed since that run, ``play`` plays them
with the new build, in a folder with the run's files; the rest of the run isn't needed for this. OLD_EXAM is ``exam`` as built from the commit
that the council was frozen in. It plays the same tables again: the file with the council, that file alone and the other two in the same seat, at the weak kinds, among
five strong ones, and the other way round. Every session of every seat must be the same to the last digit. If so, the mark of the new code (``prepare.py code``) may go into
settings.json as ``council's code``. The outside bot's tables are left out: the old build reads that file by another road."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.exam import job as J  # noqa: E402
from tools.exam import read as R  # noqa: E402


def tables(config: str, folder: str, exam: str):
    """Each of the council's tables, and what ``exam`` says when it plays it."""
    with open(config, encoding="utf-8") as f:
        text = f.read()
    cfg = json.loads(text)
    job = J.Job(cfg, folder, text=text, bins="/")
    for x in J.plays(cfg):
        if x["group"] == "council" and x["table"] != "bot":
            yield cfg, job, x, subprocess.run([os.path.abspath(exam), *(str(a) for a in job.table(x, job.threads)[1:])], check=True, capture_output=True, text=True).stdout


def play(config: str, folder: str, exam: str) -> int:
    for _, job, x, out in tables(config, folder, exam):
        job.played(J.result_name(x), x, out)
        print(f"{J.result_name(x)}: {json.loads(out)['seconds']:.0f} s", flush=True)
    return 0


def main(config: str, folder: str, old: str) -> int:
    got, bad = R.load(folder), 0
    for cfg, job, x, out in tables(config, folder, old):
        then, now = got[J.result_name(x)], json.loads(out)
        same = all(then[k] == now[k] for k in ("arms", "minus", "kept", "hands", "illegal"))
        new, plain = (x["arms"].index(n) for n in (R.row_config(cfg, "big-tree-council")["agent"], "big-tree"))
        moved = sum(a != b for a, b in zip(now["kept"][new], now["kept"][plain]))
        bad += not same
        print(f"test {x['test']}, {x['part']} {x['table']}: {x['sessions']} sessions, {'the same to the last digit' if same else 'NOT THE SAME'}. "
              f"In {moved} of them the council played otherwise than the file alone", flush=True)
    return bad


if __name__ == "__main__":
    if len(sys.argv) == 5 and sys.argv[1] == "play":
        raise SystemExit(play(*sys.argv[2:]))
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))

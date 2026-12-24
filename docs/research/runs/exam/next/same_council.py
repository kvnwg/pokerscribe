"""Does another build of the engine still play the frozen council's very hands? ($0)::

    python3 docs/research/runs/exam/next/same_council.py CONFIG DIR OLD_EXAM

CONFIG and DIR are a finished small whole run (dry_run.py): its council's tables were played by the code to be launched. OLD_EXAM is ``exam`` as built from the commit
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


def main(config: str, folder: str, old: str) -> int:
    with open(config, encoding="utf-8") as f:
        text = f.read()
    cfg, got = json.loads(text), R.load(folder)
    job, bad = J.Job(cfg, folder, text=text, bins="/"), 0
    for x in J.plays(cfg):
        if x["group"] != "council" or x["table"] == "bot":
            continue
        then = got[J.result_name(x)]
        now = json.loads(subprocess.run([os.path.abspath(old), *(str(a) for a in job.table(x, job.threads)[1:])], check=True, capture_output=True, text=True).stdout)
        same = all(then[k] == now[k] for k in ("arms", "minus", "kept", "hands", "illegal"))
        new, plain = (x["arms"].index(n) for n in (R.row_config(cfg, "big-tree-council")["agent"], "big-tree"))
        moved = sum(a != b for a, b in zip(now["kept"][new], now["kept"][plain]))
        bad += not same
        print(f"test {x['test']}, {x['part']} {x['table']}: {x['sessions']} sessions, {'the same to the last digit' if same else 'NOT THE SAME'}. "
              f"In {moved} of them the council played otherwise than the file alone", flush=True)
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))

"""Does this code still play the very hands of the two councils? ($0)::

    python3 docs/research/runs/exam/fourth/same_councils.py CONFIG DIR EXAM AGENT

CONFIG and DIR are a finished small whole run (dry_run.py): its councils' tables were played by the code to be launched. EXAM is ``exam`` as built from the commit that AGENT was frozen in:
``big-tree-council`` (97198bb2) or ``new-council`` (its page, ``frozen in``). It plays AGENT alone in the seat, at the same tables on the same cards. Every session must be the same to the last
digit. Only if that holds for both may the mark of the code (``prepare.py code``) go into settings.json as ``council's code``. The outside bot's tables are left out: an old
build may read that file by another road."""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, *[".."] * 5)))

from tools.exam import job as J  # noqa: E402
from tools.exam import read as R  # noqa: E402


def main(config: str, folder: str, exam: str, agent: str) -> int:
    with open(config, encoding="utf-8") as f:
        text = f.read()
    cfg, got, bad = json.loads(text), R.load(folder), 0
    job = J.Job(cfg, folder, text=text, bins="/")
    for x in J.plays(cfg):
        if x["group"] != "council" or x["table"] == "bot":
            continue
        alone = {**x, "arms": [agent, "big-tree"]}
        now = json.loads(subprocess.run([os.path.abspath(exam), *(str(a) for a in job.table(alone, job.threads)[1:])], check=True, capture_output=True, text=True).stdout)
        then, seat = got[J.result_name(x)], x["arms"].index(agent)
        same = then["kept"][seat] == now["kept"][0] and then["arms"][seat] == now["arms"][0]
        moved = sum(a != b for a, b in zip(*now["kept"]))
        bad += not same
        print(f"test {x['test']}, {x['part']} {x['table']}: {x['sessions']} sessions, {'the same to the last digit' if same else 'NOT THE SAME'}. "
              f"In {moved} of them the council played otherwise than the file alone", flush=True)
    return bad


if __name__ == "__main__":
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))

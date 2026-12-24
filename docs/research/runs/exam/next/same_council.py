"""Does another build of the engine still play the frozen council's very hands? ($0)::

    python3 docs/research/runs/exam/next/same_council.py FILES OLD_EXAM NEW_EXAM [SESSIONS]

FILES is dry_run.py's folder (``mwi.bps`` for the new file, ``mid.bps`` for R4, ``k10``). OLD_EXAM is ``exam`` as built from the commit that the council was frozen
in, NEW_EXAM from the code to be launched. Both play the council's kind of table: the bigger tree's lab file with the council, that file alone, and the other two
files in the same seat, at the three weak kinds, among five of another file, and that file alone among five of the council. Every session of every seat must be the same to the last digit. If so,
the mark of the new code (``prepare.py code``) may go into settings.json as ``council's code``. A tuning seed only."""
import importlib.util
import json
import os
import subprocess
import sys
import tempfile
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("next_dry_run", os.path.join(HERE, "dry_run.py"))
D = importlib.util.module_from_spec(_spec)      # type: ignore[arg-type]
_spec.loader.exec_module(D)                     # type: ignore[union-attr]
SEED = D.SEED + 3


def tables(folder: str, sessions: int) -> list:
    made = {**D.SESSIONS, "big-tree-council": {"strong": sessions, "weak": sessions, "turned": max(1, sessions // 4), "bot": 1}}
    with mock.patch.dict(D.SESSIONS, made):
        cfg = D.config(folder)
    cfg["seeds"]["test"] = [SEED, SEED]
    job = D.J.Job(cfg, folder, text="", bins="/")
    return [(x["part"], x["table"], x["sessions"], [str(a) for a in job.table(x, 4)[1:]]) for x in D.J.plays(cfg)
            if x["group"] == "council" and x["test"] == 1 and x["table"] in ("mid", *D.R.WEAK)]


def main(folder: str, old: str, new: str, sessions: str = "200") -> int:
    bad = 0
    for part, table, n, words in tables(os.path.abspath(folder), int(sessions)):
        a, b = (json.loads(subprocess.run([os.path.abspath(p), *words], check=True, capture_output=True, text=True, cwd=tempfile.gettempdir()).stdout) for p in (old, new))
        same = all(a[k] == b[k] for k in ("arms", "minus", "kept", "hands", "illegal"))
        moved = sum(x != y for x, y in zip(a["kept"][0], a["kept"][1]))
        bad += not same
        print(f"{part} {table}: {n} sessions, {'the same to the last digit' if same else 'NOT THE SAME'}. In {moved} of them the council played otherwise than the file alone. "
              f"{a['seconds']:.0f} and {b['seconds']:.0f} s", flush=True)
    return bad


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        raise SystemExit(__doc__)
    raise SystemExit(main(*sys.argv[1:]))

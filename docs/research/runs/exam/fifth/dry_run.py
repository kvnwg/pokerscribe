"""The fifth exam, small and whole, on a free container ($0)::

    python3 docs/research/runs/exam/fifth/dry_run.py file FILES OUT.json NEW [ENGINE]        # writes its config: NEW alone and with today's council
    python3 docs/research/runs/exam/fifth/dry_run.py job B-SMALL --config OUT.json ...       # tools.exam.job with the rest of the words, on the outside bot's small file
    python3 docs/research/runs/exam/fifth/dry_run.py page OUT.json DIR                       # the page and the answer, from the job's results

It is the fourth exam's small run (../fourth/dry_run.py) with this folder's pages. FILES is the same folder. ``mwi2.bps``, made as the real `five` was (its tree, but
ten card groups), stands in for `five`. NEW is another file there, and ``NEW:FOLDER`` one that has card tables of its own in that folder: a small file of the long practice with
the finer cards, say. So the results say nothing about any full-size file. Tuning seeds that were used before, only.

``job``: the outside bot's file has 28 GB, more than a free container's disk. Its small copy (docs/research/runs/outside_bot/SMALL.md) gives the same answer everywhere, so it
lies in its place, with its own checksum. The download itself ran at every exam since the second and isn't tested here."""
import importlib.util
import os
import sys

_spec = importlib.util.spec_from_file_location("exam_fifth_prepare", os.path.join(os.path.dirname(os.path.abspath(__file__)), "prepare.py"))
prepare = importlib.util.module_from_spec(_spec)    # type: ignore[arg-type]
_spec.loader.exec_module(prepare)                   # type: ignore[union-attr]

J, MC = prepare.J, prepare.MC
small = prepare.load("exam_fifth_small", "..", "fourth", "dry_run.py")      # a copy of its own
SMALL_B = "5f436fba238fcd84893b41e909980fb197d62d8677d02884c137bac1eea61b03"
small.MC, small.prepare, small.ON = MC, prepare, "mwi2.bps"
small.SESSIONS = {MC.BEST: small.SESSIONS["big-tree"], MC.NEW: small.SESSIONS[MC.NEW]}
page = small.page


def config(folder: str, newer: str, engine: str = "") -> dict:
    cfg = small.config(folder, engine, newer, council=False)
    cfg["about"] = "The fifth exam, small."
    return cfg


def job(b_small: str, *words: str) -> int:
    """The exam's job. Only the pinned file of the outside bot changes: its name, size and checksum are the small copy's, and it lies there already."""
    pin = J.PINNED["weights"]
    pin.update(file=os.path.basename(b_small), bytes=os.path.getsize(b_small), sha256=SMALL_B, parts=[])
    at = os.path.join(words[words.index("--checkpoint-dir") + 1], "work", "outside-file")
    os.makedirs(at, exist_ok=True)
    if not os.path.exists(os.path.join(at, pin["file"])):
        os.link(b_small, os.path.join(at, pin["file"]))
    return J.main(list(words))


if __name__ == "__main__":
    what, *a = sys.argv[1:] or [""]
    if what == "file" and len(a) in (3, 4):
        made = config(a[0], *a[2:])
        J.check_config(made)
        with open(a[1], "w", encoding="utf-8") as f:
            prepare.json.dump(made, f, indent=1)
    elif what == "job" and "--checkpoint-dir" in a:
        raise SystemExit(job(*a))
    elif what == "page" and len(a) == 2:
        print(page(*a))
    else:
        raise SystemExit(__doc__)

"""The first real exam's config with small files in place of the real ones (PLAN.md, "The dry run")::

    python3 docs/research/runs/exam/first/dry_run.py LAB CHECKPOINTS OUT

LAB: a folder of the exam's small whole run (engine/crates/exam/README.md, "On a free container"): ``files/`` and ``run/``.
The files, card tables and the known reading change, and every size gets small. Paths, rows, agents, the outside bot and
both seatings stay as in the launch's config. Tuning seeds only. It puts the files into CHECKPOINTS."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, ROOT)

from tools.exam import job as J  # noqa: E402
from tools.exam import make_config as MC  # noqa: E402
from tools.s1b_b.job import sha256_of  # noqa: E402

STAND_INS = {"r-plus": "files/one.bps", "r4": "files/two.bps", "l4096": "out/limps-90.bps", "second": "files/wide.bps"}
SMALL = {"strong": 40, "weak": 40, "turned": 40, "old": 10, "outside": 20}


def main(lab: str, checkpoints: str, out: str) -> None:
    def at(*x: str) -> str:
        return os.path.join(lab, *x)

    MC.KEPT = at("run", "exam-prepared.json")
    cfg = MC.first(os.path.join(HERE, "second-made-up.json"))
    with open(at("lab.json"), encoding="utf-8") as f:
        old = json.load(f)
    for name, path in STAND_INS.items():
        x = cfg["files"][name]
        x.pop("record", None)
        x.update(bytes=os.path.getsize(at(path)), sha256=sha256_of(at(path)))
        os.link(at(path), os.path.join(checkpoints, x["file"]))
    for name in ("stranger", "small"):
        os.link(at("run", f"exam-{name}.bps"), os.path.join(checkpoints, f"exam-{name}.bps"))
        cfg["trained"][name] = {**old["trained"][name], **MC.kept()[name]}
    for cards, folder in (("k200", "k10"), ("second", "k200")):
        cfg["cards"][cards]["files"] = {f: sha256_of(at("files", folder, f)) for f in J.ABS}
    for r in cfg["rows"].values():
        r["sessions"] = {k: min(n, SMALL[k]) for k, n in r["sessions"].items()}
    cfg["rows"]["big-pot"]["sessions"]["strong"] = 4
    cfg["known"] = {**old["known"], "agent": "r4", "fixed": "r-plus"}
    cfg.update(name="first-dry", seeds={"test": [1316626, 1316627], "attack": 1316628}, attack={"fcpa6": 1000, "wide-t": 40},
               br6={"iterations": 200000, "linear": "10000,100000", "value_hands": 100000}, b0={"sessions": 40},
               at_once=2, outside={"servers": 1, "threads": 4, "part": 10})
    J.check_config(cfg)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=1)


if __name__ == "__main__":
    main(*sys.argv[1:])

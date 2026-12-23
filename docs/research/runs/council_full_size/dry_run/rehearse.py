"""The dry run: the whole job, for real, at tiny sizes on small lab files ($0)::

    python3 docs/research/runs/council_full_size/dry_run/rehearse.py LAB OUT CARGO BLUEPRINT

BLUEPRINT is the engine's program, which tools/cloud builds on the machine. LAB holds k10/ (card tables), base.bps and second.bps, both made with ``programs/vec`` on those
tables. The job builds x24, the trainer and the card builder from this checkout, as on the rented
machine, builds the stranger's card tables (8 groups), trains it, makes the likeliest-move file,
plays all 23 tables in both halves and writes the reading. Nothing it prints is a result."""
import copy
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 5))
sys.path.insert(0, ROOT)


def tiny(cfg: dict, lab: str, cargo: str) -> dict:
    """The launch config with the paths, the files and the sizes of the dry run, and its seeds."""
    from tools.council import job as J
    from tools.s1b_b.job import sha256_of
    c, lab = copy.deepcopy(cfg), os.path.abspath(lab)
    c["about"] = "A dry run. Never read."
    c["engine"]["path"] = os.path.join(ROOT, "engine")
    c["programs"]["dir"] = os.path.join(ROOT, J.AUDIT)
    c["cards"] = {"dir": os.path.join(lab, "k10"), "files": {
        x: sha256_of(os.path.join(lab, "k10", x)) for x in ("flop.abs", "turn.abs", "river.abs")}}
    for k, name in (("base", "base.bps"), ("route_l", "second.bps")):
        p = os.path.join(lab, name)
        c["files"][k] = {"file": name, "bytes": os.path.getsize(p), "sha256": sha256_of(p)}
    c["cargo"] = {"path": cargo, "env": {}}
    c["stranger"].update(groups=8, cards_seed=2, seconds=20, threads=4)
    c.update(blocks=2, threads=2, min_hands=20,
             seeds={"p": [1316983, 1316985], "q": [1316987, 1316989]})
    for t in c["tables"].values():
        t["seconds"] = 6
        t["session"] = 100 if t["session"] == 3000 else 10
        if t.get("bait"):
            t["bait"] = 5
    return c


def main() -> int:
    from tools.council import make_config as MC
    lab, out, cargo = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    d = os.path.join(out, "D")
    os.makedirs(d, exist_ok=True)
    cfg = os.path.join(out, "tiny.json")
    with open(cfg, "w") as f:
        json.dump(tiny(MC.make(), lab, cargo), f, indent=1)
    for name in ("base.bps", "second.bps"):         # tools/cloud's REUSE_ARTIFACTS
        if not os.path.exists(os.path.join(d, name)):
            os.link(os.path.join(os.path.abspath(lab), name), os.path.join(d, name))
    blueprint = os.path.abspath(sys.argv[4])
    return subprocess.call([sys.executable, "-m", "tools.council.job", "--config", cfg,
                            "--checkpoint-dir", d], cwd=ROOT, env=dict(os.environ, PSCLOUD_ENGINE_BIN=blueprint))


if __name__ == "__main__":
    sys.exit(main())

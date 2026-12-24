"""The dry run: the whole job, for real, at a small size ($0)::

    python3 docs/research/runs/outside_bot/full_size/dry_run/rehearse.py LAB OUT CARGO OUTSIDE_MATCH [DEALS]

LAB holds k10/ (card tables), base.bps and second.bps, made with the audit's fast trainer on those tables.
They stand in for our two files. OUTSIDE_MATCH is our program, which tools/cloud builds on the machine.
The outside bot is the real one: its source, its packages and its 28.3 GB file are downloaded, checked,
built and locked up as on the rented machine. Needs Linux, root and 40 GB of disk. Nothing it prints is a
result."""
import json
import os
import subprocess
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *[".."] * 6))
sys.path.insert(0, ROOT)


def small(cfg: dict, lab: str, cargo: str, deals: int) -> dict:
    """The launch's config with the paths, files, sizes and seeds of the dry run."""
    from tools.s1b_b.job import sha256_of
    lab, c = os.path.abspath(lab), json.loads(json.dumps(cfg))
    c["about"] = "A dry run. Never read."
    c["engine"]["path"] = os.path.join(ROOT, "engine")
    c["cards"] = {"dir": os.path.join(lab, "k10"), "files": {
        x: sha256_of(os.path.join(lab, "k10", x)) for x in ("flop.abs", "turn.abs", "river.abs")}}
    for f, name in zip(c["files"].values(), ("base.bps", "second.bps")):
        p = os.path.join(lab, name)
        f.update(file=name, bytes=os.path.getsize(p), sha256=sha256_of(p), label=f"{name}, a lab file")
    c["cargo"] = {"path": cargo, "env": {}}
    c.update(tests=[{"ours-alone": 1316918, "theirs-alone": 1316919}, {"ours-alone": 1316920, "theirs-alone": 1316921}],
             deals=deals, part_deals=deals // 4, arrangements=[[1, 4], [2, 2], [4, 1], [2, 3]],
             speed={"seed": 1316922, "deals": 2000})
    return c


def main() -> int:
    from tools.outside_bot import make_config as MC
    lab, out, cargo, match = sys.argv[1:5]
    d = os.path.join(out, "D")
    os.makedirs(d, exist_ok=True)
    config = os.path.join(out, "small.json")
    with open(config, "w") as f:
        json.dump(small(MC.launch(), lab, cargo, int((sys.argv[5:] or [8000])[0])), f, indent=1)
    for name in ("base.bps", "second.bps"):         # tools/cloud's REUSE_ARTIFACTS
        if not os.path.exists(os.path.join(d, name)):
            os.link(os.path.join(os.path.abspath(lab), name), os.path.join(d, name))
    return subprocess.call([sys.executable, "-m", "tools.outside_bot.job", "--config", config, "--checkpoint-dir", d],
                           cwd=ROOT, env=dict(os.environ, PSCLOUD_ENGINE_BIN=os.path.abspath(match)))


if __name__ == "__main__":
    sys.exit(main())

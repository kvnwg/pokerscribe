"""LAUNCH.md's small steps for the searcher check's two runs: ``sources`` (both configs were made
from this checkout), ``settings`` (the two runs' tools/cloud files, with the judged run's account
lines), ``table DIR`` (the stop between the runs: the leaf build's records, checked) and ``result
DIR`` (the frozen reader's figures and outcome, short). Standard library only."""
import json
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
CONFIG = os.path.join(HERE, "searcher-check.json")
CONFIGS = {"leaf-build": os.path.join(HERE, "leaf-build.json"), "launch": CONFIG}
SETTINGS = ("cloud-s1b-sc-leaf.env", "cloud-s1b-sc.env")
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
# R+'s own build of 11 Dec, which this one repeats on a file with the same tree.
JUDGED = os.path.join(ROOT, "docs/research/runs/s1b/r0_search/judged_results/results.tar.xz")
sys.path.insert(0, ROOT)


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sources() -> str:
    from tools.s1b_sc import make_config as M
    bad = [k for k, p in CONFIGS.items() if load(p) != M.make(k, load(p)["build"])]
    return f"SOURCES DIFFER ({', '.join(bad)}): stop" if bad else "sources match"


def settings(conf: str = CONF) -> str:
    there = [x for x in SETTINGS if os.path.exists(os.path.join(conf, x))]
    if there:
        return f"{' and '.join(there)} already in {conf}: stop"
    with open(os.path.join(conf, "cloud-s1b-r0s-judged.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    for name in SETTINGS:
        with open(os.path.join(HERE, name + ".example"), encoding="utf-8") as f:
            out = [f"{k}={old[k]}\n" if (k := line.split("=", 1)[0]) in ACCOUNT else line
                   for line in f]
        with open(os.path.join(conf, name), "x", encoding="utf-8") as f:
            f.writelines(out)
    return "ready"


def judged_leaf() -> dict:
    with tarfile.open(JUDGED) as tar:
        for m in tar:
            if m.name.endswith("/s1b-r0s-summary.json"):
                return json.load(tar.extractfile(m))["builds"]["leaf"]
    raise SystemExit("the judged run's summary is not in its archive")


def table_checks(rec: dict, src: dict, look: dict, cfg: dict, old: dict) -> list:
    """[(what, whether it holds, what was found)] of a leaf build's records against the play
    config and R+'s own build, and of the look at its values (leaf_build.py): the same tree and buckets give the same turn starts and, but for a
    few digits in the header, the same size; the seed is new, so the deals a cell got are alike
    and not equal."""
    h, c, oh = rec.get("header") or {}, cfg["leaf"], old["header"]
    kept, m = rec.get("kept") or {}, cfg["mark3"]
    most, was = (h.get("cell_deals") or [0, 0, 0]), oh["cell_deals"]
    return [
        ("the build ended by itself", rec.get("state") == "done"
         and rec["attempts"][-1]["exit"] == 0, rec.get("state")),
        ("the file it was built on", src.get("mark3") == {k: m[k] for k in ("bytes", "sha256")}
         and h.get("strategy") == m["file"] and h.get("strategy_hash") != oh["strategy_hash"],
         h.get("strategy")),
        ("deals, seed and lanes", (rec.get("deals"), rec.get("seed"), h.get("lanes"))
         == (c["deals"], c["seed"], c["lanes"]), [rec.get("deals"), rec.get("seed")]),
        ("the bias and the prior", [h.get(k) for k in ("bias", "prior_deals")]
         == [oh[k] for k in ("bias", "prior_deals")], [h.get("bias"), h.get("prior_deals")]),
        ("buckets and turn starts, one by one as R+'s", h.get("buckets") == c["buckets"]
         and h.get("nodes") == oh["nodes"], [h.get("buckets"), len(h.get("nodes") or [])]),
        ("deals a cell within 5% of R+'s", all(abs(a - b) <= 0.05 * b
                                               for a, b in zip(most, was)), most),
        ("the size within 100 bytes of R+'s", abs(rec.get("bytes", 0) - old["bytes"]) <= 100,
         rec.get("bytes")),
        ("kept, with its sha256", kept.get("bytes") == rec.get("bytes")
         and len(kept.get("sha256") or "") == 64, kept.get("sha256")),
        ("the values follow the hands (median correlation 0.5 or more, 99% of starts above 0)",
         look.get("turn_starts") == 1000 and look["median"] >= 0.5
         and look["share_above_0"] >= 0.99, look.get("error") or
         {k: round(look[k], 2) for k in ("median", "lowest_1_percent", "share_above_0")}),
    ]


def table(folder: str) -> str:
    folder = os.path.expanduser(folder)
    rec, src, look = (load(os.path.join(folder, f"s1b-r0s-{x}.json"))
                      for x in ("leaf", "sources", "values"))
    got = table_checks(rec, src, look, load(CONFIG), judged_leaf())
    lines = [f"{'ok ' if ok else 'BAD'} {what}: {found}" for what, ok, found in got]
    return "\n".join(lines + ["table ready" if all(ok for _, ok, _ in got) else "STOP: no play run"])


def result(folder: str) -> str:
    from tools.s1b_sc import read as R
    folder = os.path.expanduser(folder)
    got = R.read(R.load(CONFIG), folder)
    with open(os.path.join(folder, "read.json"), "w", encoding="utf-8") as f:
        json.dump(got, f, indent=1)
    lines = []
    for name, labels in got["answers"].items():
        lines.append(f"{name}:")
        for k in labels:
            v = got["figures"][k]
            if v["se"] is not None:
                lines.append(f"  {k}: {v['bb100']:+.2f}, 95% {v['ci95'][0]:+.1f} to "
                             f"{v['ci95'][1]:+.1f} (SE {v['se']:.2f}, {v['units']:,} units)")
    short = {k: v for k, v in got["shards"].items() if len(v["read"]) < v["planned"]}
    lines += [f"conditions not whole: {short or 'none'}", f"outcome: {got['rule']['outcome']}"]
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "table": table, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    print(what[sys.argv[1]](*sys.argv[2:]))

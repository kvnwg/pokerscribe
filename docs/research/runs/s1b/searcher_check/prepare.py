"""LAUNCH.md's small steps for the searcher check. PHASE is leaf-build, strength-r4, exploiters-r4 (way
(A), in that order) or strength-rplus (way (B)).

    prepare.py sources                        the configs were made from this checkout, and the k200
                                              tables on this Mac are the ones R+'s tables were built on
    prepare.py table LEAF                     the leaf build's records, checked before any hand
    prepare.py settings PHASE [LEAF [STRENGTH]]   the run's tools/cloud file, with the judged run's
                                              account lines; strength-r4 needs a table that is ready,
                                              exploiters-r4 a strength run (on R4 or R+) that gained too
    prepare.py result PHASE DIR [STRENGTH]    the frozen reader's figures and outcome, short

LEAF, STRENGTH and DIR are the folders a run's records were downloaded to. Standard library only."""
import json
import os
import sys
import tarfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, *[".."] * 5))
CONF = os.path.expanduser("~/.config/pokerscribe")
PHASES = {"leaf-build": "leaf", "strength-r4": "strength", "exploiters-r4": "exploiters",
          "strength-rplus": "rplus"}               # and what its settings file is called
CONFIGS = {k: os.path.join(HERE, k + ".json") for k in PHASES}
CONFIG = CONFIGS["strength-r4"]                     # the play the leaf build is checked against
ACCOUNT = ("PROJECT", "BUCKET", "SERVICE_ACCOUNT")
# R+'s own build of 11 Dec, which this one repeats on a file with the same tree.
JUDGED = os.path.join(ROOT, "docs/research/runs/s1b/r0_search/judged_results/results.tar.xz")
JUDGED_SOURCES = os.path.join(os.path.dirname(JUDGED), "build", "s1b-r0s-sources.json")
K200 = "~/abstraction/k200"                         # the settings' TRAINER_FILES
IN_A_ROW = 5                                        # sampled starts in one part of the build
sys.path.insert(0, ROOT)


def load(path: str) -> dict:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def judged_tables() -> dict:
    return load(JUDGED_SOURCES)["tables"]


def sources(k200: str = K200) -> str:
    from tools.s1b_b.job import sha256_of
    from tools.s1b_sc import make_config as M
    bad = [k for k, p in CONFIGS.items() if load(p) != M.make(k, load(p)["build"])]
    folder = os.path.expanduser(k200)
    if not os.path.isdir(folder):
        return f"no k200 tables in {k200}: stop"
    other = [x for x, v in judged_tables().items()
             if not os.path.isfile(os.path.join(folder, x))
             or sha256_of(os.path.join(folder, x)) != v["sha256"]]
    if bad or other:
        return "\n".join([f"SOURCES DIFFER ({', '.join(bad)}): stop"] * bool(bad)
                         + [f"OTHER k200 TABLES ({', '.join(other)}): stop"] * bool(other))
    return "sources match"


def settings(phase: str, *folders: str, conf: str = CONF) -> str:
    needs = {"strength-r4": 1, "exploiters-r4": 2}.get(phase, 0)
    if phase not in PHASES or len(folders) != needs:
        return f"{phase} needs {needs} folder(s) of records: stop"
    if needs and not table(folders[0]).endswith("table ready"):
        return "the leaf tables are not ready: stop"
    if needs == 2:
        got = figures(phase_of(folders[1]), folders[1])["rule"]
        if got.get("gain") != "gains":
            return f"{got['outcome']}: no exploiters' run"
    name = f"cloud-s1b-sc-{PHASES[phase]}.env"
    if os.path.exists(os.path.join(conf, name)):
        return f"{name} already in {conf}: stop"
    with open(os.path.join(conf, "cloud-s1b-r0s-judged.env"), encoding="utf-8") as f:
        old = dict(x.rstrip("\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    with open(os.path.join(HERE, name + ".example"), encoding="utf-8") as f:
        out = [f"{k}={old[k]}\n" if (k := line.split("=", 1)[0]) in ACCOUNT else line
               for line in f]
    with open(os.path.join(conf, name), "x", encoding="utf-8") as f:
        f.writelines(out)
    cap = next(x for x in out if x.startswith("BUDGET_USD=")).strip()
    return f"ready: {name}, {cap}"


def judged_leaf() -> dict:
    with tarfile.open(JUDGED) as tar:
        for m in tar:
            if m.name.endswith("/s1b-r0s-summary.json"):
                return json.load(tar.extractfile(m))["builds"]["leaf"]
    raise SystemExit("the judged run's summary is not in its archive")


def table_checks(rec: dict, src: dict, look: dict, cfg: dict, old: dict) -> list:
    """[(what, whether it holds, what was found)] of a leaf build's records against the play
    config and R+'s own build, and of the look at its values (leaf_build.py): the same tree and
    buckets give the same turn starts and, but for a few digits in the header, the same size; the
    seed is new, so the deals a cell got are alike and not equal."""
    h, c, oh = rec.get("header") or {}, cfg["leaf"], old["header"]
    kept, m = rec.get("kept") or {}, cfg["mark3"]
    most, was = (h.get("cell_deals") or [0, 0, 0]), oh["cell_deals"]
    return [
        ("the build ended by itself", rec.get("state") == "done"
         and rec["attempts"][-1]["exit"] == 0, rec.get("state")),
        ("the file it was built on", src.get("mark3") == {k: m[k] for k in ("bytes", "sha256")}
         and h.get("strategy") == m["file"] and h.get("strategy_hash") != oh["strategy_hash"],
         h.get("strategy")),
        ("the bucket tables R+'s were built on", src.get("tables") == judged_tables(),
         {k: v.get("sha256", "")[:8] for k, v in (src.get("tables") or {}).items()}),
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
        ("the values follow the hands, in all 16 lanes (median correlation 0.5 or more, 99% of the "
         f"starts above 0, never {IN_A_ROW} in a row at or below it)",
         (look.get("turn_starts"), look.get("lanes")) == (1000, c["lanes"])
         and look["median"] >= 0.5 and look["share_above_0"] >= 0.99
         and look["most_in_a_row"] < IN_A_ROW, look.get("error") or
         {k: look.get(k) for k in ("median", "lowest_1_percent", "share_above_0", "most_in_a_row")}),
    ]


def table(folder: str) -> str:
    folder = os.path.expanduser(folder)
    rec, src, look = (load(os.path.join(folder, f"s1b-r0s-{x}.json"))
                      for x in ("leaf", "sources", "values"))
    got = table_checks(rec, src, look, load(CONFIG), judged_leaf())
    lines = [f"{'ok ' if ok else 'BAD'} {what}: {found}" for what, ok, found in got]
    lines += [f"    at or below 0: turn start {x['turn_start']} (sample {x['sample']}), lane "
              f"{x['lane']}: {x['correlation']:+.4f}" for x in look.get("at_or_below_0") or []]
    return "\n".join(lines + ["table ready" if all(ok for _, ok, _ in got) else "STOP: no play run"])


def phase_of(folder: str) -> str:
    return load(os.path.join(os.path.expanduser(folder), "s1b-sc-summary.json"))["phase"]


def figures(phase: str, folder: str, strength: str = None) -> dict:
    from tools.s1b_sc import read as R
    cfg, folder = R.load(CONFIGS[phase]), os.path.expanduser(folder)
    if strength is None:
        return R.read(cfg, folder)
    return R.followed(cfg, folder, R.load(CONFIGS[phase_of(strength)]),
                      os.path.expanduser(strength))


def result(phase: str, folder: str, strength: str = None) -> str:
    if phase not in PHASES or phase == "leaf-build" \
            or (phase == "exploiters-r4") != (strength is not None):
        return "result PHASE DIR, and for exploiters-r4 the strength run's folder too: stop"
    got = figures(phase, folder, strength)
    with open(os.path.join(os.path.expanduser(folder), "read.json"), "w", encoding="utf-8") as f:
        json.dump(got, f, indent=1)
    lines = []
    for name, labels in got["answers"].items():
        if labels:
            lines.append(f"{name}:")
        for k in labels:
            v = got["figures"][k]
            if v["se"] is not None:
                lines.append(f"  {k}: {v['bb100']:+.2f}, 95% {v['ci95'][0]:+.1f} to "
                             f"{v['ci95'][1]:+.1f} (SE {v['se']:.2f}, {v['units']:,} units)")
            if k.startswith("Da ") and got["counts"].get("S_fix"):
                lines.append(f"    S_fix searched {got['counts']['S_fix']['multiway_per_1000_hands']} "
                             "decisions in pots of three or more per 1,000 hands (the lab's V128: 108)")
    short = {k: v for k, v in got["shards"].items() if len(v["read"]) < v["planned"]}
    if "replays_of_the_judged_S" in got:
        lines.append(f"replays of the judged S: {got['replays_of_the_judged_S']}")
    lines += [f"conditions not whole: {short or 'none'}", f"outcome: {got['rule']['outcome']}"]
    if got["rule"].get("next"):
        lines.append(f"next: {got['rule']['next']}")
    return "\n".join(lines)


if __name__ == "__main__":
    what = {"sources": sources, "settings": settings, "table": table, "result": result}
    if len(sys.argv) < 2 or sys.argv[1] not in what:
        raise SystemExit(__doc__)
    said = what[sys.argv[1]](*sys.argv[2:])
    print(said)
    last = said.splitlines()[-1]
    sys.exit(last.endswith("stop") or last.startswith("STOP"))         # so that `&&` goes no further

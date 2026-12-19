#!/usr/bin/env python3
"""A stand-in for the commands S1b's launch job runs (``tools/s1b_launch/job.py``), for its
tests. Which one it is comes from its file name, as the tests link it: ``search`` (the leaf job
``--config``, ``lbr6``, ``table-match``, ``table-latency record|run``), ``compare.py``,
``b0_arena.py`` and ``cargo``.

Each writes what the real one writes, in the shape the repository's readers take
(tools/shards.py, tools/b0_arena.py's pool_reports), with values decided by its arguments
alone, so that tools/s1b_launch/read.py can read a whole launch of them.

The tests steer it through the environment:
- FAKE_LOG: a file that gets one line per command, ``<kind> <seed> <first> <threads>`` (the
  leaf job: ``leaf <seed> 0 all`` once a start, ``leafpart <seed> <k> all`` a part built).
- FAKE_FAIL: ``<kind>:<seed>:<first>=<n>,...``, and that command exits 3 its first n times.
  The counts are kept in FAKE_STATE, a folder.
- FAKE_SLEEP: seconds each command (and each leaf part) sleeps.
- FAKE_WRONG: ``leaf``, and the leaf job's tables change (another build).
- FAKE_PARTS: the leaf job's parts (default 3).
- FAKE_FALLBACKS: the searcher's fallbacks in each LBR6 report against it (default 0).
- FAKE_RUNNING: a folder; each command marks itself there while it sleeps and appends how many
  are marked to ``<folder>.log`` (the shards running at once).
"""
import hashlib
import json
import os
import struct
import sys
import time
import zlib


def opts(argv):
    out, pos = {}, []
    i = 0
    while i < len(argv):
        if argv[i].startswith("--"):
            out[argv[i][2:]] = argv[i + 1]
            i += 2
        else:
            pos.append(argv[i])
            i += 1
    return out, pos


def note(kind, seed, first, threads):
    log = os.environ.get("FAKE_LOG")
    if log:
        with open(log, "a") as f:
            f.write(f"{kind} {seed} {first} {threads}\n")
    for item in filter(None, os.environ.get("FAKE_FAIL", "").split(",")):
        key, n = item.rsplit("=", 1)
        if key == f"{kind}:{seed}:{first}":
            state = os.path.join(os.environ["FAKE_STATE"], key.replace(":", "_"))
            done = int(open(state).read()) if os.path.exists(state) else 0
            if done < int(n):
                with open(state, "w") as f:
                    f.write(str(done + 1))
                print(f"fake failure {done + 1} of {n}", file=sys.stderr)
                sys.exit(3)
    running = os.environ.get("FAKE_RUNNING")
    mark = os.path.join(running, str(os.getpid())) if running else None
    if mark:
        open(mark, "w").close()
        with open(running + ".log", "a") as f:
            f.write(f"{len(os.listdir(running))}\n")
    time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
    if mark:
        os.remove(mark)


def h(*xs):
    """A number from 0 to 999 decided by its arguments."""
    return zlib.crc32(" ".join(str(x) for x in xs).encode()) % 1000


def chips(seed, deal, who):
    """A deal's result in chips (blinds 50/100): a part common to the deal (so that paired
    sides are correlated, as on the same cards) and a part the player's own."""
    return (h(seed, deal) - 500) * 4 + (h(who, seed, deal) - 500) + h(who) // 10


def write_json(path, value):
    with open(path, "w") as f:
        json.dump(value, f)


# --- search ---

def leaf_job(argv):
    resume = "--resume" in argv
    o, _ = opts([a for a in argv if a != "--resume"])
    with open(o["config"]) as f:
        job = json.load(f)
    folder = o["checkpoint-dir"]
    start = job.get("start", "turn")
    ext = "pfleaf" if start == "flop" else "leaf"
    with open(job["strategy"], "rb") as f:
        strategy = hashlib.sha256(f.read()).hexdigest()
    fp = hashlib.sha256(json.dumps([strategy, job["deals"], job["seed"], job["lanes"],
                                    job["part_nodes"], start]).encode()).hexdigest()[:16]
    if os.environ.get("FAKE_WRONG") == "leaf":
        fp = fp[::-1]
    note("leaf", job["seed"], 0, "all")
    ckpt = os.path.join(folder, "leaf.ckpt")
    if resume and os.path.exists(ckpt):
        with open(ckpt) as f:
            if json.load(f)["fingerprint"] != fp:
                print("search: the checkpoint is another build's", file=sys.stderr)
                sys.exit(1)
    parts = int(os.environ.get("FAKE_PARTS", "3"))
    done = []
    for k in range(parts):
        p = os.path.join(folder, f"part-{k:05d}.leafpart")
        body = f"{fp} {k} {job['deals']}\n"
        if not (os.path.exists(p) and open(p).read() == body):
            note("leafpart", job["seed"], k, "all")
            with open(p + ".tmp", "w") as f:
                f.write(body)
            os.replace(p + ".tmp", p)
        done.append(k)
        write_json(ckpt, {"fingerprint": fp, "parts": parts, "done": done})
        print(json.dumps({"part": k, "parts": parts}), flush=True)
    # The engine's layout (engine/crates/search/src/leaf.rs): the magic, the header's length and
    # the header, whose build seconds and strategy path change from one build to the next, then
    # the tables.
    out = os.path.join(folder, f"{os.path.basename(job['strategy'])}.{ext}")
    header = json.dumps({"strategy": job["strategy"], "strategy_hash": fp,
                         "cell_deals": [job["deals"]], "seconds": time.time()}).encode()
    with open(out, "wb") as f:
        f.write(b"PSLEAF1\n" + len(header).to_bytes(8, "little") + header)
        for k in range(parts):
            with open(os.path.join(folder, f"part-{k:05d}.leafpart"), "rb") as part:
                f.write(part.read())
    print(json.dumps({"done": out}), flush=True)


def lbr6(o):
    seed, first, deals = int(o["seed"]), int(o.get("first-deal", 0)), int(o["deals"])
    note("lbr6", seed, first, o["threads"])
    with open(o["deal-rows"], "w") as f:
        f.write("deal,hands,actual,all_in_equity,a6,averaged\n")
        for d in range(first, first + deals):
            v = chips(seed, d, o["against"])
            f.write(f"{d},6,{v * 6},{v * 6 - 30},{v * 6 + 20},5\n")
    report = {"against": o["against"], "settings": o["settings"], "players": 6, "seed": seed,
              "stack_bb": 100.0, "rake": None, "first_deal": first, "deals": deals,
              "hands": deals * 6, "plays": o.get("play"),
              "threads": int(o["threads"]), "illegal_lbr6": 0, "illegal_opponents": 0,
              "seconds": 0.01,
              "by_players_at_flop": [
                  {"players": 0, "hands": deals * 4,
                   "contribution": {"bb_per_100": 10.0, "se": 2.0}},
                  {"players": 2, "hands": deals * 2,
                   "contribution": {"bb_per_100": -4.0, "se": 3.0}}]}
    if o["against"].startswith("search6:"):
        report["search6"] = {o["against"].split("?")[0]: {
            "decisions": deals * 3, "threads": 1, "heaviest_work": deals,
            "fallback": int(os.environ.get("FAKE_FALLBACKS", "0"))}}
    write_json(o["out"], report)


def table_match(o):
    seed, first, deals = int(o["seed"]), int(o.get("first-deal", 0)), int(o["deals"])
    note("table-match", seed, first, o["threads"])
    agents = o["strategies"].split(",")
    fields = ["deal", "rotation", "main", "actual", "aivat"]
    config = {"lineup": [0, 0, 0, 0, 0, 1], "seed": seed, "duplicate": True, "deals": deals,
              "first_deal": first, "big_blind": 100, "small_blind": 50, "block": 32}
    header = {"fields": fields, "rows": deals * 6, "agent": 1, "agents": agents, "config": config}
    with open(o["rows"], "wb") as f:
        f.write((json.dumps(header) + "\n").encode())
        for d in range(first, first + deals):
            for rot in range(6):
                v = float(chips(seed, d * 6 + rot, agents[1]))
                # --aivat off: the arena writes 0 in the aivat column (no estimate).
                a = 0.0 if o.get("aivat") == "off" else v - 3.0
                f.write(struct.pack("<5d", d, rot, v, v + 7.0, a))
    write_json(o["out"], {"agents": agents, "deals": deals, "results": [{"bb100": 0.0}],
                          "timing": {"seconds": 0.01, "threads": int(o["threads"])}})


def latency(sub, o):
    if sub == "record":
        seed, deals = int(o["seed"]), int(o["deals"])
        note("latency-record", seed, 0, 1)
        write_json(o["out"], {"format": "fake-set", "agents": o["agents"].split(","),
                              "deals": deals, "seed": seed, "decisions": deals * 4})
        return
    with open(o["sets"]) as f:
        s = json.load(f)
    note("latency-run", s["seed"], 0, o["threads"])
    ms = [float(h(s["seed"], i)) for i in range(s["decisions"])]
    q = sorted(ms)
    # The harness's layout (arena/src/latency/report.rs): the figures by group.
    write_json(o["out"], {"condition": o["condition"], "agent": o["agent"],
                          "fallback": o["fallback"], "deadline_ms": int(o["deadline-ms"]),
                          "groups": {"all": {
                              "n": len(ms), "median_ms": q[len(q) // 2],
                              "p95_ms": q[int(0.95 * (len(q) - 1))],
                              "p99_ms": q[int(0.99 * (len(q) - 1))], "max_ms": q[-1],
                              "deadline_violations": 0, "fallbacks": 0}}})
    write_json(o["ms-out"], {"ms": ms})


def search(argv):
    if "--config" in argv:
        return leaf_job(argv)
    if argv[0] == "table-latency":
        return latency(argv[1], opts(argv[2:])[0])
    o, _ = opts(argv[1:])
    {"lbr6": lbr6, "table-match": table_match}[argv[0]](o)


# --- the Python commands ---

def compare(argv):
    o, pos = opts(argv)
    other, hands = pos[0], int(pos[1])
    seed, first, table = int(o["seed"]), int(o.get("first-hand", 0)), o["tables"]
    base = o.get("base", "{}")
    note("compare", seed, first, o["jobs"])
    import pokerscribe_engine  # noqa: F401  the bindings must be first on the path
    diffs = [(chips(seed, i, other) - chips(seed, i, base)) / 100.0
             for i in range(first, first + hands)]
    saved = {"args": {"other": other, "base": base, "hands": hands, "seed": seed,
                      "first_hand": first, "tables": table, "save": o["save"], "jobs": 1,
                      "players": 6},
             "tables": {table: {"diffs": diffs, "resampled": [d * 0.5 for d in diffs],
                                "decks": [i // 6 for i in range(first, first + hands)],
                                "replayed": hands, "seconds": 0.01,
                                "engine": os.path.basename(pokerscribe_engine.__file__)}}}
    write_json(o["save"], saved)
    print(f"{table}      base   +0.0  other  +{sum(diffs) / hands:.1f} bb/100")


def b0_arena(argv):
    o, pos = opts(argv)
    agent = pos[0]
    seed, first, deals = int(o["seed"]), int(o.get("first-deal", 0)), int(o["deals"])
    note("b0arena", seed, first, 1)
    import pokerscribe_engine  # noqa: F401
    rake = o.get("rake")
    results = []
    for index, name in enumerate(["b0", agent]):
        vals = [chips(seed, d, name) for d in range(first, first + deals)]
        mean = sum(vals) / deals
        se = (sum((v - mean) ** 2 for v in vals) / max(1, deals - 1) / deals) ** 0.5
        r = {"index": index, "agent": name, "seats": 5 if index == 0 else 1,
             "hands": deals * 6, "illegal_actions": 0, "bb_per_100": mean, "se": se,
             "plain_se": se * 1.5,
             "by_seat": [{"seat": 0, "position": "BTN", "hands": deals * 6, "bb_per_100": mean,
                          "se": se}]}
        if rake:
            r["rake_paid_bb_per_100"] = 3.0
        results.append(r)
    report = {"agents": ["b0", agent], "players": int(o["players"]),
              "config": {"lineup": [0, 0, 0, 0, 0, 1], "seed": seed, "deals": deals,
                         "first_deal": first, "rake": rake},
              "deals": deals, "hands": deals * 6, "results": results,
              "timing": {"seconds": 0.01}}
    if rake:
        report["rake"] = {"structure": rake, "bb_per_100_hands": 3.0, "raked_hands": deals * 6,
                          "flop_share": 0.4}
    write_json(o["out"], report)


def cargo(argv):
    note("cargo", 0, 0, 0)
    if argv[:1] == ["--version"]:
        print("cargo 1.0.0 (fake)")
        return
    os.makedirs(os.path.join("target", "release"), exist_ok=True)
    with open(os.path.join("target", "release", "libfake.py"), "w") as f:
        f.write("def agents():\n    return []\n")


if __name__ == "__main__":
    name = os.path.basename(sys.argv[0])
    {"search": search, "compare.py": compare, "b0_arena.py": b0_arena,
     "cargo": cargo}[name](sys.argv[1:])

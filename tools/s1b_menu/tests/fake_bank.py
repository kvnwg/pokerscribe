#!/usr/bin/env python3
"""A stand-in for the ``bank``, ``lbr6`` and ``cargo`` commands the menu job runs
(``tools/s1b_menu/job.py``), for its tests. Which one it is comes from its file name (``bank``,
``lbr6``, ``cargo``: the tests link it under those names).

``bank harvest`` writes synthetic on-tree spots of three strata from its seed; ``bank menu``
walks the sample as ``bank::sample`` does (the same order key, shards, failures not replaced in
a shard, spots in the output counted), with a stand-in solve; ``--list``, ``--summary`` and
``bank buckets`` as the real ones, in brief. ``lbr6`` writes a report with ``stats.by_size``.
``cargo build`` writes ``target/release/lbr6`` (this file).

Environment, for the tests: FAKE_LOG (a file: one line a solve, ``<id>``), FAKE_FAIL (ids whose
solve fails, comma separated), FAKE_CRASH (a shard ``stratum:K`` that exits 3), FAKE_SLEEP
(seconds a solve), FAKE_MISMATCH (``bank buckets`` exits 1), FAKE_SPOTS (spots a stratum a
lineup, default 12).
"""
import json
import os
import shutil
import sys
import time

M = (1 << 64) - 1


def key(seed, s):
    h = (seed ^ 0x9E3779B97F4A7C15) & M
    for b in s.encode():
        h = ((h ^ b) * 0x100000001B3) & M
    return h


def args(argv):
    out = {}
    it = iter(argv)
    for k in it:
        out[k.lstrip("-")] = next(it)
    return out


def stratum(spot):
    street = "t" if len(spot["board"].split()) == 4 else "r"
    return f"{street}{len(spot['ranges'])}"


def read_lines(path):
    if not os.path.exists(path):
        return []
    with open(path) as f:
        return [json.loads(x) for x in f if x.strip()]


def harvest(a):
    seed = int(a["seed"])
    n = int(os.environ.get("FAKE_SPOTS", "12"))
    spots = []
    for st, board, players in (("t2", "Kh 8d 5c Qs", 2), ("r2", "Kh 8d 5c Qs 2h", 2),
                               ("r3", "Kh 8d 5c Qs 2h", 3)):
        for i in range(n if st != "r3" else n // 3):
            hands = [10 + (seed * 7 + i * 13 + p * 5) % 90 for p in range(players)]
            spots.append({"id": f"on-tree-{st}-{seed}-{i}", "class": "on-tree", "board": board,
                          "ranges": [{"seat": p, "weights": [["AhKd", 1.0]] * h}
                                     for p, h in enumerate(hands)],
                          "menu": ["f", "c"]})
    spots.append({"id": f"off-tree-{seed}", "class": "off-tree", "board": "Kh 8d 5c Qs 2h",
                  "ranges": [{"seat": 0, "weights": []}, {"seat": 1, "weights": []}]})
    with open(a["out"], "w") as f:
        for s in spots:
            f.write(json.dumps(s) + "\n")
    with open(a["tally"], "w") as f:
        json.dump({"preflop open 2.5bb": {"count": 40, "off": 4, "untracked": 1, "distance": 0.0},
                   "flop bet 0.50": {"count": 20, "off": 3, "untracked": 0, "distance": 0.2}}, f)
    print(f"{a['hands']} hands in 1 s: {len(spots)} decisions on the turn or river; kept "
          f"[0, 0, 0, {len(spots) - 1}]", file=sys.stderr)
    return 0


def walk(cands, per, seed, shard, done, solve):
    order = sorted((s for s in cands if s.get("class") == "on-tree" and s.get("menu")),
                   key=lambda s: key(seed, s["id"]))
    place, have = {}, {}
    for s in order:
        st = stratum(s)
        if st not in per:
            continue
        here = place.get(st, 0)
        place[st] = here + 1
        want = per[st]
        if shard is not None:
            k, n = shard
            if not (here < want and here % n == k):
                continue
        elif have.get(st, 0) >= want:
            continue
        if s["id"] in done or solve(s, here):
            have[st] = have.get(st, 0) + 1
    return have


def menu(a):
    cands = [s for p in a["candidates"].split(",") for s in read_lines(p)]
    per = {k: int(v) for k, v in (x.split("=") for x in a["per"].split(","))}
    seed = int(a.get("seed", 1))
    shard = tuple(int(x) for x in a["shard"].split("/")) if "shard" in a else None
    if "list" in a:
        if shard is not None:
            print("bank: --list takes the whole sample", file=sys.stderr)
            return 2
        lines = []
        walk(cands, per, seed, None, set(),
             lambda s, here: lines.append({"stratum": stratum(s), "place": here, "id": s["id"],
                                           "hands": [len(r["weights"]) for r in s["ranges"]]})
             or True)
        with open(a["list"], "w") as f:
            for x in lines:
                f.write(json.dumps(x) + "\n")
        return 0
    crash = os.environ.get("FAKE_CRASH")
    if crash and shard is not None:
        st, k = crash.split(":")
        if st in per and int(k) == shard[0]:
            return 3
    done = {x["id"] for x in read_lines(a["out"])}
    fails = set(filter(None, os.environ.get("FAKE_FAIL", "").split(",")))
    out = open(a["out"], "a")
    solved = open(a["solved"], "a") if "solved" in a else None

    def solve(s, here):
        time.sleep(float(os.environ.get("FAKE_SLEEP", "0")))
        if os.environ.get("FAKE_LOG"):
            with open(os.environ["FAKE_LOG"], "a") as f:
                f.write(s["id"] + "\n")
        if s["id"] in fails:
            print(f"    0.0 s  {s['id']}  failed: a range is empty on the board", file=sys.stderr)
            return False
        st = stratum(s)
        r = {"id": s["id"], "street": "turn" if st[0] == "t" else "river",
             "players": int(st[1:]), "gap_bb": (key(7, s["id"]) % 1000) / 1000, "seconds": 0.1}
        out.write(json.dumps(r) + "\n")
        out.flush()
        if solved:
            solved.write(json.dumps(dict(s, reference={"seconds": 0.1})) + "\n")
            solved.flush()
        print(f"    0.1 s  {s['id']}  0.1 s  menu error ...", file=sys.stderr)
        return True

    have = walk(cands, per, seed, shard, done, solve)
    for st, want in per.items():
        print(f"{st}: {have.get(st, 0)} of {want}", file=sys.stderr)
    return 0


def main():
    name = os.path.basename(sys.argv[0])
    argv = sys.argv[1:]
    if name == "cargo":
        target = os.environ.get("CARGO_TARGET_DIR") or os.path.join(os.getcwd(), "target")
        os.makedirs(os.path.join(target, "release"), exist_ok=True)
        dst = os.path.join(target, "release", "lbr6")
        shutil.copyfile(os.path.realpath(__file__), dst)
        os.chmod(dst, 0o755)
        if os.environ.get("FAKE_LOG"):
            with open(os.environ["FAKE_LOG"], "a") as f:
                f.write("cargo\n")
        return 0
    if name.endswith("lbr6"):
        a = args(argv)
        deals = int(a["deals"])
        with open(a["out"], "w") as f:
            json.dump({"hands": deals * 6, "stats": {"by_size": {
                "flop bet 0.33": {"count": 5, "value": 1.0, "over_fcpa": 120.0}}}}, f)
        print(f"LBR6 wide-t against ... (6 players, {deals} deals, {deals * 6} hands): "
              f"+300.0 ± 9.0 bb/100", file=sys.stderr)
        return 0
    command, a = argv[0], args(argv[1:])
    if command == "harvest":
        return harvest(a)
    if command == "menu" and "summary" in a:
        rows = [r for p in a["summary"].split(",") for r in read_lines(p)]
        print(f"group all {len(rows)} spots")
        return 0
    if command == "menu":
        return menu(a)
    if command == "buckets":
        rows = [r for p in a["solved"].split(",") for r in read_lines(p)]
        with open(a["out"], "w") as f:
            for r in rows:
                st = stratum(r)
                f.write(json.dumps({"id": r["id"], "street": "turn" if st[0] == "t" else "river",
                                    "players": int(st[1:]),
                                    "gap_bb": (key(11, r["id"]) % 1000) / 10000}) + "\n")
        print(f"hands a bucket: 1.00 ({len(rows)} spots)")
        mismatch = 2 if os.environ.get("FAKE_MISMATCH") else 0
        print(f"the check: 10 buckets with two hands or more in the recorded play, {mismatch} "
              "of them played unlike")
        return 1 if mismatch else 0
    print(f"bank: no command {command}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())

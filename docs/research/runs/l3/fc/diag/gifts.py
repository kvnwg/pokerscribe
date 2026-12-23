"""What X's gifts against the arena's field are made of (PREREG_FC.md, Amendment 2).

    python gifts.py replay OUT PREFIX SEARCH DIR [--jobs 4]
    python gifts.py read OUT PREFIX DIR

replay plays every finished stream OUT/PREFIX-NN-rR (run_fc.py's a, a2-t-x or a2-k20-x) again
with SEARCH, a `search` binary built from the run's commit with gifts.patch on it: a copy that
plays the same and prints one GIFT line on stderr for each gift. read checks the copy (every
stream's rows equal the run's, and the gifts add up to the ledgers') and prints, a stream:

  credited    what the ledgers credit (g, centred: exploit::gift_table)
  uncentred   the same without the centring, at gift floors 0.02, 0.002, 0.0002 and 0
  null        what a player who follows the reference solve would have been credited on the
              same decisions, on average: 0 as credited; without the centring, by floor
  real        what the field's actions cost it, with the hands it actually held, in the
              reference solve's values

It exits 1 if a check fails or the credit exceeds the field's real mistakes (Amendment 2's
reading of "gifts that grow against R"). The patch reads the players' cards after the hand:
only for this diagnostic, never in a build that is judged.
"""
from __future__ import annotations

import argparse
import glob
import json
import math
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

LINE = re.compile(r"GIFT (\d) (\d+) (\S+) (\S+) \[(.*?)\] \[(.*?)\] (\S+)$")
FLOORS = ("0.02", "0.002", "0.0002", "0")


def streams(out: str, prefix: str) -> list:
    pat = re.compile(re.escape(prefix) + r"-\d+-r\d\.done\.json$")
    names = [os.path.basename(p)[:-len(".done.json")]
             for p in sorted(glob.glob(os.path.join(out, "*.done.json")))
             if pat.fullmatch(os.path.basename(p))]
    if not names:
        raise SystemExit(f"no finished stream {prefix}-NN-rR in {out}")
    return names


def replay(out: str, prefix: str, search: str, dest: str, jobs: int) -> None:
    os.makedirs(dest, exist_ok=True)

    def one(name: str) -> None:
        if os.path.exists(os.path.join(dest, f"{name}.ok")):
            return
        rec = json.load(open(os.path.join(out, f"{name}.done.json")))
        cmd = [os.path.abspath(search)] + list(rec["command"][1:])
        for flag, ext in (("--rows", "rows"), ("--out", "json")):
            cmd[cmd.index(flag) + 1] = os.path.join(dest, f"{name}.{ext}")
        env = dict(os.environ, RAYON_NUM_THREADS="1", MALLOC_ARENA_MAX="2")
        with open(os.path.join(dest, f"{name}.out"), "w") as o, \
                open(os.path.join(dest, f"{name}.err"), "w") as e:
            subprocess.run(cmd, cwd=rec["cwd"], stdout=o, stderr=e, env=env, check=True)
        open(os.path.join(dest, f"{name}.ok"), "w").close()

    with ThreadPoolExecutor(jobs) as pool:
        list(pool.map(one, streams(out, prefix)))


def body(path: str) -> bytes:
    """A rows file without its header line (which names the files it was written to)."""
    return open(path, "rb").read().split(b"\n", 1)[1]


def figure(v: list) -> str:
    m = sum(v) / len(v)
    se = (sum((x - m) ** 2 for x in v) / (len(v) - 1) / len(v)) ** 0.5 if len(v) > 1 else 0.0
    return f"{m:+8.2f} ± {se:.2f}"


def read(out: str, prefix: str, dest: str) -> int:
    names, gifts, ledger, problems = streams(out, prefix), {}, {}, []
    for n in names:
        if body(os.path.join(out, f"{n}.rows")) != body(os.path.join(dest, f"{n}.rows")):
            problems.append(f"{n}: the copy played other hands")
        last = json.loads(open(os.path.join(out, f"{n}.out")).read().strip().splitlines()[-1])
        ledger[n] = sum(led["ledger"]["gifts_bb"] for s in last["other_seats"]
                        for led in s.get("ledgers", []))
        gifts[n] = []
        for line in open(os.path.join(dest, f"{n}.err")):
            m = LINE.match(line.rstrip("\n"))
            if m is None:
                problems.append(f"{n}: a line that isn't a gift: {line[:80]!r}")
                continue
            by_floor = [[float(x) for x in m[i].split(",")] for i in (5, 6)]
            gifts[n].append((float(m[4]), *by_floor, float(m[7])))
        if abs(sum(g[0] for g in gifts[n]) - ledger[n]) > 1e-6 * (1 + abs(ledger[n])):
            problems.append(f"{n}: the gifts don't add up to the ledgers'")

    def a_stream(f) -> list:
        return [sum(f(g) for g in gifts[n]) for n in names]

    known = [g for v in gifts.values() for g in v]
    credited = a_stream(lambda g: g[0])
    real = a_stream(lambda g: 0.0 if math.isnan(g[3]) else g[3])
    print(f"{prefix}: {len(names)} streams, {len(known)} gifts, the actual hand outside the solve "
          f"in {sum(math.isnan(g[3]) for g in known)}; bb a stream")
    print(f"credited                {figure(credited)}")
    for i, f in enumerate(FLOORS):
        print(f"uncentred, floor {f:6s} {figure(a_stream(lambda g: g[1][i]))}   "
              f"null {figure(a_stream(lambda g: g[2][i]))}")
    print(f"real                    {figure(real)}")
    if sum(credited) > sum(real):
        problems.append("the credit exceeds the field's real mistakes")
    for p in problems:
        print("PROBLEM", p)
    return 1 if problems else 0


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("what", choices=("replay", "read"))
    p.add_argument("out")
    p.add_argument("prefix")
    p.add_argument("rest", nargs="+", metavar="[SEARCH] DIR")
    p.add_argument("--jobs", type=int, default=4)
    a = p.parse_args()
    if len(a.rest) != (2 if a.what == "replay" else 1):
        p.error("replay takes SEARCH and DIR, read takes DIR")
    if a.what == "replay":
        replay(a.out, a.prefix, a.rest[0], a.rest[1], a.jobs)
        return 0
    return read(a.out, a.prefix, a.rest[0])


if __name__ == "__main__":
    sys.exit(main())

"""Stand-ins for the commands the G4 job runs (``tools/phase8_gate/g4.py``), for its tests:

    python fake_g4_tools.py b0_arena <opponent> --players 6 --deals N --processes P --seed S --out F [--b0-seats K]
    python fake_g4_tools.py compare <other> <hands> --tables T --seed S --jobs J --save F
    python fake_g4_tools.py cargo --version | build ...

Each writes what the real one writes (a pooled ``tools/b0_arena.py`` report, a
``tools/compare.py --save`` file, ``target/release/libpokerscribe_engine.so``) at once, with
figures the test chooses:

- FAKE_G4_LOG: a file each call appends its arguments to (one JSON line).
- FAKE_G4_ARENA: JSON {"<seed>": [bb/100, se]} for the side with one place (default
  [+20, 4] for the file among five B0, [-15, 4] for one B0 among five).
- FAKE_G4_TABLES: JSON {"<table>:<seed>": bb/100} for the blueprint minus B0 (default +30),
  each hand that value plus noise.
- FAKE_G4_HOLD: "arena:<seed>" or "tables:<seed>:<table>": that call starts a child in its
  process group, writes the child's pid and its own to FAKE_G4_PIDS, and waits forever.
- FAKE_G4_FAIL: "arena:<seed>", "tables:<seed>:<table>" or "cargo": that call exits 3, once
  if FAKE_G4_FAIL_ONCE names a file (made at the first failure), else every time.
- FAKE_G4_MODULE: the real pokerscribe_engine module the fake cargo "builds".
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import shutil
import subprocess
import sys
import time


def log(kind: str, argv) -> None:
    path = os.environ.get("FAKE_G4_LOG")
    if path:
        with open(path, "a") as f:
            f.write(json.dumps({"tool": kind, "argv": list(argv),
                                "pyo3": os.environ.get("PYO3_BUILD_EXTENSION_MODULE"),
                                "pythonpath": os.environ.get("PYTHONPATH")}) + "\n")


def hold_or_fail(key: str) -> None:
    if os.environ.get("FAKE_G4_FAIL") == key:
        once = os.environ.get("FAKE_G4_FAIL_ONCE")
        if not once or not os.path.exists(once):
            if once:
                open(once, "w").close()
            print(f"fake: {key} fails", file=sys.stderr)
            sys.exit(3)
    if os.environ.get("FAKE_G4_HOLD") == key:
        child = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(600)"])
        with open(os.environ["FAKE_G4_PIDS"], "w") as f:
            json.dump([os.getpid(), child.pid], f)
        time.sleep(600)


def lineup(players: int, k: int) -> list:
    return [1] * (players - k) + [0] * k if k > players - k else [0] * k + [1] * (players - k)


def b0_arena(argv) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("opponent")
    p.add_argument("--players", type=int, default=2)
    p.add_argument("--deals", type=int, default=1000)
    p.add_argument("--processes", type=int, default=1)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--b0-seats", type=int, default=None)
    p.add_argument("--out", required=True)
    a = p.parse_args(argv)
    hold_or_fail(f"arena:{a.seed}")
    k = a.players - 1 if a.b0_seats is None else a.b0_seats
    figures = json.loads(os.environ.get("FAKE_G4_ARENA") or "{}")
    bb, se = figures.get(str(a.seed), [20.0, 4.0] if k > 1 else [-15.0, 4.0])
    n = max(1, min(a.processes, a.deals))
    parts = [{"seed": a.seed + i, "deals": a.deals // n + (1 if i < a.deals % n else 0)}
             for i in range(n)]
    one = 1 if k > 1 else 0            # the agent at one place: the opponent, or B0
    results = []
    for index in (0, 1):
        sign = 1 if index == one else -1 / (a.players - 1)
        sd = se * math.sqrt(a.deals)
        results.append({"index": index, "agent": ["b0", a.opponent][index],
                        "seats": 1 if index == one else a.players - 1, "deals": a.deals,
                        "hands": a.deals * a.players, "illegal_actions": 0,
                        "bb_per_100": sign * bb, "se": se, "plain_se": 2 * se,
                        "z": sign * bb / se, "sd_per_deal": sd,
                        "deals_needed": math.ceil((2.5 * sd / 10) ** 2),
                        "gate_deals": max(10000, -(-math.ceil((2.5 * sd / 10) ** 2) // 1000) * 1000),
                        "aivat": {"bb_per_100": sign * bb + 1, "se": se / 2, "minus_main": 1.0,
                                  "minus_main_se": 0.5, "corrected_decisions": 10,
                                  "unknown_decisions": 0, "unexplained_decisions": 0}})
    d = {"format": "b0-arena-pooled/1", "agents": ["b0", a.opponent], "players": a.players,
         "lineup": lineup(a.players, k), "parts": parts, "deals": a.deals,
         "hands": a.deals * a.players, "results": results,
         "b0": [{"name": "b0", "instructions": 7 * a.deals, "illegal": {}, "always_wrong": {},
                 "hands": a.deals * a.players}]}
    with open(a.out, "w") as f:
        json.dump(d, f)
    print(f"fake b0_arena: {a.deals} deals, seeds {a.seed} on")


def compare(argv) -> None:
    p = argparse.ArgumentParser()
    p.add_argument("other")
    p.add_argument("hands", type=int)
    p.add_argument("--tables", required=True)
    p.add_argument("--seed", type=int, default=101)
    p.add_argument("--jobs", type=int, default=1)
    p.add_argument("--save", required=True)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    p.add_argument("--shared-cards", action="store_true", required=True)
    a = p.parse_args(argv)
    hold_or_fail(f"tables:{a.seed}:{a.tables}")
    hands = a.hands + (-a.hands) % 6
    mean = json.loads(os.environ.get("FAKE_G4_TABLES") or "{}").get(f"{a.tables}:{a.seed}", 30.0)
    rng = random.Random(f"{a.tables}:{a.seed}")
    resampled = [mean / 100 + rng.gauss(0, 5) for _ in range(hands)]
    diffs = [x + rng.gauss(0, 3) for x in resampled]
    per = {"diffs": diffs, "adjusted": diffs, "decks": [k // 6 for k in range(hands)],
           "resampled": resampled, "resampled_raw": diffs, "base": [0.1] * hands,
           "other": [0.1 + x for x in diffs], "replayed": hands - 3}
    args = {"other": a.other, "hands": hands, "base": "{}", "tables": a.tables, "seed": a.seed,
            "method": "duplicate", "players": 6, "stacks": "even", "profiles": False,
            "resample": 6, "jobs": a.jobs, "deep": False}
    with open(a.save, "w") as f:
        json.dump({"args": args, "tables": {a.tables: per}}, f)
    print(f"{a.tables:9s} base ... [{hands - 3}/{hands} hands differ, problems none]")
    print(f"          the Rust strategy: asked {4 * hands} times, 1 the engine could not "
          f"replay (an example); problems in its hands none")


def cargo(argv) -> None:
    if argv == ["--version"]:
        print("cargo 1.99.0 (fake)")
        return
    hold_or_fail("cargo")
    target = os.environ.get("CARGO_TARGET_DIR") or os.path.join(os.getcwd(), "target")
    os.makedirs(os.path.join(target, "release"), exist_ok=True)
    shutil.copyfile(os.environ["FAKE_G4_MODULE"],
                    os.path.join(target, "release", "libpokerscribe_engine.so"))
    print("   Compiling py v0.1.0 (fake)")


def main() -> None:
    kind, argv = sys.argv[1], sys.argv[2:]
    log(kind, argv)
    {"b0_arena": b0_arena, "compare": compare, "cargo": cargo}[kind](argv)


if __name__ == "__main__":
    main()

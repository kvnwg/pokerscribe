"""Stand-ins for the commands Phase 8's checks run (``tools/phase8_checks/job.py``), for its
tests::

    python fake_checks_tools.py blueprint table-match --strategies BASE,CAND --deals N --seed S
    python fake_checks_tools.py blueprint respond --strategy F --out R --iterations N --seat K --seed T
    python fake_checks_tools.py blueprint respond-value --strategy F --response R --seat K --hands H --seed V
    python fake_checks_tools.py blueprint post-process --strategy F --out O --how HOW
    python fake_checks_tools.py compare <other> <hands> --base B --tables T --seed S --jobs J --save F
    python fake_checks_tools.py cargo --version | build ...

Each prints or writes what the real one does, at once, with figures the test chooses (a file
is named by its basename):

- FAKE_CHECKS_LOG: a file each call appends its tool and arguments to (one JSON line).
- FAKE_CHECKS_ARENA: JSON {"<candidate>:<seed>": [bb/100, se]} for the candidate at one seat
  (default [+3, 0.5]).
- FAKE_CHECKS_TABLES: JSON {"<candidate>:<seed>": bb/100} for the candidate minus the base on
  the held-out tables (default +4), each hand that value plus noise.
- FAKE_CHECKS_BR6: JSON {"<file>:<training seed>": bb/100} for what BR6 wins (default 6 against
  the base, ``strategy-1024000000.bps``, and 5 against anything else), SE 0.5 a seat.
- FAKE_CHECKS_POST_SALT: added to what post-process writes (a variant written again that isn't
  the same bytes).
- FAKE_CHECKS_HOLD: "<command>:<marker>": while the file marker exists, that command deletes it,
  writes its pid to FAKE_CHECKS_PIDS and waits a minute (for a SIGTERM: the job must kill it).
- FAKE_CHECKS_FAIL: "<command>:<marker>": while the file marker exists, that command deletes
  it and exits 3 (it fails once).
- FAKE_CHECKS_MODULE: the real pokerscribe_engine module the fake cargo "builds".
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import sys
import time

BASE = "strategy-1024000000.bps"


def opts(args):
    out, i, rest = {}, 0, []
    while i < len(args):
        if args[i] == "--shared-cards":   # a flag, without a value
            out["shared-cards"] = True
            i += 1
        elif args[i].startswith("--"):
            out[args[i][2:]] = args[i + 1]
            i += 2
        else:
            rest.append(args[i])
            i += 1
    return out, rest


def say(obj):
    print(json.dumps(obj), flush=True)


def env_json(name):
    return json.loads(os.environ.get(name) or "{}")


def hold_or_fail(command):
    spec = os.environ.get("FAKE_CHECKS_FAIL", "")
    if spec:
        name, marker = spec.split(":", 1)
        if name == command and os.path.exists(marker):
            os.unlink(marker)
            print(f"fake: {command} fails", file=sys.stderr)
            sys.exit(3)
    spec = os.environ.get("FAKE_CHECKS_HOLD", "")
    if spec:
        name, marker = spec.split(":", 1)
        if name == command and os.path.exists(marker):
            os.unlink(marker)
            with open(os.environ["FAKE_CHECKS_PIDS"], "w") as f:
                json.dump([os.getpid()], f)
            time.sleep(60)


def table_match(o):
    base, cand = [os.path.basename(p) for p in o["strategies"].split(",")]
    for p in o["strategies"].split(","):
        if not os.path.exists(p):
            sys.exit(1)
    deals, seed = int(o["deals"]), int(o["seed"])
    bb, se = env_json("FAKE_CHECKS_ARENA").get(f"{cand}:{seed}", [3.0, 0.5])
    one = {"index": 1, "agent": cand, "hands": deals * 6, "illegal_actions": 0,
           "bb_per_100": bb, "se": se,
           "aivat": {"bb_per_100": bb + 0.1, "se": se / 2, "minus_main": 0.1,
                     "minus_main_se": 0.2, "se_ratio": 0.5, "corrected_decisions": 10,
                     "unknown_decisions": 0, "unexplained_decisions": 0}}
    five = {"index": 0, "agent": base, "hands": deals * 30, "illegal_actions": 0,
            "bb_per_100": -bb / 5, "se": se / 5}
    say({"command": "table-match", "strategies": o["strategies"].split(","), "load_seconds": 0.1,
         "report": {"deals": deals, "config": {"seed": seed, "lineup": [1, 0, 0, 0, 0, 0],
                                               "deals": deals},
                    "results": [five, one],
                    "timing": {"hands_per_second": 1e5, "seconds": 0.01, "threads": 8}}})


def respond(o):
    with open(o["out"], "w") as f:
        f.write(f"response to {os.path.basename(o['strategy'])}\n")
    say({"command": "respond", "strategy": o["strategy"], "response": o["out"],
         "seat": int(o["seat"]), "seed": int(o["seed"]), "iterations": int(o["iterations"]),
         "train_seconds": 0.01, "value": None, "peak_resident_bytes": 1000})


def respond_value(o):
    if not os.path.exists(o["response"]):
        sys.exit(1)
    name = os.path.basename(o["strategy"])
    seat, seed = int(o["seat"]), int(o["seed"])
    figures = env_json("FAKE_CHECKS_BR6")
    default = 6.0 if name == BASE else 5.0
    bb = figures.get(f"{name}:{train_seed_of(seed)}", default)
    say({"command": "respond-value", "seat": seat,
         "value": {"hands": int(o["hands"]), "bb_per_100": bb + 0.01 * seat, "std_err": 0.5}})


def train_seed_of(value_seed: int) -> str:
    """The tests' configs give value seeds V + K from training seeds T as V = T + 100."""
    return str(value_seed - value_seed % 50 + 1 - 100)


def post_process(o):
    with open(o["strategy"], "rb") as f:
        data = f.read()
    salt = os.environ.get("FAKE_CHECKS_POST_SALT", "")
    body = hashlib.sha256(data + o["how"].encode() + salt.encode()).hexdigest()
    with open(o["out"], "w") as f:
        f.write(f"{o['how']} {body}\n")
    say({"command": "post-process", "strategy": o["strategy"], "out": o["out"], "how": o["how"],
         "visited": 1000, "changed": 400, "mean_moved": 0.01,
         "by_street": [{"street": s, "visited": 250, "changed": 100, "mean_moved": 0.01}
                       for s in ("preflop", "flop", "turn", "river")]})


def blueprint(argv):
    command, rest = argv[0], argv[1:]
    o, _ = opts(rest)
    hold_or_fail(command)
    {"table-match": table_match, "respond": respond, "respond-value": respond_value,
     "post-process": post_process}[command](o)


def compare(argv):
    o, rest = opts(argv)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    assert o.get("shared-cards") is True, "no --shared-cards"
    other, hands = rest[0], int(rest[1])
    hold_or_fail("compare")
    hands += (-hands) % 6
    seed, table = int(o["seed"]), o["tables"]
    cand = os.path.basename(other.split(":", 1)[1])
    mean = env_json("FAKE_CHECKS_TABLES").get(f"{cand}:{seed}", 4.0)
    rng = random.Random(f"{table}:{seed}:{cand}")
    resampled = [mean / 100 + rng.gauss(0, 0.01) for _ in range(hands)]
    diffs = [x + rng.gauss(0, 0.01) for x in resampled]
    per = {"diffs": diffs, "adjusted": diffs, "decks": [k // 6 for k in range(hands)],
           "resampled": resampled, "resampled_raw": diffs, "base": [0.1] * hands,
           "other": [0.1 + x for x in diffs], "replayed": hands // 5}
    args = {"other": other, "hands": hands, "base": o["base"], "tables": table, "seed": seed,
            "method": "duplicate", "players": 6, "stacks": "even", "profiles": False,
            "resample": 6, "jobs": int(o["jobs"]), "deep": False}
    with open(o["save"], "w") as f:
        json.dump({"args": args, "tables": {table: per}}, f)
    print(f"{table:9s} base ... [{hands // 5}/{hands} hands differ, problems none]")


def cargo(argv):
    if argv == ["--version"]:
        print("cargo 1.99.0 (fake)")
        return
    target = os.environ.get("CARGO_TARGET_DIR") or os.path.join(os.getcwd(), "target")
    os.makedirs(os.path.join(target, "release"), exist_ok=True)
    shutil.copyfile(os.environ["FAKE_CHECKS_MODULE"],
                    os.path.join(target, "release", "libpokerscribe_engine.so"))


def main():
    kind, argv = sys.argv[1], sys.argv[2:]
    path = os.environ.get("FAKE_CHECKS_LOG")
    if path:
        with open(path, "a") as f:
            f.write(json.dumps({"tool": kind, "argv": argv}) + "\n")
    {"blueprint": blueprint, "compare": compare, "cargo": cargo}[kind](argv)


if __name__ == "__main__":
    main()

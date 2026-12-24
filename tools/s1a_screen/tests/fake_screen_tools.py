"""Stand-ins for the commands the S1a repair screen runs (``tools/s1a_screen/job.py``), for its
tests::

    python fake_screen_tools.py blueprint post-process --strategy F --out O --how HOW
    python fake_screen_tools.py blueprint table-match --strategies BASE,ARM[?read=R] --deals N --seed S ...
    python fake_screen_tools.py blueprint latency record --agents A,... --out F ...
    python fake_screen_tools.py blueprint latency run --agent A --sets F --out R ...
    python fake_screen_tools.py lbr6 --against blueprint:F[?read=R] --deals N --seed S --out R --deal-rows C ...
    python fake_screen_tools.py compare <other> <hands> --base B --tables T --seed S --jobs J --save F
    python fake_screen_tools.py cargo --version | build ... -p py|lbr6 ...

Each prints or writes what the real one does, at once, with figures the test chooses. An
agent is named by its file's basename and its read rules (``strategy.bps?read=last-node``):

- FAKE_SCREEN_LOG: a file each call appends its tool and arguments to (one JSON line).
- FAKE_SCREEN_TABLES: JSON {"<agent>": bb/100} for the agent minus the base on every table
  (default 0), each hand that value plus noise.
- FAKE_SCREEN_ARENA: JSON {"<agent>": [bb/100, se]} for the agent at one seat (default [0, 0.5]).
- FAKE_SCREEN_LBR6: JSON {"<agent>": bb/100} for what LBR6 wins (default 100), each deal that
  value plus noise shared by every agent on the same deal (so the readings pair).
- FAKE_SCREEN_POST_SALT: added to what post-process writes (a file written again that isn't the
  same bytes).
- FAKE_SCREEN_HOLD: "<tool>:<marker>": while the file marker exists, that tool deletes it, writes
  its pid to FAKE_SCREEN_PIDS and waits a minute (for a SIGTERM: the job must kill it).
- FAKE_SCREEN_FAIL: "<tool>:<marker>": while the file marker exists, that tool deletes it and
  exits 3 (it fails once).
- FAKE_SCREEN_MODULE: the real pokerscribe_engine module the fake cargo "builds".
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import shutil
import sys
import time

HERE = os.path.abspath(__file__)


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


def short(name: str) -> str:
    """``blueprint:/x/y.bps?tables=..&read=R&map=1`` or ``/x/y.bps?read=R``: ``y.bps?read=R``."""
    name = name.split("blueprint:", 1)[-1]
    path, _, query = name.partition("?")
    read = [q for q in query.split("&") if q.startswith("read=")]
    if not os.path.exists(path):
        print(f"fake: no file {path}", file=sys.stderr)
        sys.exit(1)
    return os.path.basename(path) + (f"?{read[0]}" if read else "")


def hold_or_fail(tool):
    spec = os.environ.get("FAKE_SCREEN_FAIL", "")
    if spec:
        name, marker = spec.split(":", 1)
        if name == tool and os.path.exists(marker):
            os.unlink(marker)
            print(f"fake: {tool} fails", file=sys.stderr)
            sys.exit(3)
    spec = os.environ.get("FAKE_SCREEN_HOLD", "")
    if spec:
        name, marker = spec.split(":", 1)
        if name == tool and os.path.exists(marker):
            os.unlink(marker)
            with open(os.environ["FAKE_SCREEN_PIDS"], "w") as f:
                json.dump([os.getpid()], f)
            time.sleep(60)


def post_process(o):
    with open(o["strategy"], "rb") as f:
        data = f.read()
    salt = os.environ.get("FAKE_SCREEN_POST_SALT", "")
    body = hashlib.sha256(data + o["how"].encode() + salt.encode()).hexdigest()
    with open(o["out"], "w") as f:
        f.write(f"{o['how']} {body}\n")
    say({"command": "post-process", "strategy": o["strategy"], "out": o["out"], "how": o["how"],
         "visited": 1000, "changed": 400, "mean_moved": 0.01,
         "by_street": [{"street": s, "visited": 250, "changed": 100, "mean_moved": 0.01}
                       for s in ("preflop", "flop", "turn", "river")]})


def table_match(o):
    base, arm = [short(x) for x in o["strategies"].split(",")]
    deals, seed = int(o["deals"]), int(o["seed"])
    bb, se = env_json("FAKE_SCREEN_ARENA").get(arm, [0.0, 0.5])
    one = {"index": 1, "agent": f"1:{arm}", "hands": deals * 6, "illegal_actions": 0,
           "bb_per_100": bb, "se": se,
           "aivat": {"bb_per_100": bb + 0.1, "se": se / 2, "minus_main": 0.1,
                     "minus_main_se": 0.2, "se_ratio": 0.5, "corrected_decisions": 10,
                     "unknown_decisions": 0, "unexplained_decisions": 0}}
    five = {"index": 0, "agent": f"0:{base}", "hands": deals * 30, "illegal_actions": 0,
            "bb_per_100": -bb / 5, "se": se / 5}
    files = [x.split("?")[0] for x in (base, arm)]
    say({"command": "table-match", "strategies": o["strategies"].split(","), "load_seconds": 0.1,
         "report": {"deals": deals, "config": {"seed": seed, "lineup": [1, 0, 0, 0, 0, 0],
                                               "deals": deals},
                    "results": [five, one],
                    "timing": {"hands_per_second": 1e5, "seconds": 0.01, "threads": 8}},
         "off_tree": [{"file": files[0], "read": None, "decisions": 500,
                       "off_tree_share": 0.05},
                      {"file": files[1], "read": (arm.split("read=") + [None])[1],
                       "decisions": 100, "off_tree_share": 0.01}]})


def latency(argv):
    cmd, rest = argv[0], argv[1:]
    o, _ = opts(rest)
    if cmd == "record":
        for a in o["agents"].split(","):
            if a.startswith("blueprint:"):
                short(a)
        with open(o["out"], "w") as f:
            json.dump({"description": "fake", "points": [{"id": f"p{k}"} for k in range(30)]}, f)
        return
    short(o["agent"])
    with open(o["sets"]) as f:
        n = len(json.load(f)["points"])
    report = {"run": {"agent": o["agent"], "guard_ms": float(o["deadline-ms"]) - 500.0,
                      "init_ms": 3.0},
              "groups": {"all": {"n": n, "median_ms": 0.1, "p95_ms": 0.2, "p99_ms": 0.3,
                                 "max_ms": 0.9, "fallbacks": 0, "deadline_violations": 0}}}
    with open(o["out"], "w") as f:
        json.dump(report, f)


def blueprint(argv):
    command, rest = argv[0], argv[1:]
    hold_or_fail(command)
    if command == "latency":
        latency(rest)
        return
    o, _ = opts(rest)
    {"table-match": table_match, "post-process": post_process}[command](o)


def lbr6(argv):
    o, _ = opts(argv)
    hold_or_fail("lbr6")
    agent = short(o["against"])
    deals, seed = int(o["deals"]), int(o["seed"])
    win = env_json("FAKE_SCREEN_LBR6").get(agent, 100.0)
    shared = random.Random(seed)
    own = random.Random(f"{seed}:{agent}")
    rows, eq, a6 = [], [], []
    for d in range(deals):
        noise = shared.gauss(0, 300)
        e = (win + noise + own.gauss(0, 30)) * 6          # chips, 6 hands, 100-chip blind
        x = (win + noise / 2 + own.gauss(0, 30)) * 6
        rows.append(f"{d},6,{e},{e},{x},6")
        eq.append(e / 6)
        a6.append(x / 6)

    def fig(xs):
        m = sum(xs) / len(xs)
        return {"bb_per_100": m, "se": 1.0}
    report = {"settings": {"name": o["settings"]}, "against": [o["against"]], "deals": deals,
              "seed": seed, "hands": 6 * deals, "all_in_equity": fig(eq), "a6": fig(a6),
              "illegal_lbr6": 0, "illegal_opponents": 0, "hands_per_second": 10.0,
              "seconds": 0.01}
    with open(o["out"], "w") as f:
        json.dump(report, f)
    with open(o["deal-rows"], "w") as f:
        f.write("deal,hands,actual,all_in_equity,a6,averaged\n" + "\n".join(rows) + "\n")
    print(f"LBR6 wide-t against {agent}: fake")


def compare(argv):
    o, rest = opts(argv)
    # A finished run: compare.py must deal the cards it had (--shared-cards), or it is another run.
    assert o.get("shared-cards") is True, "no --shared-cards"
    other, hands = rest[0], int(rest[1])
    hold_or_fail("compare")
    hands += (-hands) % 6
    seed, table = int(o["seed"]), o["tables"]
    agent = short(other)
    short(o["base"])
    mean = env_json("FAKE_SCREEN_TABLES").get(agent, 0.0)
    rng = random.Random(f"{table}:{seed}:{agent}")
    resampled = [mean / 100 + rng.gauss(0, 0.05) for _ in range(hands)]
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
    package = argv[argv.index("-p") + 1]
    if package == "py":
        shutil.copyfile(os.environ["FAKE_SCREEN_MODULE"],
                        os.path.join(target, "release", "libpokerscribe_engine.so"))
    elif package == "lbr6":
        with open(os.path.join(target, "release", "lbr6"), "w") as f:
            f.write(f"#!/bin/sh\nexec {sys.executable} {HERE} lbr6 \"$@\"\n")
    else:
        sys.exit(f"fake cargo: no package {package}")


def main():
    kind, argv = sys.argv[1], sys.argv[2:]
    path = os.environ.get("FAKE_SCREEN_LOG")
    if path:
        with open(path, "a") as f:
            f.write(json.dumps({"tool": kind, "argv": argv}) + "\n")
    {"blueprint": blueprint, "lbr6": lbr6, "compare": compare, "cargo": cargo}[kind](argv)


if __name__ == "__main__":
    main()

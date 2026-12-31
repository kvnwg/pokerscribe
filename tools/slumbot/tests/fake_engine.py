"""A stand-in for the ``search`` binary in the job's tests: the commands ``tools/slumbot/job.py``
runs, with made-up but repeatable results.

- ``--config F --checkpoint-dir D [--resume]``: the leaf table job. FAKE_PARTS parts are
  expected (default 3); FAKE_GOOD_PARTS of the ones on the disk match (default all). With all
  of them there and good it writes the table file; otherwise it starts building (it sleeps).
  With ``"start": "flop"`` (the preflop tables) FAKE_PF_PARTS parts (default 2) are built, one
  progress line each (FAKE_PF_SLOW seconds of sleep each), then the ``.pfleaf`` file.
- Every command that plays the search agent finds its tables beside ``--strategy`` as
  ``search`` does: without ``<strategy>.leaf`` (and no ``--leaf``) it plays differently; with
  ``--preflop on`` and no ``<strategy>.pfleaf`` it fails; an unknown ``--preflop-*`` option is
  refused.
- ``match``: a match report on --out, its numbers drawn from the seed, the deals, the opponent
  and the agent's options. Options named in FAKE_NEUTRAL (comma-separated flags, each with its
  value) don't change the play; any other changes it. With ``--b-leaf-values f16`` side B (H)
  wins FAKE_F16_EDGE bb/100 (default -0.5) with an AIVAT SE of FAKE_F16_SE (default 1.0); with
  ``--b-method`` or ``--b-precision`` (a no-worse check's H), FAKE_H_EDGE and FAKE_H_SE (the
  same defaults).
  ``--shared-randomness 1`` is in the report's config. The AIVAT figures move in the 13th digit
  from one run to the next, as a re-solve's do. FAKE_SLOW seconds of sleep first.
- ``bench``: a bench report on --out and stdout, drawn from the agent's options; its mean
  exploitability moves in the 16th digit from one run to the next. It says how the tables are
  held (``--leaf-values``) and its peak memory, as PR #60's build does, and the solves' update
  rule (``--method``, as A3(b) of IDEAS.md added) and storage (``--precision``, A3(a)).
  FAKE_BENCH_CHANGE adds an iteration to the flop's mean (a change of play).
- FAKE_OLD_ENGINE: a build without PR #60 (no ``leaf_values``, ``method`` or ``precision`` in
  the bench, shared randomness and ``--b-leaf-values`` ignored, decisions 3.7 times as slow on
  the flop). FAKE_NO_PRECISION: a build without A3(a), which ignores ``--precision`` (as
  ``search`` ignores an option it doesn't know) and doesn't report it.
- ``lbr``: a summary line on stdout and a deals file on --out. ``--preflop on`` makes LBR win
  250 bb/100 less, ``--leaf-values f16`` FAKE_F16_LBR bb/100 more (default 0), and
  ``--method`` or ``--precision`` FAKE_H_LBR more (default 0).
- ``compare A B``: the paired difference of two LBR deals files; deals files of different
  seeds are refused (status 101, as the engine's panic), as the engine refuses other deals.
- ``serve``: ``search serve``'s protocol with a simple policy that can go all in.
"""
from __future__ import annotations

import hashlib
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(HERE))))

from tools.slumbot.protocol import parse_action  # noqa: E402

PLAY_NEUTRAL_ALWAYS = {"--out", "--threads", "--leaf", "--strategy", "--tables"}


def opts(args):
    out, i = {}, 0
    while i < len(args):
        if args[i].startswith("--"):
            out[args[i]] = args[i + 1] if i + 1 < len(args) else ""
            i += 2
        else:
            i += 1
    return out


def rng_for(*parts) -> random.Random:
    return random.Random(hashlib.sha256(repr(parts).encode()).hexdigest())


def flop_leaf(cfg, d, args) -> int:
    parts = int(os.environ.get("FAKE_PF_PARTS", "2"))
    names = [f"part-{k:05d}.leafpart" for k in range(parts)]
    have = sum(os.path.exists(os.path.join(d, n)) for n in names)
    with open(os.path.join(d, "leaf.ckpt"), "w") as f:
        f.write("{}")
    print(json.dumps({"event": "resumed" if "--resume" in args else "started", "start": "flop",
                      "parts": parts, "parts_done": have, "iterations": 0}), flush=True)
    for k, n in enumerate(names):
        if os.path.exists(os.path.join(d, n)):
            continue
        time.sleep(float(os.environ.get("FAKE_PF_SLOW", "0")))
        tmp = os.path.join(d, n + ".tmp")
        with open(tmp, "wb") as f:
            f.write(b"flop part")
        os.replace(tmp, os.path.join(d, n))
        print(json.dumps({"iterations": k + 1, "part": k}), flush=True)
    with open(os.path.join(d, cfg["out"]), "w") as f:
        f.write("fake preflop leaf table\n")
    print(json.dumps({"event": "done", "iterations": parts}), flush=True)
    return 0


def leaf(args) -> int:
    o = opts(args)
    with open(o["--config"], encoding="utf-8") as f:
        cfg = json.load(f)
    d = o["--checkpoint-dir"]
    if cfg.get("start") == "flop":
        assert cfg["out"].endswith(".pfleaf"), cfg["out"]
        return flop_leaf(cfg, d, args)
    assert cfg["out"].endswith(".leaf"), cfg["out"]
    parts = int(os.environ.get("FAKE_PARTS", "3"))
    have = len([n for n in os.listdir(d) if n.startswith("part-") and n.endswith(".leafpart")])
    good = min(have, int(os.environ.get("FAKE_GOOD_PARTS", str(have))))
    with open(os.path.join(d, "leaf.ckpt"), "w") as f:
        f.write("{}")
    print(json.dumps({"event": "resumed" if "--resume" in args else "started",
                      "parts": parts, "parts_done": good, "iterations": 0}), flush=True)
    if good < parts:
        time.sleep(60)
        return 0
    with open(os.path.join(d, cfg["out"]), "w") as f:
        f.write("fake leaf table\n")
    print(json.dumps({"event": "done", "iterations": 1}), flush=True)
    return 0


PREFLOP = {"--preflop", "--preflop-trigger", "--preflop-target", "--preflop-iterations"}


def check_tables(args) -> None:
    """As ``search`` loads the agent: the preflop options checked, and with ``--preflop on``
    (either side) the preflop tables beside the strategy file, or an error."""
    o = opts(args)
    for k in o:
        bare = "--" + k[4:] if k.startswith("--b-") else k
        if bare.startswith("--preflop") and bare not in PREFLOP:
            print(f"{k}: the preflop search's options are --preflop on|off, ...", file=sys.stderr)
            sys.exit(101)
    a_on = o.get("--preflop") == "on"
    b_on = o.get("--b-preflop", o.get("--preflop")) == "on"
    strategy = o.get("--strategy")
    if (a_on or b_on) and strategy and not os.path.exists(strategy + ".pfleaf"):
        print(f"{strategy}.pfleaf: the preflop search is on and needs these preflop leaf tables",
              file=sys.stderr)
        sys.exit(1)


def play_key(args):
    check_tables(args)
    neutral = set(PLAY_NEUTRAL_ALWAYS)
    neutral |= {f for f in os.environ.get("FAKE_NEUTRAL", "").split(",") if f}
    neutral |= {"--b-" + f[2:] for f in list(neutral) if f.startswith("--")}
    o = opts(args)
    key = sorted((k, v) for k, v in o.items() if k not in neutral)
    # No --leaf and no <strategy>.leaf: the agent plays without leaf tables, so differently.
    strategy = o.get("--strategy")
    if strategy and "--leaf" not in o and not os.path.exists(strategy + ".leaf"):
        key.append(("tables", "none"))
    return key


def old_engine() -> bool:
    return bool(os.environ.get("FAKE_OLD_ENGINE"))


H_OPTIONS = ("--method", "--precision")     # a no-worse check's options in the tests


def side_b_knobs(o):
    """H's knobs when side B is H: ``FAKE_F16_`` for f16 leaf values (which a build without
    PR #60 ignores), ``FAKE_H_`` for a no-worse check's options; else None."""
    if o.get("--b-leaf-values") == "f16" and not old_engine():
        return "FAKE_F16_"
    if any("--b-" + k[2:] in o for k in H_OPTIONS):
        return "FAKE_H_"
    return None


def match(args) -> int:
    time.sleep(float(os.environ.get("FAKE_SLOW", "0")))
    o = opts(args)
    deals, seed = int(o["--deals"]), int(o["--seed"])
    against = o.get("--against", "blueprint")
    r = rng_for("match", play_key(args))
    jitter = (1 + os.getpid() % 9973) * 1e-13     # AIVAT's last bits: another in every process. The clock's last digits, which stood here, were the same twice once in a thousand runs
    knobs = side_b_knobs(o)
    h_edge = float(os.environ.get(f"{knobs}EDGE", "-0.5")) if knobs else 0.0

    def result(name, sign):
        m = r.uniform(-20, 40) * sign
        if knobs:
            m = -h_edge * sign
        return {"agent": name, "hands": 2 * deals, "illegal_actions": 0,
                "actual_bb_per_100": m + 1.5, "actual_se": 24.0, "bb_per_100": m,
                "se": 23.5, "plain_se": 27.9,
                "by_seat": [{"seat": 0, "position": "BTN/SB", "hands": deals,
                             "bb_per_100": m + 10, "se": 36.0},
                            {"seat": 1, "position": "BB", "hands": deals,
                             "bb_per_100": m - 10, "se": 41.0}],
                "aivat": {"bb_per_100": m * 0.9 + jitter,
                          "se": float(os.environ.get(f"{knobs}SE", "1.0")) if knobs else 13.6,
                          "minus_main": 1.0, "minus_main_se": 18.0,
                          "corrected_decisions": 9917, "unknown_decisions": 0,
                          "unexplained_decisions": 0}}

    b = "search-b" if against == "search" else "blueprint"
    seconds = 20.0 if old_engine() else 10.0
    rep = {"format": "pokerscribe-arena/1", "agents": ["search", b], "deals": deals,
           "hands": 2 * deals,
           "config": {"seed": seed, "deals": deals, "stack": 20000, "small_blind": 50,
                      "big_blind": 100, "duplicate": True, "all_in_equity": True,
                      "max_runouts": 10000, "threads": int(o.get("--threads", "4")),
                      "shared_randomness": o.get("--shared-randomness") == "1"
                      and not old_engine()},
           "results": [result("search", 1), result(b, -1)],
           "timing": {"seconds": seconds, "threads": 64,
                      "hands_per_second": 2 * deals / seconds}}
    with open(o["--out"], "w", encoding="utf-8") as f:
        json.dump(rep, f)
    print("search +x bb/100")
    return 0


def bench(args) -> int:
    o = opts(args)
    r = rng_for("bench", play_key(args), o["--hands"], o["--seed"])
    slow = 3.7 if old_engine() else 1.0
    rep = {"hands": int(o["--hands"]), "seed": int(o["--seed"]),
           "threads": int(o.get("--threads", "4")), "decisions": 502, "seconds": 600 * slow}
    for street in ("preflop", "flop", "turn", "river"):
        solved = street != "preflop"
        ms = r.uniform(100, 5000) * (slow if street == "flop" else 1.0)
        rep[street] = {"decisions": r.randint(50, 200), "solves": r.randint(40, 120) if solved
                       else 0, "resolves": 0,
                       "mean_combos": r.uniform(600, 900) if solved else None,
                       "mean_exploitability": r.uniform(0.004, 0.02)
                       + (time.time_ns() % 1000) * 1e-16 if solved else None,
                       "mean_iterations": r.uniform(100, 300) if solved else None,
                       "mean_solver_nodes": r.uniform(70, 14000) if solved else None,
                       "decision_ms_p50": ms / 3, "decision_ms_p95": ms,
                       "decision_ms_max": ms * 1.3,
                       "solve_ms_p50": ms / 3 if solved else None,
                       "solve_ms_p95": ms if solved else None,
                       "solve_ms_max": ms * 1.3 if solved else None}
    if os.environ.get("FAKE_BENCH_CHANGE"):
        rep["flop"]["mean_iterations"] += 1
    if not old_engine():
        values = o.get("--leaf-values", "f32")
        rep["leaf_values"] = values
        rep["method"] = {"family": o.get("--method", "dcfr"), "alpha": 1.5, "beta": 0.0,
                         "gamma": 2.0}
        rep["leaf_value_bytes"] = 22192640000 // (2 if values == "f16" else 1)
        rep["peak_resident_bytes"] = rep["leaf_value_bytes"] + 8 * 10 ** 9
        if not os.environ.get("FAKE_NO_PRECISION"):
            rep["precision"] = o.get("--precision", "f64")
    text = json.dumps(rep, indent=2)
    with open(o["--out"], "w", encoding="utf-8") as f:
        f.write(text)
    print(text)
    return 0


def lbr_x(seed: int) -> float:
    """LBR's result against the gate agent on ``seed`` (a deals file holds it)."""
    return rng_for("lbr", seed).uniform(400, 500)


def lbr(args) -> int:
    time.sleep(float(os.environ.get("FAKE_SLOW", "0")))
    o = opts(args)
    seed = int(o["--seed"])
    check_tables(args)
    x = lbr_x(seed)
    if o.get("--preflop") == "on":
        x -= 250
    if o.get("--leaf-values") == "f16":
        x += float(os.environ.get("FAKE_F16_LBR", "0"))
    if any(k in o for k in H_OPTIONS):
        x += float(os.environ.get("FAKE_H_LBR", "0"))
    with open(o["--out"], "w", encoding="utf-8") as f:
        json.dump({"x": x, "se": 90.0, "seed": seed}, f)
    print(json.dumps({"agent": "search", "hands": int(o["--hands"]), "lbr_bb_per_100": x,
                      "se": 90.0, "seed": seed, "setting": o["--setting"]}))
    return 0


def compare(args) -> int:
    a, b = (json.load(open(p, encoding="utf-8")) for p in args[:2])
    if a.get("seed") != b.get("seed"):     # as the engine's Deals::minus refuses them
        print("the two matches were not played on the same deals", file=sys.stderr)
        return 101
    d = a["x"] - b["x"]
    print(json.dumps({"a_bb_per_100": a["x"], "b_bb_per_100": b["x"], "a_minus_b": d,
                      "se": 60.0, "z": d / 60.0, "a_se": 90.0, "b_se": 90.0}))
    return 0


def slumbot_string(codes):
    s = ""
    for code in codes:
        before = parse_action(s)
        s += "b" + code[1:] if code.startswith("r") else code
        h = parse_action(s)
        if h.over and h.all_in:
            s += "/" * (3 - before.street)
        elif not h.over and h.street > before.street:
            s += "/"
    return s


def serve(args) -> int:
    o = opts(args)
    play_key(args)
    print("fake serve: ready", file=sys.stderr, flush=True)
    for line in sys.stdin:
        try:
            req = json.loads(line)
        except ValueError:
            print(json.dumps({"error": "not JSON"}), flush=True)
            continue
        cmd = req.get("cmd")
        if cmd == "info":
            ans = {"agent": "search", "stack": 20000, "args": args,
                   "settings": {"threads": int(o.get("--threads", "4"))}}
        elif cmd == "new_hand":
            ans = {"ok": True}
        elif cmd == "act":
            h = parse_action(slumbot_string(req["actions"]))
            if h.over or h.to_act != req["seat"]:
                ans = {"error": f"not seat {req['seat']}'s turn"}
            else:
                b = h.raise_bounds()
                if h.can_check():
                    probs = [["k", 0.7]] + ([[f"r{b[0]}", 0.3]] if b else [])
                elif h.street == 0 and b:
                    probs = [["c", 0.55], ["f", 0.1], [f"r{b[0]}", 0.2], [f"r{b[1]}", 0.15]]
                else:
                    probs = [["c", 0.8], ["f", 0.2]]
                ans = {"probs": probs, "ms": 1.0, "street": h.street}
        elif cmd == "equity":
            h = parse_action(slumbot_string(req["actions"]))
            if h.over and h.all_in and h.streets and len(req["board"]) == 5:
                x = float(int(req.get("seed", 0)) % 7 - 3) * 1000.0
                ans = {"equity": [x, -x]}
            else:
                ans = {"equity": None}
        else:
            ans = {"error": f"unknown cmd {cmd!r}"}
        print(json.dumps(ans), flush=True)
    return 0


def main(argv) -> int:
    if argv and argv[0] == "--config":
        return leaf(argv)
    cmd, rest = argv[0], argv[1:]
    return {"match": match, "bench": bench, "lbr": lbr, "compare": compare,
            "serve": serve}[cmd](rest)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

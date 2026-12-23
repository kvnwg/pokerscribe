"""The standard battery (the roadmap of 2 Dec 2026, S0-min item 2): one command that measures any
agent the same way and writes its leaderboard row (docs/research/leaderboard.csv).

    python tools/battery.py blueprint:six.bps --version "Mark 3" --players 6
    python tools/battery.py blueprint:six.bps --version "Mark 3" --players 6 --repeat --out runs/m3
    python tools/battery.py lbr-call --version smoke --deals 4 --hands 12 --no-row   # a quick try

Three slots, each with the seeds the registry gives it (docs/research/seeds.json, tools/seeds.py;
never chosen here):

1. **B0 in the arena** (`tools/b0_arena.py`): six-max, the agent at one place among five B0
   (Phase 8's judged lineup); heads-up, the agent against B0. Duplicate deals, the plain figure
   (all-in equity), bb/100 with its SE; AIVAT beside it where the agents report their chances.
   Seeds `battery-b0-arena`, one a process.
2. **The held-out tables** (`tools/compare.py`): the agent minus B0 in the app's seat at the
   four held-out tables (`simulate.HELD_OUT_TABLES`, the development set of section 2.6),
   duplicate deals, "replayed 6 times", each table on its own cards, pooled with each deck of
   each table one unit.
   Seed `battery-heldout`. Only for an agent `tools/compare.py` can seat (a Rust strategy,
   `blueprint:<file>` or LBR's chumps, or B0 with `--variant`) at 100 big blinds; otherwise the
   slot says why it is empty.
3. **LBR6** (`engine/crates/lbr6`, its program `lbr6`): six-max local best response against the
   agent at every other seat, duplicate deals with the seats rotated, the all-in equity figure
   with A6 beside it. A lower bound on what the agent loses to a best response (the robustness
   board). Setting `fcpa6` by default (LBR6 plays the agent's own strategy before the flop, then
   fold, check or call, pot or all in); `--lbr6 wide-t` for LBR6-wide-T, the training grid's
   exploiter (section 2.6), reported like any other figure. Seed `battery-lbr6`. It reads table
   blueprints (`blueprint:<file>`), LBR's chumps and the arena's bots; for B0 and the search
   agents the slot says why it is empty (lbr6's README, "Any agent"). It runs first: it is
   cheap with fcpa6, and an agent LBR6 can't read stops the battery before the long slots.

   **LBR6-wide-H is never part of the battery's routine** (section 2.6: the held-out grid is
   kept for gates). `--lbr6 wide-h` is refused unless `--gate NAME` names a gate registered
   beforehand in the seed registry (an allocation named `gate-...`), whose seeds it then uses.

`--repeat` plays every slot again on fresh seeds (`...-repeat`; a gate's second seed for
wide-H), reported beside the run, as every judged condition is (section 2.1). The battery measures; it never judges or promotes, and
it never tunes: the held-out tables are for promotion gates and reports only.

Everything goes to `--out` (default a new folder under the system's temporary folder): each
slot's raw output and `battery.json` with every figure. The row is written to the leaderboard
(`--leaderboard`, default docs/research/leaderboard.csv; `--no-row` prints it only), status
"reported", its source the summary file (`--source` to name the copy kept in the repository).
"""
from __future__ import annotations

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile
from typing import Dict, List, Optional, Sequence

TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)

import leaderboard  # noqa: E402
import seeds  # noqa: E402

ARENA, ARENA_REPEAT = "battery-b0-arena", "battery-b0-arena-repeat"
HELDOUT, HELDOUT_REPEAT = "battery-heldout", "battery-heldout-repeat"
LBR6, LBR6_REPEAT = "battery-lbr6", "battery-lbr6-repeat"
DEALS, HANDS = 10_000, 20_004  # G4's sizes: at least 10,000 deals; 20,000 hands rounded to decks
# LBR6's deals, each played once from every seat (120,000 hands six-max): the fcpa6 sizes of
# runs/s0/lbr6.md ("Sizes": 72,000 to 129,000 hands a side for Te = 20 bb/100), about 150
# core-seconds a reading at its projected speed. wide-T plays about 10 hands a second a core
# there, so a wide-T reading at this size is several core-hours: set --lbr6-deals for it.
LBR6_DEALS = 20_000
LBR6_SETTINGS = ("fcpa6", "wide-t", "wide-h")  # the battery's; the lbr6 program has more
LBR6_BIN = os.path.join(os.path.dirname(TOOLS), "engine", "target", "release", "lbr6")
# LBR's chumps as the arena names them (pokerscribe_engine) and as lbr6 does.
LBR_CHUMPS = {"lbr-fold": "fold", "lbr-call": "call", "lbr-jam": "jam",
              "lbr-call-or-raise": "call-or-raise", "lbr-random": "random"}


def held_out_tables() -> List[str]:
    """The development set's tables (section 2.6), as tools/simulate.py defines them."""
    import simulate

    return list(simulate.HELD_OUT_TABLES)


def compare_can_seat(agent: str) -> bool:
    """tools/compare.py seats B0's variants and the Rust strategies pokerscribe_engine.Strategy
    knows ("blueprint:<file>" and LBR's chumps), not the arena's other agents."""
    return agent == "b0" or agent.startswith("blueprint:") or agent.startswith("lbr-")


def lbr6_opponent(agent: str):
    """The agent as lbr6's --against names it, with the tables' directory to pass as --tables
    (None without one), or None and the reason LBR6 can't read it."""
    import simulate

    if agent.startswith("blueprint:"):
        rest = agent[len("blueprint:"):]
        # lbr6 memory-maps a strategy file by default (the same play bit for bit, blueprint::Load):
        # the arena's "?map=1" and "&map=1" have nothing to add.
        rest = re.sub(r"[?&]map=[^?&]*$", "", rest)
        # Read rules (blueprint::ReadRules, "&read=never-all-in+last-node") go with the file, as lbr6 reads them.
        read = re.search(r"[?&]read=([^?&]*)$", rest)
        if read:
            rest = rest[:read.start()]
        path, _, tables = rest.partition("?tables=")
        return ("blueprint:" + path + (f"?read={read.group(1)}" if read else ""), tables or None), None
    if agent in LBR_CHUMPS:
        return (LBR_CHUMPS[agent], None), None
    if agent in simulate.ARENA_BOTS:
        return ("agent:" + agent, None), None
    if agent == "b0":
        return None, ("B0 plays in Python: LBR6 reads it through the arena's interface at 30 to 90 s a "
                      "question, too slow for a reading (engine/crates/lbr6/README.md, \"Any agent\")")
    if agent.startswith("search:"):
        return None, ("lbr6 reads no search agent from its command line yet (the six-max searcher, "
                      "Phase 8b, is not built; engine/crates/lbr6/README.md, \"Any agent\")")
    return None, f"lbr6 can't read {agent}"


def gate_allocation(name: str, reg: Optional[dict] = None):
    """The seeds of a gate registered beforehand (an allocation named gate-...), or None."""
    reg = reg or seeds.load()
    if not name.startswith("gate-"):
        return None
    for al in reg.get("allocations", []):
        if al.get("name") == name:
            return seeds._span(al["seeds"])
    return None


def lbr6_problem(settings: str, gate: Optional[str], repeat: bool = False, reg: Optional[dict] = None):
    """Why the battery refuses this LBR6 setting, or None. LBR6-wide-H runs only inside a gate
    registered beforehand (section 2.6), never in the routine."""
    if settings not in LBR6_SETTINGS:
        return f"--lbr6 {settings}: one of {', '.join(LBR6_SETTINGS)}"
    if settings != "wide-h":
        if gate:
            return "--gate goes with --lbr6 wide-h only"
        return None
    if not gate:
        return ("--lbr6 wide-h is LBR6-wide-H, the held-out grid: it runs only inside a gate registered "
                "beforehand (section 2.6). Name it with --gate gate-...")
    span = gate_allocation(gate, reg)
    if span is None:
        return (f"--gate {gate}: no allocation of that name in the seed registry (a gate is registered "
                f"there, named gate-..., before it is run)")
    if repeat and span[1] == span[0]:
        return f"--gate {gate} --repeat: the gate's allocation has one seed, the repeat needs a second"
    return None


def clustered(values: Sequence[float], units: Sequence) -> dict:
    """Mean and SE in bb/100 with values that share a unit counted as one draw (tools/compare.py's
    summary), with z and the count."""
    import compare

    mean, se = compare.summary(list(values), list(units))
    return {"bb_per_100": mean, "se": se, "z": mean / se if se else None, "hands": len(values)}


def heldout_reading(save: dict) -> dict:
    """tools/compare.py's --save as the battery reads it: each table and the four pooled, on the
    "replayed 6 times" figure (the agent minus B0). Pooled, each deck of each table is one unit:
    each table has its own cards. In a run from before 23 Dec 2026, or one played again with
    --shared-cards, the tables share them and that SE is too small: "pooled" stays as it was
    printed then, and "pooled_by_deck" takes each deck across the tables as one unit."""
    per, values, units = {}, [], []
    for table, t in save["tables"].items():
        per[table] = clustered(t["resampled"], t["decks"])
        values += t["resampled"]
        units += [(table, d) for d in t["decks"]]
    out = {"tables": per, "pooled": clustered(values, units)}
    if save.get("args", {}).get("shared_cards", True):
        out["pooled_by_deck"] = clustered(values, [d for _, d in units])
    return out


def arena_reading(report: dict, agent_index: int) -> dict:
    """tools/b0_arena.py's --out (pooled over processes or not) for the agent at `agent_index`."""
    r = next(x for x in report["results"] if x["index"] == agent_index)
    se = r["se"]
    out = {"agent": r["agent"], "bb_per_100": r["bb_per_100"], "se": se,
           "z": r["bb_per_100"] / se if se else None, "deals": r.get("deals", report.get("deals")),
           "hands": r["hands"], "illegal_actions": r["illegal_actions"]}
    if r.get("aivat"):
        out["aivat"] = {k: r["aivat"].get(k) for k in ("bb_per_100", "se")}
    return out


def run(cmd: List[str], log: str) -> str:
    """Runs a step, its output kept in `log`; a step that fails stops the battery."""
    with open(log, "w") as f:
        p = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, cwd=os.path.dirname(TOOLS))
    with open(log) as f:
        text = f.read()
    if p.returncode != 0:
        raise SystemExit(f"{' '.join(cmd)} exited with status {p.returncode}:\n{text[-2000:]}")
    return text


def b0_slot(a, out: str, name: str) -> dict:
    first, last = seeds.allocation(name)
    if a.processes > last - first + 1:
        raise SystemExit(f"--processes {a.processes}: {name} has {last - first + 1} seeds")
    report = os.path.join(out, f"{name}.json")
    cmd = [sys.executable, os.path.join(TOOLS, "b0_arena.py"), a.agent, "--players", str(a.players),
           "--stack-bb", str(a.stack_bb), "--deals", str(a.deals), "--seed", str(first),
           "--processes", str(a.processes), "--out", report]
    if a.variant:
        cmd += ["--variant", a.variant]
    run(cmd, os.path.join(out, f"{name}.log"))
    with open(report) as f:
        data = json.load(f)
    # B0 holds the places of agent 0; the agent is 1 (b0_arena.py's lineup).
    reading = arena_reading(data, 1)
    reading["seeds"] = [first, first + a.processes - 1]
    reading["lineup"] = "the agent at one place among five B0" if a.players == 6 else (
        "the agent against B0 heads-up" if a.players == 2 else f"the agent among {a.players - 1} B0")
    return reading


def heldout_slot(a, out: str, name: str) -> dict:
    seed, _ = seeds.allocation(name)
    tables = held_out_tables()
    if not compare_can_seat(a.agent):
        return {"skipped": f"tools/compare.py can't seat {a.agent} (a Rust strategy or B0's variant only)"}
    if a.stack_bb != 100:
        return {"skipped": f"tools/compare.py plays 100 big blinds, not {a.stack_bb:g}"}
    save = os.path.join(out, f"{name}.json")
    other = a.variant if a.agent == "b0" else a.agent
    cmd = [sys.executable, os.path.join(TOOLS, "compare.py"), other or "{}", str(a.hands), "--tables", ",".join(tables),
           "--seed", str(seed), "--jobs", str(a.jobs), "--players", str(a.players), "--save", save]
    if a.shared_cards:
        cmd.append("--shared-cards")
    run(cmd, os.path.join(out, f"{name}.log"))
    with open(save) as f:
        data = json.load(f)
    reading = heldout_reading(data)
    reading.update(seed=seed, hands_per_table=data["args"]["hands"])
    return reading


def lbr6_seed(a, repeat: bool = False) -> int:
    """LBR6's seed: the battery's, or a registered gate's for wide-H (its second for the repeat)."""
    if a.lbr6 == "wide-h":
        first, _ = gate_allocation(a.gate)
        return first + 1 if repeat else first
    first, _ = seeds.allocation(LBR6_REPEAT if repeat else LBR6)
    return first


def lbr6_reading(report: dict) -> dict:
    """lbr6's --out as the battery reads it: all-in equity (the main figure), A6 beside it."""
    eq, a6 = report["all_in_equity"], report["a6"]
    return {"settings": report["settings"]["name"], "against": report["against"], "plays": report.get("plays"),
            "bb_per_100": eq["bb_per_100"], "se": eq["se"],
            "a6": {"bb_per_100": a6["bb_per_100"], "se": a6["se"]},
            "a6_minus_all_in_equity": report["a6_minus_all_in_equity"],
            "actual": report["actual"], "deals": report["deals"], "hands": report["hands"],
            "illegal_lbr6": report["illegal_lbr6"], "illegal_opponents": report["illegal_opponents"],
            "seconds": report["seconds"], "approximation": report["approximation"]}


def lbr6_slot(a, out: str, repeat: bool = False) -> dict:
    spec, why = lbr6_opponent(a.agent)
    if spec is None:
        return {"skipped": why}
    against, tables = spec
    seed = lbr6_seed(a, repeat)
    name = (a.gate if a.lbr6 == "wide-h" else LBR6) + ("-repeat" if repeat else "")
    report = os.path.join(out, f"{name}.json")
    cmd = [a.lbr6_bin, "--against", against, "--settings", a.lbr6, "--players", str(a.players),
           "--stack-bb", str(int(a.stack_bb)), "--deals", str(a.lbr6_deals), "--seed", str(seed),
           "--threads", str(a.processes), "--out", report]
    if tables:
        cmd += ["--tables", tables]
    run(cmd, os.path.join(out, f"{name}.log"))
    with open(report) as f:
        reading = lbr6_reading(json.load(f))
    reading["seed"] = seed
    if a.lbr6 == "wide-h":
        reading["gate"] = a.gate
    return reading


def fmt(x: Optional[float]) -> Optional[str]:
    return None if x is None else f"{x:.2f}"


def row_for(a, result: dict, source: str) -> Dict[str, str]:
    """The leaderboard row of a battery result."""
    b0, held = result["b0_arena"], result["heldout"]
    fmt_name = ("heads-up" if a.players == 2 else f"{a.players}-max") + f" {a.stack_bb:g}bb"
    values = dict(version=a.version, agent=a.agent + (f" {a.variant}" if a.variant else ""), format=fmt_name,
                  status="reported", date=a.date, source=source, cost_usd=a.cost_usd)
    values.update(b0_set=f"B0 in the arena ({b0['lineup']}), duplicate, plain figure",
                  b0_bb100=fmt(b0["bb_per_100"]), b0_se=fmt(b0["se"]), b0_deals=b0["deals"],
                  b0_seeds=f"{b0['seeds'][0]}-{b0['seeds'][1]}")
    notes = []
    if "skipped" in held:
        notes.append(f"held-out tables: {held['skipped']}")
    else:
        p = held["pooled"]
        values.update(heldout_set="the four held-out tables, the agent minus B0, replayed 6 times",
                      heldout_bb100=fmt(p["bb_per_100"]), heldout_se=fmt(p["se"]), heldout_hands=p["hands"],
                      heldout_seeds=str(held["seed"]))
        if "pooled_by_deck" in held:
            notes.append(f"the held-out tables share their cards: ± {held['pooled_by_deck']['se']:.2f} with the deck "
                         f"as the unit")
    lbr = result["lbr6"]
    if "skipped" in lbr:
        notes.append(f"LBR6: {lbr['skipped']}")
    else:
        name = {"fcpa6": "LBR6 fcpa6", "wide-t": "LBR6-wide-T", "wide-h": "LBR6-wide-H"}[lbr["settings"]]
        values.update(exploiter=f"{name} (engine/crates/lbr6) at every other seat, all-in equity"
                                + (", playing the agent before the flop" if lbr["settings"] == "fcpa6" else "")
                                + (f", inside the gate {lbr['gate']}" if lbr.get("gate") else ""),
                      exploiter_bb100=fmt(lbr["bb_per_100"]), exploiter_se=fmt(lbr["se"]),
                      exploiter_seeds=str(lbr["seed"]))
        notes.append(f"{name}: A6 {lbr['a6']['bb_per_100']:+.2f} ± {lbr['a6']['se']:.2f}, {lbr['deals']} deals "
                     f"({lbr['hands']} hands), what it wins is a lower bound up to its multiway approximation")
    rep = result.get("repeat")
    if rep:
        rb = rep["b0_arena"]
        notes.append(f"repeat: B0 arena {rb['bb_per_100']:+.2f} ± {rb['se']:.2f} (seeds {rb['seeds'][0]}-{rb['seeds'][1]})")
        if "pooled" in rep["heldout"]:
            rp = rep["heldout"]["pooled"]
            notes.append(f"held-out {rp['bb_per_100']:+.2f} ± {rp['se']:.2f} (seed {rep['heldout']['seed']})")
        if "skipped" not in rep["lbr6"]:
            rl = rep["lbr6"]
            notes.append(f"LBR6 {rl['bb_per_100']:+.2f} ± {rl['se']:.2f} (seed {rl['seed']})")
    values["notes"] = "; ".join(notes)
    return leaderboard.blank_row(**{k: v for k, v in values.items() if v is not None})


def parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("agent", help="a Rust agent as tools/b0_arena.py names it (blueprint:<file>, search:<file>, "
                                  "lbr-call, tag, ...), or b0 with --variant")
    ap.add_argument("--version", required=True, help="the agent version's name on the leaderboard")
    ap.add_argument("--variant", default=None, help="with b0: JSON overrides of advice.TUNING")
    ap.add_argument("--players", type=int, default=6, choices=(2, 6))
    ap.add_argument("--stack-bb", type=float, default=100.0)
    ap.add_argument("--deals", type=int, default=DEALS, help=f"arena deals (default {DEALS:,})")
    ap.add_argument("--hands", type=int, default=HANDS, help=f"hands a held-out table (default {HANDS:,})")
    ap.add_argument("--processes", type=int, default=os.cpu_count() or 1, help="arena processes")
    ap.add_argument("--jobs", type=int, default=os.cpu_count() or 1, help="tools/compare.py's processes")
    ap.add_argument("--repeat", action="store_true", help="also every slot on the repeat seeds")
    ap.add_argument("--shared-cards", action="store_true",
                    help="deal the held-out tables the same cards, as before 23 Dec 2026: only to play a finished run "
                         "again to the same numbers (tools/compare.py)")
    ap.add_argument("--lbr6", default="fcpa6", metavar="SETTINGS",
                    help="LBR6's setting: fcpa6 (default) or wide-t (LBR6-wide-T); wide-h (LBR6-wide-H) only "
                         "with --gate")
    ap.add_argument("--gate", default=None, help="for --lbr6 wide-h only: the gate it runs inside, registered "
                                                 "beforehand in the seed registry (gate-...)")
    ap.add_argument("--lbr6-deals", type=int, default=LBR6_DEALS,
                    help=f"LBR6's deals, each played from every seat (default {LBR6_DEALS:,})")
    ap.add_argument("--lbr6-bin", default=LBR6_BIN, help="the lbr6 program (default: engine's release build)")
    ap.add_argument("--out", default=None, help="folder for every output (default: a new temporary one)")
    ap.add_argument("--leaderboard", default=leaderboard.PATH)
    ap.add_argument("--no-row", action="store_true", help="print the row, don't write it")
    ap.add_argument("--source", default=None, help="the row's source (default the summary file)")
    ap.add_argument("--cost-usd", default=None, help="the measurement's cost (blank by default)")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    return ap


def main(argv=None) -> int:
    ap = parser()
    a = ap.parse_args(argv)
    if a.variant and a.agent != "b0":
        ap.error("--variant goes with the agent b0")
    reg = seeds.load()
    bad = seeds.problems(reg)
    if bad:
        ap.error("the seed registry is not sound: " + "; ".join(bad))
    bad = lbr6_problem(a.lbr6, a.gate, a.repeat, reg)
    if bad:
        ap.error(bad)
    if lbr6_opponent(a.agent)[0] is not None:
        if not float(a.stack_bb).is_integer():
            ap.error(f"--stack-bb {a.stack_bb:g}: lbr6 plays whole big blinds")
        if not os.path.isfile(a.lbr6_bin):
            ap.error(f"{a.lbr6_bin} is not built: cargo build --release --locked --bin lbr6 "
                     f"--manifest-path engine/Cargo.toml")
    out = a.out or tempfile.mkdtemp(prefix="battery.")
    os.makedirs(out, exist_ok=True)
    result = {"format": "pokerscribe-battery/1", "agent": a.agent, "variant": a.variant, "version": a.version,
              "players": a.players, "stack_bb": a.stack_bb, "date": a.date}
    result["lbr6"] = lbr6_slot(a, out)  # first: cheap with fcpa6, and it fails fast
    result["b0_arena"] = b0_slot(a, out, ARENA)
    result["heldout"] = heldout_slot(a, out, HELDOUT)
    if a.repeat:
        result["repeat"] = {"lbr6": lbr6_slot(a, out, repeat=True), "b0_arena": b0_slot(a, out, ARENA_REPEAT),
                            "heldout": heldout_slot(a, out, HELDOUT_REPEAT)}
    summary = os.path.join(out, "battery.json")
    source = a.source or os.path.relpath(summary, leaderboard.ROOT)
    row = row_for(a, result, source)
    result["row"] = row
    with open(summary, "w") as f:
        json.dump(result, f, indent=1)
    b0 = result["b0_arena"]
    print(f"B0 arena: {b0['bb_per_100']:+.2f} ± {b0['se']:.2f} bb/100 over {b0['deals']} deals "
          f"(seeds {b0['seeds'][0]} to {b0['seeds'][1]}), {b0['illegal_actions']} illegal actions")
    held = result["heldout"]
    if "pooled" in held:
        p = held["pooled"]
        print(f"held-out tables: {p['bb_per_100']:+.2f} ± {p['se']:.2f} bb/100 over {p['hands']} hands (seed "
              f"{held['seed']}): " + ", ".join(f"{t} {x['bb_per_100']:+.1f} ± {x['se']:.1f}"
                                                for t, x in held["tables"].items()))
    else:
        print(f"held-out tables: {held['skipped']}")
    lbr = result["lbr6"]
    if "skipped" in lbr:
        print(f"LBR6: {lbr['skipped']}")
    else:
        print(f"LBR6 {lbr['settings']}: {lbr['bb_per_100']:+.2f} ± {lbr['se']:.2f} bb/100 all-in equity, A6 "
              f"{lbr['a6']['bb_per_100']:+.2f} ± {lbr['a6']['se']:.2f}, over {lbr['deals']} deals ({lbr['hands']} "
              f"hands, seed {lbr['seed']}), {lbr['illegal_lbr6'] + lbr['illegal_opponents']} illegal actions")
    print(f"written to {summary}")
    print(leaderboard.to_text([row]), end="")
    if a.no_row:
        return 0
    bad = leaderboard.source_problem(source)
    if bad and os.path.abspath(a.leaderboard) == os.path.abspath(leaderboard.PATH):
        # Every row of the repository's leaderboard cites a file of the repository.
        print(f"row not written: its source {source}: {bad}; keep the summary in the repository "
              f"(--out docs/research/runs/...) or name the copy kept there with --source")
        return 1
    leaderboard.write_row(row, a.leaderboard)
    print(f"row written to {a.leaderboard}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

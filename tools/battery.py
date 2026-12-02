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
   duplicate deals, "replayed 6 times", pooled with each deck of each table one unit, as G4.
   Seed `battery-heldout`. Only for an agent `tools/compare.py` can seat (a Rust strategy,
   `blueprint:<file>` or LBR's chumps, or B0 with `--variant`) at 100 big blinds; otherwise the
   slot says why it is empty.
3. **LBR6**: a stub until S0-min item 3 (S0 - 2) builds it; its seeds are reserved
   (`battery-lbr6`).

`--repeat` plays slots 1 and 2 again on fresh seeds (`...-repeat`), reported beside the run, as
every judged condition is (section 2.1). The battery measures; it never judges or promotes, and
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
LBR6 = "battery-lbr6"
DEALS, HANDS = 10_000, 20_004  # G4's sizes: at least 10,000 deals; 20,000 hands rounded to decks


def held_out_tables() -> List[str]:
    """The development set's tables (section 2.6), as tools/simulate.py defines them."""
    import simulate

    return list(simulate.HELD_OUT_TABLES)


def compare_can_seat(agent: str) -> bool:
    """tools/compare.py seats B0's variants and the Rust strategies pokerscribe_engine.Strategy
    knows ("blueprint:<file>" and LBR's chumps), not the arena's other agents."""
    return agent == "b0" or agent.startswith("blueprint:") or agent.startswith("lbr-")


def clustered(values: Sequence[float], units: Sequence) -> dict:
    """Mean and SE in bb/100 with values that share a unit counted as one draw (tools/compare.py's
    summary), with z and the count."""
    import compare

    mean, se = compare.summary(list(values), list(units))
    return {"bb_per_100": mean, "se": se, "z": mean / se if se else None, "hands": len(values)}


def heldout_reading(save: dict) -> dict:
    """tools/compare.py's --save as the battery reads it: each table and the four pooled, on the
    "replayed 6 times" figure (the agent minus B0)."""
    per, values, units = {}, [], []
    for table, t in save["tables"].items():
        per[table] = clustered(t["resampled"], t["decks"])
        values += t["resampled"]
        units += [(table, d) for d in t["decks"]]
    return {"tables": per, "pooled": clustered(values, units)}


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
    run(cmd, os.path.join(out, f"{name}.log"))
    with open(save) as f:
        data = json.load(f)
    reading = heldout_reading(data)
    reading.update(seed=seed, hands_per_table=data["args"]["hands"])
    return reading


def lbr6_slot() -> dict:
    first, last = seeds.allocation(LBR6)
    return {"skipped": "LBR6 is not built yet (S0-min item 3, S0 - 2)", "seeds_reserved": [first, last]}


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
    notes.append("LBR6: not built yet")
    rep = result.get("repeat")
    if rep:
        rb = rep["b0_arena"]
        notes.append(f"repeat: B0 arena {rb['bb_per_100']:+.2f} ± {rb['se']:.2f} (seeds {rb['seeds'][0]}-{rb['seeds'][1]})")
        if "pooled" in rep["heldout"]:
            rp = rep["heldout"]["pooled"]
            notes.append(f"held-out {rp['bb_per_100']:+.2f} ± {rp['se']:.2f} (seed {rep['heldout']['seed']})")
    values["notes"] = "; ".join(notes)
    return leaderboard.blank_row(**{k: v for k, v in values.items() if v is not None})


def main(argv=None) -> int:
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
    ap.add_argument("--repeat", action="store_true", help="also slots 1 and 2 on the repeat seeds")
    ap.add_argument("--out", default=None, help="folder for every output (default: a new temporary one)")
    ap.add_argument("--leaderboard", default=leaderboard.PATH)
    ap.add_argument("--no-row", action="store_true", help="print the row, don't write it")
    ap.add_argument("--source", default=None, help="the row's source (default the summary file)")
    ap.add_argument("--cost-usd", default=None, help="the measurement's cost (blank by default)")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args(argv)
    if a.variant and a.agent != "b0":
        ap.error("--variant goes with the agent b0")
    bad = seeds.problems(seeds.load())
    if bad:
        ap.error("the seed registry is not sound: " + "; ".join(bad))
    out = a.out or tempfile.mkdtemp(prefix="battery.")
    os.makedirs(out, exist_ok=True)
    result = {"format": "pokerscribe-battery/1", "agent": a.agent, "variant": a.variant, "version": a.version,
              "players": a.players, "stack_bb": a.stack_bb, "date": a.date,
              "b0_arena": b0_slot(a, out, ARENA), "heldout": heldout_slot(a, out, HELDOUT), "lbr6": lbr6_slot()}
    if a.repeat:
        result["repeat"] = {"b0_arena": b0_slot(a, out, ARENA_REPEAT), "heldout": heldout_slot(a, out, HELDOUT_REPEAT)}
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
    print(f"LBR6: {result['lbr6']['skipped']}")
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

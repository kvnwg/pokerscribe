"""The checks' free small version (docs/research/runs/phase8/CHECKS.md, "The free small
version"): the held-out tables' comparison as the job runs it (tools/compare.py's run_paired,
duplicate deals, replays from the split, 6 replays, 100bb even stacks), but on a tuning table
and with small files, recording for every decision of either blueprint how its abstract game
read the hand (Strategy.reading, the G4 diagnosis's binding, built with
g4_diagnosis/reading_binding_after_f0.patch: g4_diagnosis/README.md).

python free.py BASE CAND TABLE SEED HANDS JOBS OUTDIR

BASE and CAND are "blueprint:<file>". Writes OUTDIR/dec-<pid>.jsonl (one line a decision:
which file, street, on the tree or not, a raise read as all in before it) and
OUTDIR/run.json; prints one JSON line: the "replayed 6 times" figure (CAND minus BASE) and,
for each file, its decisions and the share off the tree (all, and on the river)."""
import glob
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from tools import compare  # noqa: E402

sim = compare.sim
base, cand, table, seed, hands, jobs, out = sys.argv[1:8]
seed, hands, jobs = int(seed), int(hands), int(jobs)
assert table in sim.TUNING_TABLES, f"{table}: the free version runs on the tuning tables only"
os.makedirs(out, exist_ok=True)
ABS_ALL_IN = 10000  # every abstract seat starts with 100 big blinds of 100 chips
real_agent = sim.agent_decision


def all_in_reads(state, line):
    """Raises by others that the abstract line reads as all in although they aren't."""
    n = 0
    for m, (_aseat, a) in zip(state.history(), line):
        if m["action"] == "raise" and isinstance(a, tuple) and a[1] >= ABS_ALL_IN \
                and m["amount"] < state.starting_stacks[m["seat"]]:
            n += 1
    return n


def agent_decision(h, me, name):
    adv = real_agent(h, me, name)
    rec = dict(who="cand" if name == cand else "base", street=len(h.board))
    try:
        state = sim.engine_state(h, me)
        node, line = sim.strategy(name).reading(state)
        rec.update(on_tree=node is not None, all_in_reads=all_in_reads(state, line))
    except Exception as e:  # an unreplayable hand or one over in the engine
        rec["err"] = type(e).__name__
    with open(os.path.join(out, f"dec-{os.getpid()}.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    return adv


sim.agent_decision = agent_decision
sa, sb, diffs, replayed, extra = compare.run_paired(
    sim.parse_variant(base), sim.parse_variant(cand), hands, table, seed, 100.0, "even", False,
    "duplicate", True, False, jobs, 6, False, False, True, True, 6, shared_cards=True)
r = extra["resampled"]
m = sum(r) / len(r)
se = (sum((x - m) ** 2 for x in r) / len(r)) ** 0.5 / len(r) ** 0.5
json.dump({"base": base, "cand": cand, "table": table, "seed": seed, "hands": len(diffs),
           "resampled": r, "replayed6": [m * 100, se * 100]},
          open(os.path.join(out, "run.json"), "w"))
counts = {}
for path in glob.glob(os.path.join(out, "dec-*.jsonl")):
    for line in open(path):
        d = json.loads(line)
        c = counts.setdefault(d["who"], dict(decisions=0, off=0, river=0, river_off=0,
                                             after_all_in_read=0, errors=0))
        c["decisions"] += 1
        if "err" in d:
            c["errors"] += 1
            continue
        c["off"] += not d["on_tree"]
        c["river"] += d["street"] == 5
        c["river_off"] += d["street"] == 5 and not d["on_tree"]
        c["after_all_in_read"] += (not d["on_tree"]) and d["all_in_reads"] > 0
share = {w: dict(decisions=c["decisions"], off_tree=round(c["off"] / max(1, c["decisions"]), 4),
                 river_off_tree=round(c["river_off"] / max(1, c["river"]), 4),
                 off_after_all_in_read=round(c["after_all_in_read"] / max(1, c["off"]), 4),
                 errors=c["errors"])
         for w, c in sorted(counts.items())}
print(json.dumps({"table": table, "seed": seed, "hands": len(diffs),
                  "replayed6": [round(m * 100, 2), round(se * 100, 2)], "files": share}), flush=True)

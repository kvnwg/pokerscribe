"""L1's off-tree audit (safeguard 2, reported, never judged): the share of each file's
decisions where its abstract game can't follow the hand, by street, at the seven training
tables. tools/compare.py runs as its command line would (duplicate decks, "replayed 6 times",
every default), with the candidate in the app's seat against the base; every decision either
file makes is recorded with Strategy.reading (the bindings' diagnostic: the decision point, or
None off the tree). Modelled on runs/phase8/checks_free/free.py.

    python offtree.py BASE CAND SEED HANDS JOBS OUTDIR     (run from the repository's root)

BASE and CAND are "blueprint:<file>?map=1". Writes OUTDIR/dec-<pid>.jsonl (one line a decision:
the strategy's name, the table, the street, on the tree or not) and prints one JSON object:
for each of "base" and "cand", decisions and the off-tree share by street (preflop, flop, turn,
river) and in all, over the seven tables and table by table. compare.py's own lines go to
stderr.
"""
import contextlib
import glob
import json
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.getcwd())
from tools import compare  # noqa: E402

sim = compare.sim
STREET = {0: "preflop", 3: "flop", 4: "turn", 5: "river"}
base, cand, seed, hands, jobs, out = sys.argv[1:7]
os.makedirs(out, exist_ok=True)
real_agent = sim.agent_decision
TABLE = {"name": None}


def agent_decision(h, me, name):
    adv = real_agent(h, me, name)
    rec = dict(name=name, table=TABLE["name"], street=len(h.board))
    try:
        node, _line = sim.strategy(name).reading(sim.engine_state(h, me))
        rec["on_tree"] = node is not None
    except Exception as e:  # a hand the engine can't replay, or one over by rounding
        rec["err"] = type(e).__name__
    with open(os.path.join(out, f"dec-{os.getpid()}.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    return adv


sim.agent_decision = agent_decision
for table in sim.TUNING_TABLES:
    TABLE["name"] = table
    sys.argv = ["compare.py", cand, hands, "--base", base, "--tables", table, "--seed", seed,
                "--jobs", jobs, "--shared-cards"]
    with contextlib.redirect_stdout(sys.stderr):
        compare.main()


def who(name):
    for label, spec in (("cand", cand), ("base", base)):
        if spec.split("?")[0].split(":", 1)[1] in name:
            return label
    return "other:" + name


counts = defaultdict(lambda: defaultdict(lambda: [0, 0]))  # who -> key -> [decisions, off]
errors = defaultdict(int)
for path in glob.glob(os.path.join(out, "dec-*.jsonl")):
    for line in open(path):
        d = json.loads(line)
        w = who(d["name"])
        if "err" in d:
            errors[w] += 1
            continue
        st = STREET.get(d["street"], str(d["street"]))
        for key in ("all", st, f"{d['table']}/all", f"{d['table']}/{st}"):
            counts[w][key][0] += 1
            counts[w][key][1] += not d["on_tree"]
result = {"base": base, "cand": cand, "seed": int(seed), "hands_a_table": int(hands),
          "tables": list(sim.TUNING_TABLES), "errors": dict(errors), "files": {}}
for w, c in sorted(counts.items()):
    result["files"][w] = {k: {"decisions": n, "off_tree": off, "share": round(off / n, 4)}
                          for k, (n, off) in sorted(c.items())}
print(json.dumps(result))

"""What X's model learns from a field that plays its own sigma* (a diagnostic after FC-A's stop,
not a recorded run and not a condition; seeds 7 and 8 are outside the allocation).

Five seats play lab_n's own strategy (the field of FC-A, R). --field floored mixes the model's
floor into the actions sigma* plays; the blueprint doesn't list the ones it never plays, so this
is NOT the model's exact null, only a partial control. The clean one is --field exact with a
copy of l3.json whose model floor is close to 0 (fc/results/diag/a1/floor*.json). A blueprint
plays the app's seat and X only watches (Strategy.observe_models), as tools/l3_notes.py's
oracle does. At each checkpoint the book is saved and each bot's posterior
means are summarised: if they shrink towards 0 as hands grow the model reads noise; if they
settle away from 0 it reads a difference that isn't there.

--field stations, nits or maniacs watches a development table's bots instead (Amendment 2's choice
of the bar). "nats" is the model's score a decision over each stream's last 100 hands, minus the
log-likelihood, beside sigma*'s and the B0-like counts'.

  python equilibrium_field.py --repo DIR --l3 FILE --field exact|floored --seed 7 \\
      --streams 5 --marks 100,200,405 --out DIR/name
"""
import argparse
import json
import os
import random
import sys

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--l3", required=True)
ap.add_argument("--field", choices=("exact", "floored", "stations", "nits", "maniacs"), required=True)
ap.add_argument("--seed", type=int, required=True)
ap.add_argument("--streams", type=int, default=1)
ap.add_argument("--marks", required=True)
ap.add_argument("--out", required=True)
a = ap.parse_args()
sys.path[:0] = [a.repo, os.path.join(a.repo, "tools")]

import compare  # noqa: E402
import simulate as sim  # noqa: E402

READ = "read=never-all-in+near-all-in"
HERO = f"blueprint:lab_n.bps?{READ}&map=1"
X = (f"search6:lab_n.bps?{READ}&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096"
     f"&mmin=4096&leaf=lab_n.bps.leaf&map=1&preflop=two&mcache=8&adapt=on&env=simulator&l3={a.l3}")
FLOOR = 0.02
sim.TABLES["rfield"] = ["r"] * 5
bots_play = sim.bot_decide


def bot_decide(h, i, rng):
    if h.seats[i].style != "r":
        return bots_play(h, i, rng)
    seat = h.seats[i]
    to_call = h.current - seat.bet
    quiet = ("fold", 0.0) if to_call > 1e-9 else ("check", 0.0)
    try:
        state = sim.engine_state(h, i)
    except (sim.HandOver, sim.Unreplayable):
        return quiet
    probs = sim.strategy(HERO).probabilities(state)
    total = sum(p for _, p in probs)
    if a.field == "floored":
        probs = [(m, (1 - FLOOR) * p / total + FLOOR / len(probs)) for m, p in probs]
        total = 1.0
    u = random.Random(f"r/{h.rng_key}/{i}/{len(h.log)}").random() * total
    for move, p in probs:
        u -= p
        if u < 0:
            break
    if move in ("fold", "check", "call"):
        return move, 0.0
    legal = state.legal_actions()
    whole = seat.stack + seat.bet
    if move[1] >= legal.max_raise_to:
        return "raise", whole
    lowest = min(whole, h.current + h.min_raise)
    return "raise", lowest if move[1] <= legal.min_raise_to else min(whole, max(lowest, move[1] / sim.UNIT))


sim.bot_decide = bot_decide
marks = [int(m) for m in a.marks.split(",")]
x = sim.strategy(X)
out = {"field": a.field, "l3": os.path.basename(a.l3), "seed": a.seed, "rows": []}
for s in range(a.streams):
    x.new_stream()
    stats = compare.new_stats({"agent": HERO})
    learned = 0
    x.set_scoring(True)
    x.take_scores()
    nats = [0.0, 0.0, 0.0, 0]
    TABLE = "rfield" if a.field in ("exact", "floored") else a.field
    for d in range(marks[-1]):
        k = s * marks[-1] + d
        styles, names = sim.seating(TABLE, a.seed, k)
        ids = sim.sim_ids(names, styles.index("app"))
        x.set_ids(ids)
        sim.play_hand(styles, k % 6, a.seed * 100003 + k, 0, 100.0, stats, "even", names, None, d + 1,
                      keyed=True, final_state=True)
        final = stats["last"].pop("final_state", None)
        stats["hands"].clear()
        if final is not None:
            x.observe_models(final, ids)
            learned += 1
            for sc in x.take_scores():
                if d >= marks[-1] - 100:
                    for i, key in enumerate(("model", "sigma", "count", "decisions")):
                        nats[i] += sc[key]
        if d + 1 in marks:
            x.save_book(f"{a.out}-s{s}-{d + 1}.psbook")
            for pid in sorted(p for p in ids if p):
                notes = x.notes(pid) or []
                dense = x.posterior_means(pid)["dense"]
                out["rows"].append({"stream": s, "hands": d + 1, "learned": learned, "bot": pid,
                                    "root": [round(v, 3) for v in dense[0]], "notes": len(notes),
                                    "confident": sum(n["confidence"] == "Confident" for n in notes)})
            if d + 1 == marks[-1]:
                out.setdefault("nats", []).append(nats)
            with open(a.out + ".json", "w") as f:
                json.dump(out, f)
print("done", a.out)

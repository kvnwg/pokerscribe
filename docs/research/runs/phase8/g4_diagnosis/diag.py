"""Where a table blueprint in the simulator's app seat loses against B0 (G4 diagnosis).

python diag.py AGENT TABLE SEED HANDS JOBS OUTDIR

Runs compare.run_paired as G4 does (B0 the base, AGENT the other, duplicate deals, replays
from the split), and records every decision AGENT makes in its own plays (not as the base's
shadow): street, players in, price, the move, and how the blueprint's abstract game read
the hand (Strategy.reading). Writes OUTDIR/dec-<pid>.jsonl and OUTDIR/run.json (the run's
per-hand figures)."""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
from tools import compare  # noqa: E402

sim = compare.sim  # compare imports the simulator as the top-level module `simulate`

agent, table, seed, hands, jobs, out = sys.argv[1:7]
seed, hands, jobs = int(seed), int(hands), int(jobs)
os.makedirs(out, exist_ok=True)
CTX = {}
ABS_ALL_IN = 10000  # every abstract seat starts with 100 big blinds of 100 chips

real_play, real_agent, real_decision = sim.play_hand, sim.agent_decision, sim.decision


def decision(h, me, overrides, st=None):
    """In B0's first plays, B0's move and the blueprint's (as its shadow) at each decision up
    to the one where they part: OUTDIR/split-<pid>.jsonl."""
    adv = real_decision(h, me, overrides, st)
    if CTX.get("variant") == "base" and CTX.get("salt") == 0:
        rec = dict(deck=CTX["deck"], rot=CTX["rot"], j=len(h.spots), who="bp" if sim.agent_name(overrides) else "b0",
                   action=adv.action, amount=adv.amount, street=len(h.board),
                   live=sum(1 for s in h.seats if not s.folded), to_call=round(h.current - h.seats[me].bet, 3),
                   pot=round(h.pot, 3), pos=(me - h.button) % len(h.seats))
        if rec["who"] == "bp":
            try:
                state = sim.engine_state(h, me)
                node, line = sim.strategy(sim.agent_name(overrides)).reading(state)
                rec["on_tree"] = node is not None
                rec["tags"] = [t[2] for t in classify(state, line)]
            except Exception as e:
                rec["err"] = type(e).__name__
        with open(os.path.join(out, f"split-{os.getpid()}.jsonl"), "a") as f:
            f.write(json.dumps(rec) + "\n")
    return adv


def play_hand(styles, button, hand_seed, budget_ms, depth_bb, stats, *a, **kw):
    CTX.update(deck=hand_seed - seed * 100003, rot=kw.get("rotate", 0), salt=kw.get("resample") or 0,
               variant="other" if sim.agent_name(stats.get("variant") or {}) else "base")
    return real_play(styles, button, hand_seed, budget_ms, depth_bb, stats, *a, **kw)


def classify(state, line):
    """How each real move was read: list of tags for the real moves the abstract line covers."""
    hist = state.history()
    start = state.starting_stacks
    n, button = state.num_players, state.button
    tags = []
    for m, (aseat, a) in zip(hist, line):
        seat = (m["seat"] - button) % n
        tag = None
        if seat != aseat:
            tag = "seat-mismatch"
        elif m["action"] == "raise":
            real_all_in = m["amount"] >= start[m["seat"]]
            if isinstance(a, tuple):
                if a[1] >= ABS_ALL_IN and not real_all_in:
                    tag = "raise-read-as-all-in"
                elif real_all_in and a[1] < ABS_ALL_IN:
                    tag = "all-in-read-as-raise"
                else:
                    tag = "raise"
            else:
                tag = f"raise-read-as-{a}"
        elif m["action"] == "call" and isinstance(a, tuple):
            tag = "call-read-as-raise" if m["street"] == "preflop" else "call-read-as-raise-postflop"
        else:
            tag = m["action"]
        tags.append((m["seat"], m["street"], tag))
    return tags


def agent_decision(h, me, name):
    adv = real_agent(h, me, name)
    if CTX.get("variant") != "other":
        return adv
    live = sum(1 for s in h.seats if not s.folded)
    rec = dict(CTX, street=len(h.board), live=live, to_call=round(h.current - h.seats[me].bet, 3),
               pot=round(h.pot, 3), kind=adv.action, basis=adv.basis, me=me, button=h.button)
    try:
        state = sim.engine_state(h, me)
        strat = sim.strategy(name)
        node, line = strat.reading(state)
        hist = state.history()
        tags = classify(state, line)
        rec.update(on_tree=node is not None, line=len(line), hist=len(hist),
                   tags=[t[2] for t in tags],
                   mine=[t[2] for t in tags if t[0] == me])
        if node is None and len(line) < len(hist):
            m = hist[len(line)]
            rec["stop"] = [(m["seat"] - state.button) % state.num_players, m["street"], m["action"]]
        probs = strat.probabilities(state)
        rec["p_fold"] = round(sum(p for a, p in probs if a == "fold"), 4)
        rec["p_raise"] = round(sum(p for a, p in probs if isinstance(a, tuple)), 4)
    except Exception as e:  # an unreplayable hand or one over in the engine
        rec["err"] = type(e).__name__
        rec["msg"] = str(e)[:300]
        rec["log"] = [list(x) for x in h.log]
        rec["stacks"] = [round(s.stack, 4) for s in h.seats]
        rec["folded"] = [s.folded for s in h.seats]
    with open(os.path.join(out, f"dec-{os.getpid()}.jsonl"), "a") as f:
        f.write(json.dumps(rec) + "\n")
    return adv


sim.play_hand, sim.agent_decision, sim.decision = play_hand, agent_decision, decision
sa, sb, diffs, replayed, extra = compare.run_paired({}, sim.parse_variant(agent), hands, table, seed, 100.0, "even",
                                                    False, "duplicate", True, False, jobs, 6, False, False, True,
                                                    True, 6, shared_cards=True)
json.dump({"diffs": diffs, "resampled": extra["resampled"], "base": sa["hands"], "other": sb["hands"],
           "replayed": replayed, "agent": dict(sb["agent"]),
           "base_by_street": {str(k): v for k, v in sa["by_street"].items()},
           "other_by_street": {str(k): v for k, v in sb["by_street"].items()},
           "base_by_pos": {str(k): v for k, v in sa["by_pos"].items()},
           "other_by_pos": {str(k): v for k, v in sb["by_pos"].items()},
           "base_advice": {str(k): v for k, v in sa["advice"].items()},
           "other_advice": {str(k): v for k, v in sb["advice"].items()},
           "base_pf": {str(k): v for k, v in sa["preflop_first"].items()},
           "other_pf": {str(k): v for k, v in sb["preflop_first"].items()}},
          open(os.path.join(out, "run.json"), "w"))
r = extra["resampled"]
m = sum(r) / len(r)
se = (sum((x - m) ** 2 for x in r) / len(r)) ** 0.5 / len(r) ** 0.5
print(json.dumps({"table": table, "hands": len(diffs), "replayed6": [round(m * 100, 2), round(se * 100, 2)],
                  "agent": dict(sb["agent"])}), flush=True)

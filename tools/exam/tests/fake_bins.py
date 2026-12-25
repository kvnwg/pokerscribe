"""Stand-ins for the job's programs (tests): the name it is run by says which. ``fake.json`` beside
them says how good each agent is. Every call is a line of ``calls.log``."""
import json
import os
import re
import sys
import time

ME, ARGS = os.path.basename(sys.argv[0]), sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(sys.argv[0]))


def get(k, d=None):
    return ARGS[ARGS.index(k) + 1] if k in ARGS else d


def who(agent):
    """An agent's short name: how it plays and its file."""
    kind, _, rest = agent.partition(":")
    name = re.sub(r"^exam-|\.bps$", "", os.path.basename(rest.partition("?")[0]))
    return name if kind == "blueprint" else f"{kind}-{name}"


def level(plan, name, table):
    p = plan["agents"].get(name, {})
    return p.get(table, p.get("all", 0.0))


def main():
    with open(os.path.join(HERE, "fake.json")) as f:
        plan = json.load(f)
    with open(os.path.join(HERE, "calls.log"), "a") as f:
        f.write(" ".join([ME, *ARGS]) + "\n")
    if any(x in " ".join(ARGS) for x in plan.get("hang", [])):
        time.sleep(60)
    if any(x in " ".join(ARGS) for x in plan.get("fail", [])):
        sys.exit("told to fail")
    if ME == "exam":
        t, lone = get("--table"), get("--table").startswith("lone:")
        assert not t.startswith("old:") or t[4:] in ("mixed", "stations", "nits", "tags", "lags", "maniacs", "fish247")
        guest = t.partition(":")[2].startswith("outside:")
        t = "outsider" if guest else t if t.startswith("old:") else who(t.partition(":")[2]) if ":" in t else t
        n, arms = int(get("--sessions")), [who(a) for a in get("--arms").split(",")]
        assert get("--open-sealed") or int(get("--seed")) < 1316801

        def sums(mean, se):
            return [n * mean, (n - 1) * n * se * se + n * mean * mean]
        # Alone among five of a better agent, the one wins less.
        x, se = [-level(plan, a, "turned") if lone else level(plan, a, t) for a in arms], plan.get("sd", 40.0) / n ** 0.5
        kept = {"kept": [[0.0] * int(get("--keep"))] * len(arms)} if "--keep" in ARGS else {}
        bad = plan.get("bad answers", 0) if guest else 0
        more = {"outside": {"decisions": 1000 * n, "asked": 500 * n, "refused": 0, "bad_answers": bad, "sources": {"blueprint": 990 * n},
                            "examples": ["one"] * bad}} if guest else {}
        print(json.dumps({**kept, "sessions": n, "first": int(get("--first")), "seconds": 1.0, **more, "hands": 300, "illegal": [bad] + [0] * (len(arms) - 1), "arms": [sums(v, se) for v in x], "minus": [
            {"a": i, "b": k, "sums": sums(x[i] - x[k], se if arms[i] != arms[k] else 0.0)} for i in range(len(x)) for k in range(i + 1, len(x))]}))
    elif ME == "outside-lbr6" or ME == "search" and ARGS[0] == "lbr6":
        first, n = int(get("--first-deal", 0)), int(get("--deals"))
        worth = plan["agents"].get(who(get("--against")), {}).get(get("--settings"), 0.0)
        if "--line-rows" in ARGS:       # one more attacker: seat 0 plays a limped pot of three, seat 1 a raised one, and the rest see no flop
            with open(get("--line-rows"), "w") as f:
                f.write("deal,replay,position,line,players,all_in_equity,a6\n")
                for d in range(n):
                    luck = 20 if d % 2 else -20
                    for seat, (line, players, a6) in enumerate([("limped", 3, 6 * worth + luck), ("raised", 3, 600), ("limp-raised", 2, 60)] + [("no-flop", 0, 0)] * 3):
                        f.write(f"{d},{seat},BTN,{line},{players},0,{a6}\n")
            return
        with open(get("--deal-rows"), "w") as f:
            f.write("deal,hands,actual,all_in_equity,a6,averaged\n")
            for d in range(first, first + n):
                f.write(f"{d},6,0,{6 * (300 + worth + (worth and (20 if d % 2 else -20)))},0,0\n")
    elif ME == "search" and ARGS[0] == "quality":
        assert (get("--checks"), get("--kinds"), get("--table")) == ("a", "river2", "copies") and len(set(get("--seeds").split(","))) == 1
        n, gain = int(get("--spots")), plan["agents"].get(who(get("--agent")), {}).get("paper", 3.6)       # one spot in 13 hands: gain is in bb/100
        spots = [{"deal": 13 * k + 12, "file": [13 * gain + (5 if k % 2 else -5)], "searcher": [0.0]} for k in range(n)]
        with open(get("--out"), "w") as f:
            json.dump({"a_spots": [{"kind": "river2", "spots": spots}]}, f)
    elif ME == "search":
        assert ARGS[0] == "leaf"
        with open(get("--strategy") + ".leaf", "w") as f:
            f.write("leaf")
    elif ME == "folk":
        seed, n = int(get("--seed")), int(get("--sessions"))
        assert ARGS[0] == "play" and (seed < 1317861) != bool(get("--open-sealed"))
        for i, a in enumerate(get("--agent").split(",")):
            more = {"more_than_the_first": plan["folk"] if i == 1 else -10.0, "error_of_that": 5.0} if i else {}
            print(json.dumps({"agent": a, "seed": seed, "sessions": n, "hands": int(get("--hands")), "bb_per_100": 30.0, "error": 9.0, "illegal": plan.get("illegal", 0), **more}))
    elif ME == "abstraction-build":
        os.makedirs(get("--out"), exist_ok=True)
        for x in ("river.abs", "turn.abs", "flop.abs"):
            with open(os.path.join(get("--out"), x), "w") as f:
                f.write(x + get("--buckets"))
    elif ME == "vec_lab":
        with open(get("--spec")) as f:
            assert os.path.isfile(os.path.join(json.load(f)["abstraction"], "river.abs"))
        with open(os.path.join(get("--out"), f"{get('--name')}-{get('--wall')}.bps"), "w") as f:
            f.write("trained " + get("--seed"))
        print('{"stage": 1}')
    elif ME == "blueprint":
        with open(get("--out"), "w") as f:
            f.write("made of " + get("--strategy"))
        if ARGS[0] == "respond":
            v = plan["agents"].get(who("blueprint:" + get("--strategy")), {}).get("br6", 5.0)
            print(json.dumps({"iterations": int(get("--iterations")), "train_seconds": 1.0,
                              "value": {"bb_per_100": v, "std_err": 0.3, "by_seat": []}}))
        else:
            assert ARGS[0] == "pack" or ARGS[0] == "post-process" and get("--how") in ("purify", "threshold:0.1", "before-the-flop")
            print("{}")


if __name__ == "__main__":
    main()

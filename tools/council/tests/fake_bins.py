"""Stand-ins for the job's four programs (tests): the name it is run by says which. x24 prints the
audit program's lines, with gains taken from ``fake.json`` beside it (by table, then version)."""
import json
import os
import random
import sys
import time

ME, ARGS = os.path.basename(sys.argv[0]), sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(sys.argv[0]))


def get(k, d=None):
    return ARGS[ARGS.index(k) + 1] if k in ARGS else d


def note(text):
    with open(os.path.join(HERE, "calls.log"), "a") as f:
        f.write(text + "\n")


def x24_lines(p, name, arms, seed, session, bait, known):
    """What x24 prints, one dictionary a line. ``p``: this table's plan."""
    out = []
    for k, arm in enumerate(arms):
        g, se = p.get("plain" if k else "council", [6.0, 2.0])
        if seed in p.get("bad seeds", []):
            g = -40.0
        x = round(g + random.Random(seed * 10 + k).uniform(-0.2, 0.2), 2)
        out.append({"table": name, "council": arm, "seed": seed, "hands": p.get("hands", 12000),
                    "file": [1.0, 5.0], "gain": [x, se], "priced": [x, 0.5] if known else [0.0, 0.0],
                    "moves changed": 0.03})
        out.append({"table": name, "council": arm, "by session": [x, se], "sessions": 10,
                    "session": session, "bait": bait})
        if bait:
            for w, v in (("before", p.get("before", 9.0)), ("after", p.get("after", 1.0))):
                out.append({"table": name, "council": arm, "part": f"{w} the change", "by session": [v, 2.0]})
    return out


def x24():
    plan = json.load(open(os.path.join(HERE, "fake.json")))
    opp, name, bait = get("--opp"), get("--table"), int(get("--bait", "0"))
    key = name if not opp else {"council-stranger.bps": "stranger", "likeliest.bps": "likeliest"}.get(
        os.path.basename(opp), "route-l")
    key = "change-" + key if bait else key
    p, seed = plan.get(key, {}), int(get("--seed"))
    note(f"x24 {key} {get('--session')} {seed} {get('--arms')}")
    if p.get("fail"):
        sys.exit("told to fail")
    if p.get("hang"):
        time.sleep(60)
    for x in x24_lines(p, name, get("--arms").split(","), seed, int(get("--session")), bait,
                       not opp and name != "sensible-tag"):
        print(json.dumps(x))


def main():
    if ME == "x24":
        return x24()
    note(ME)
    if ME == "abstraction-build":
        os.makedirs(get("--out"), exist_ok=True)
        for x in ("river.abs", "turn.abs", "flop.abs"):
            with open(os.path.join(get("--out"), x), "w") as f:
                f.write(x)
    elif ME == "vec_lab":
        spec = json.load(open(get("--spec")))
        assert os.path.isfile(os.path.join(spec["abstraction"], "river.abs"))
        with open(os.path.join(get("--out"), f"{get('--name')}-{get('--wall')}.bps"), "w") as f:
            f.write("stranger")
        print('{"stage": 1}')
    elif ME == "blueprint":
        assert ARGS[0] == "post-process" and get("--how") == "purify"
        with open(get("--out"), "w") as f:
            f.write("likeliest")
        print("{}")


if __name__ == "__main__":
    main()

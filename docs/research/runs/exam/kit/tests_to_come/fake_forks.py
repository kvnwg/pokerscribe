"""The game program of the kit's tests (test_next_kit.py): rows as examples/forks writes them, made up and the same for everybody who asks for the same sessions. Run as examples/forks it reads ``fake.json`` beside
the programs: "leads" and "noise" by what a part asks, "seconds" a hand, "sleep" in seconds for a piece, "fail": what crashes, "odd": where a bot says something else than it played. Run as abstraction-build it writes three card tables."""
import json
import os
import random
import sys
import time

ME, ARGS = os.path.basename(sys.argv[0]), sys.argv[1:]
HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
FAR = 100_000


def get(k, d=None):
    return ARGS[ARGS.index(k) + 1] if k in ARGS else d


def asked(place, t, arms):
    """What a part asks: a strong table's name, a weak kind, mixed, an attacker, or a look of the exam at itself."""
    if t in ("fcpa6", "wide-t"):
        return t
    if arms[0].startswith("player:"):
        return {21: "check-bad"}.get(place, "check")
    if arms[0].startswith("more:file:"):
        return "check-ruler"
    if place >= 25:
        return "dice"
    return t if t in ("formula", "amateur", "learned") else "mixed" if t.startswith("mixed:") else "think" if t.startswith("minds:") else next(x for x, at in (("small", "/stranger/"), ("second", "/second/"), ("bot", ".plcp")) if at in t)


def main():
    if ME == "abstraction-build":
        os.makedirs(get("--out"), exist_ok=True)
        for x in ("river.abs", "turn.abs", "flop.abs"):
            with open(os.path.join(get("--out"), x), "w") as f:
                f.write(x + get("--buckets"))
        return
    with open(os.path.join(os.path.dirname(HERE), "fake.json")) as f:
        plan = json.load(f)
    time.sleep(plan.get("sleep", 0))
    arms, first, hands = get("--arms").split(","), int(get("--first")), int(get("--hands"))
    what = asked(first // FAR // 40, get("--table"), arms)
    if what in plan.get("fail", []):
        sys.exit("told to crash")
    for number in range(first, first + int(get("--count"))):
        dice = random.Random(f"{what} {get('--players')} {number}")
        won = plan["leads"].get(what, {"check-bad": -60.0, "check-ruler": -30.0, "fcpa6": -1.0, "wide-t": -1.0}.get(what, 0.0)) + dice.gauss(0, 100 * plan["noise"].get(what, 1.0) / hands ** 0.5)

        def arm(i, a):
            x = 0.0 if a == "same" else (won + 7 if i == 0 else 7.0 if i == 1 else 6.0) if what in ("fcpa6", "wide-t") else won
            return {"chips": hands * x, "ways": [0.0, hands * x, hands * x], "forks": 0 if a == "same" else 3, "odd": int(what in plan.get("odd", [])), "thinking": 1.0, "pricing": 1.0}
        print(json.dumps({"number": number, "hands": hands, "seconds": hands * plan["seconds"].get(what, 1.0), "arms": [arm(i, a) for i, a in enumerate(arms)], "each": []}))


if __name__ == "__main__":
    main()

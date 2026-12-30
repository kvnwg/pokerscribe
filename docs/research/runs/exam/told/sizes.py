"""How many hands, how long, and how likely a pass is: PLAN.md's tables. Standard library only.

    PRACTICE=1 SMALL=99999 python3 sizes.py       # both bots; with WORDS_B= nothing: one, with WORDS=typed:NAME a typed one. TRIES=4000

The rule is told.py's own (`judged`), read on made-up figures with these errors, so a line that is missing here is missing there too."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import told as X      # noqa: E402

K, TRIES = X.K, int(os.environ.get("TRIES", 4000))
AMATEUR = (4.0, 1.31)       # what the bot is made to have won there untold, with its exam's error
UNTOLD = {"formula": (25.0, 1.73), "amateur": AMATEUR, "learned": (15.0, 1.43)}
OVER_B = {"A": {"formula": (15.09, 1.69), "amateur": (0.56, 0.92), "learned": (14.21, 1.34)}, "B": dict.fromkeys(UNTOLD, (0.0, 0.0))}      # ../braver/RESULTS.md: what A won more than B, and B more than itself


def untold(cfg):
    """What the bot is made to have won there untold, more than the base. A typed bot in place of B is made to win nothing there: that is the hard case."""
    if X.base(cfg) == "today":
        return UNTOLD
    said = X.words_of(cfg)
    return OVER_B["B" if X.typed(cfg, said) or said.startswith(X.base_words(cfg)) else "A"]


def off(cfg, p):
    """How far one hand is off, in big blinds."""
    return cfg["noise"][X.key_of(cfg, p)]


def errors_of(cfg):
    return {n: 100 * off(cfg, p) / (p["sessions"] * p["hands"]) ** 0.5 for n, p in X.parts(cfg).items() if p["kind"] in ("mixed", "strong", "weak") and not {"again", "shown"} & set(p)}


def made_up(cfg, se, mixed, strong=0.0, weak=0.0, rng=random):
    """The figures of one exam. ``mixed``: what the bot truly wins more, by kind. ``strong``: at each stranger. ``weak``: what the word does at five weak ones. The looks at the exam itself come out as they should."""
    f, new = {}, bool(X.typed(cfg, X.words_of(cfg)))      # a typed bot is held against today's best itself, so what it wins there is in these very figures
    for n, p in X.parts(cfg).items():
        if n in se:
            f[n] = K.Fig(rng.gauss({"mixed": mixed.get(p.get("of"), 0.0), "strong": strong, "weak": weak + (untold(cfg)[p["table"]][0] if new and p["kind"] == "weak" else 0.0)}[p["kind"]], se[n]), se[n])
            f[n + " apart"] = K.Fig(0.0, 1.0)
    return {**f, "fcpa6": True, "check-bad": K.Fig(-50.0, 2.0), **{c + " apart": K.Fig(0.0, 1.0) for c in ("check-bad", "check-mixed", "check-strong")}}


def chance(cfg, se, *true):
    rng, passed, why, seen = random.Random(1), 0, {}, 0
    for _ in range(TRIES):
        had = {k: [round(rng.gauss(m, e), 4), e] for k, (m, e) in untold(cfg).items()}
        figs = made_up(cfg, se, *true, rng=rng)
        said, reasons = X.judged({**cfg, X.WHO: {"A": had}, "who sits": ["A"]}, figs)
        seen += bool(X.behind(cfg, figs))
        passed += said == "passes"
        for x in {"no clear win" if r.startswith("no clear win") else r.split(":")[0] for r in reasons if not r.startswith("a clear win")}:
            why[x] = why.get(x, 0) + 1
    most = max(why, key=why.get) if why else ""
    return f"{passed / TRIES:.0%}", f"{most} ({why[most] / TRIES:.0%})" if why else "", f"{seen / TRIES:.0%}"


def main():
    cfg = K.settings()
    se, parts = errors_of(cfg), X.parts(cfg)
    zero = {k: K.Fig(0.0, e) for k, e in se.items()}
    print("| | Hands a test | One hand is off by | Error in one test | Both tests |\n| --- | ---: | ---: | ---: | ---: |")
    hands = lambda ok: sum(p["sessions"] * p["hands"] for n, p in parts.items() if n in se and p["test"] == 1 and ok(p))
    print(f"| **All mixed tables** | **{hands(lambda p: p['kind'] == 'mixed'):,}** | | **{X.over(cfg, zero, tests=(1,)).se:.2f}** | **{X.over(cfg, zero).se:.2f}** |")
    for n in cfg["weak ones"]:
        print(f"| {n} weak ones of five | {hands(lambda p: p.get('weak') == n):,} | | {X.over(cfg, zero, ones=[n], tests=(1,)).se:.2f} | {X.over(cfg, zero, ones=[n]).se:.2f} |")
    for k in cfg["weak"]:
        print(f"| beside {k} | {hands(lambda p: p.get('of') == k):,} | {cfg['noise']['mixed ' + k]:.2f} bb | {X.over(cfg, zero, kinds=[k], tests=(1,)).se:.2f} | {X.over(cfg, zero, kinds=[k]).se:.2f} |")
    print(f"| five strong strangers, all three | {hands(lambda p: p['kind'] == 'strong'):,} | {cfg['noise']['strong']:.2f} bb | {X.strong(cfg, zero, tests=(1,)).se:.2f} | {X.strong(cfg, zero).se:.2f} |")
    of = "less today's best" if X.typed(cfg, X.words_of(cfg)) else "told less untold"
    for k in cfg["weak"]:
        print(f"| five of {k}, {of} | {hands(lambda p: p['kind'] == 'weak' and p['table'] == k):,} | {off(cfg, parts[k + '-1']):.2f} bb | {se[k + '-1']:.2f} | {K.average([zero[k + '-1'], zero[k + '-2']]).se:.2f} |")
    h = {}
    for n, p in parts.items():
        if "if" in p:
            continue
        kind = "one weak one, only shown" if "shown" in p else "looks at itself" if p["kind"] in ("check", "attack") or "again" in p else p["kind"]
        h[kind] = h.get(kind, 0) + 4 * K.hours_of(cfg, p)
    print("\n| Part | Core hours on a free machine |\n| --- | ---: |\n" + "\n".join(f"| {k} | {v:.1f} |" for k, v in h.items()) + f"\n| **all** | **{sum(h.values()):.0f}** |\n| both attackers in full, only if fcpa6 meets another bot | {4 * sum(K.hours_of(cfg, p) for p in parts.values() if 'if' in p):.1f} |")
    print("\n| Free machines | Hours from the start to the last row |\n| ---: | ---: |\n" + "\n".join(f"| {n} | {max(x for x, _ in X.machines(cfg, n)):.1f} |" for n in (20, 18, 17, 16, 14)))
    print("\n| The bot truly wins this much more at mixed tables (formula, amateur, learned) | Chance of a pass | What refuses it most often | Chance that the headline says CLEARLY BEHIND |\n| --- | ---: | --- | ---: |")
    for x in ((13, 10, 11), (10, 0, 10), (16, -3, 6), (16, -5, 1), (5, 5, 5), (7, 1, 7), (4, 4, 4), (3, 3, 3), (2, 2, 2), (0, 0, 0)):
        print("| {:+}, {:+}, {:+} | {} | {} | {} |".format(*x, *chance(cfg, se, dict(zip(cfg["weak"], x)))))
    good = dict(zip(cfg["weak"], (13, 10, 11) if X.base(cfg) != "today" else (12, 3, 9)))        # 13, 10 and 11: the told form over B at the real mixed tables, without the thinking (SITS_ALONE.md, part 7)
    print("\n| It loses this much more than today's best to each of three strong strangers | Chance of a pass | The word costs this much at five weak ones of each kind | Chance of a pass |\n| ---: | ---: | ---: | ---: |")
    for x, y in ((0.0, 0.0), (0.1, 0.25), (0.2, 0.5), (0.3, 0.75), (0.4, 1.0), (0.5, 1.5), (0.6, 2.0), (0.8, 3.0), (1.6, 4.0)):
        print(f"| {x:.2f} | {chance(cfg, se, good, -x)[0]} | {y:.2f} | {chance(cfg, se, good, 0.0, -y)[0]} |")


if __name__ == "__main__":
    main()

"""How many hands, how long, what it costs, and how likely a pass is: PLAN.md's tables. Standard library only.

    python3 sizes.py            # the errors, the hours and the chances, with the hands, the noise and the seconds in settings.json

The rule is braver.py's own (`judged`), read on made-up figures with these errors, so a line that is missing here is missing there too."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import braver as B      # noqa: E402

K = B.K
TRIES = int(os.environ.get("TRIES", 4000))
DOLLARS, CORES, AROUND = 1.51, 64, 14 / 60       # one hour of the machine; hours of it that go for the start, the build and the end


def errors_of(cfg):
    """The error of each part's figure: what one hand is off by, over the root of the hands."""
    n = {name: p["sessions"] * p["hands"] for name, p in B.parts(cfg).items()}
    off = lambda p: cfg["noise"].get(p["kind"], cfg["noise"].get(p["table"]))
    return {name: 100 * off(p) / n[name] ** 0.5 for name, p in B.parts(cfg).items() if off(p)}


def made_up(cfg, se, weak, strong=0.0, alone=0.0, rng=random):
    """The figures of one exam: the bot is truly `weak[x]` better at x. ``strong`` and ``alone``: what it does worse at each of the three strangers; `big-tree` is its own kin. The exam's look at itself comes out as it should; how rarely it doesn't is said in PLAN.md."""
    f, fig = {}, lambda mean, e: K.Fig(rng.gauss(mean, e) if e else mean, e)
    for name, p in B.parts(cfg).items():
        if p["kind"] in ("weak", "strong", "alone") and "again" not in p:
            f[name] = fig({"weak": weak.get(p["table"], 0.0), "strong": strong, "alone": alone}[p["kind"]] if p["kind"] == "weak" or p["table"] in cfg["strangers"] else 0.0, se[name])
            f[name + " apart"] = K.Fig(0.0, 1.0)
    f.update({c + " apart": K.Fig(0.0, 1.0) for c in ("check-bad", "check-strong", "check-weak", "check-direct")})
    f.update({"check-bad": K.Fig(-50.0, 2.0), "check-direct": K.Fig(4.0, 0.5), "check-direct by two counts": K.Fig(4.0, 0.5)})
    for a in ("fcpa6", "wide-t"):
        f.update({a: fig(0.0, se.get(a, 0.0)), a + " alike": a not in se})
    return f


def chance(cfg, se, weak, strong=0.0, alone=0.0):
    rng, passed, why = random.Random(1), 0, {}
    for _ in range(TRIES):
        said, reasons, _, _ = B.judged(cfg, made_up(cfg, se, weak, strong, alone, rng))
        passed += said.startswith("passes")
        for x in {"no clear win" if r.startswith("no clear win") else r.split(":")[0] for r in reasons if not r.startswith("a clear win")}:
            why[x] = why.get(x, 0) + 1
    most = max(why, key=why.get) if why else ""
    return f"{passed / TRIES:.0%}", f"{most} ({why[most] / TRIES:.0%})" if why else ""


def hours(cfg):
    out = {}
    for name, p in B.parts(cfg).items():
        kind = p["kind"] if "again" not in p else "looks at itself"
        out[{"attack": "attackers", "check": "looks at itself", "direct": "looks at itself", "beside": "beside the exam", "long": "beside the exam"}.get(kind, p["table"] if kind == "weak" else kind)] = \
            out.get({"attack": "attackers", "check": "looks at itself", "direct": "looks at itself", "beside": "beside the exam", "long": "beside the exam"}.get(kind, p["table"] if kind == "weak" else kind), 0) + 4 * K.hours_of(cfg, p)
    return out


def main():
    cfg = K.settings()
    se, parts = errors_of(cfg), B.parts(cfg)
    pool = K.pooled(cfg, {n: K.Fig(0.0, e) for n, e in se.items()})
    print("| | Hands a table and test | One hand is off by | Error in one test | Both tests |\n| --- | ---: | ---: | ---: | ---: |")
    for t in cfg["weak"]:
        print(f"| {t} | {parts[t + '-1']['sessions'] * 300:,} | {cfg['noise'][t]:.2f} bb | {se[t + '-1']:.2f} | {pool[t].se:.2f} |")
    print(f"| the three together | | | {pool['weak-1'].se:.2f} | {pool['weak'].se:.2f} |")
    for k, words in (("strong", "strong files, each of four tables"), ("alone", "one strong file among five of the bot")):
        x = ("alone-" if k == "alone" else "") + cfg["strong"][0]
        print(f"| {words} | {parts[x + '-1']['sessions'] * 300:,} | {cfg['noise'][k]:.2f} bb | {se[x + '-1']:.2f} | {pool[x].se:.2f} |")
        print(f"| all of them together; the strangers alone | | | | {pool[k].se:.2f}; {pool['strangers' if k == 'strong' else 'alone strangers'].se:.2f} |")
    h = hours(cfg)
    all_ = sum(h.values())
    slow = cfg["free machine"]["slower"]
    wall = all_ / CORES / 0.95 + AROUND
    print("\n| Part | Core hours |\n| --- | ---: |\n" + "\n".join(f"| {k} | {v:.1f} |" for k, v in h.items()) + f"\n| **all** | **{all_:.0f}** |")
    print(f"\nOne rented machine with {CORES} cores: {wall:.2f} hours, ${wall * DOLLARS:.2f}. Free machines with 4 cores, whose cores are {slow:g} times slower: one {all_ * slow / 4:.0f} hours, " +
          ", ".join(f"{n} machines {max(h for h, _ in B.machines(cfg, n)):.1f}" for n in (12, 16, 20, 24)) + ", from the start to the last row.")
    print("\n| The new bot is truly better by (formula, amateur, learned) | Chance of a pass | What refuses it most often |\n| --- | ---: | --- |")
    for f, a, l in ((25, 10, 25), (25, 4, 25), (25, 2, 25), (25, 0, 25), (25, -1, 25), (25, -2, 25), (15, 4, 10), (7, -4, 6), (6, 6, 6), (4, 4, 4), (2, 2, 2)):
        print("| {:+}, {:+}, {:+} | {} | {} |".format(f, a, l, *chance(cfg, se, {"formula": f, "amateur": a, "learned": l})))
    print("| nothing at all | {} | {} |".format(*chance(cfg, se, {})))
    good = {"formula": 25, "amateur": 10, "learned": 25}
    print("\n| It loses this much more than today's best to each of the three strangers | Chance of a pass, +25, +10, +25 at the weak tables | One stranger alone among five of it wins this much more | Chance of a pass |\n| ---: | ---: | ---: | ---: |")
    for x in (0.1, 0.2, 0.3, 0.35, 0.4, 0.45, 0.5, 0.6, 0.75, 1.0):
        print(f"| {x:.2f} | {chance(cfg, se, good, strong=-x)[0]} | {x:.2f} | {chance(cfg, se, good, alone=x)[0]} |")


if __name__ == "__main__":
    main()

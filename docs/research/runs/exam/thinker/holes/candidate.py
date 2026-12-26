"""Reads what candidate.sh (or both.sh) wrote of the one bot that sits the exam, all machines together:

    python3 candidate.py full|D|D2 --gain MEAN SE [ROWS_FOLDER]      the gain from the exam's own row of copies: way `all`, bb/100, once that row is open
    python3 candidate.py full|D|D2 [ROWS_FOLDER]                     the gain from STEPS="gain"

It says what a perfect opponent wins more in all from the bot than from its file, on the river and on the turn, each by itself, and what the limit in README.md
says to it. It refuses a street that isn't whole. The last line is what goes into the kit's settings.json under "hole finder".
"""
import glob
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import both  # noqa: E402

STREETS = ("river", "turn")
SIZES = ((0, "every size"), (1, "the file's sizes"))


def street(folder, word, name, gain):
    """The figures of a street by the way to choose: what he wins more from the bot, its error, and the limit's word."""
    paths = sorted(glob.glob(os.path.join(folder, f"{word}-{name}-*.jsonl")))
    numbers = len({r["number"] for r in both.holes.rows(paths)})
    needs = both.NEEDS[name] * (2 if numbers > both.NEEDS[name] else 1)
    spots, deals, _, often = both.spots(paths, needs)
    out = {"deals": deals, "spots": len(spots), "often": often}
    for how, said in SIZES:
        each = [both.holes.Mean(deals, [x[who][how] for x in spots.values()]) for who in (0, 1)]
        more = both.holes.Mean(deals, [x[1][how] - x[0][how] for x in spots.values()])
        out[said] = {"file": each[0], "bot": each[1], "apart": more, "all": (more.mean - gain[0], math.hypot(more.se, gain[1]))}
    m, e = out["every size"]["all"]
    word = both.verdict(m, e)
    out["word"] = "BETWEEN after twice the deals: the owner decides" if word.startswith("BETWEEN") and needs > both.NEEDS[name] else word
    return out


def summary(word, found):
    """For the kit's settings: whether the finder clears the bot, and why."""
    words = [found[s]["word"] for s in STREETS]
    holds = True if all(w == "NO HOLE" for w in words) else False if any(w == "A HOLE" for w in words) else None
    said = "; ".join(f"on the {s} a perfect opponent wins {found[s]['every size']['all'][0]:+.1f} ± {found[s]['every size']['all'][1]:.1f} more from it than from its file: {found[s]['word'].lower()}" for s in STREETS)
    return {"holds": holds, "said": f"{word}: {said}"}


def main(args):
    gain = None
    if "--gain" in args:
        at = args.index("--gain")
        gain, args = tuple(float(x) for x in args[at + 1:at + 3]), args[:at] + args[at + 3:]
    word, folder = args[0], args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "rows")
    assert word in ("full", "D", "D2"), word
    if gain is None:
        rows = both.forks.rows_of(sorted(glob.glob(os.path.join(folder, f"{word}-gain-*.jsonl"))))
        assert len(rows) == both.NEEDS["gain"], f"{len(rows)} of {both.NEEDS['gain']} table numbers of the gain"
        gain = both.forks.read(rows, lambda r: r["arms"][-1]["ways"][both.WAY])[:2]
    # Both streets are opened together or not at all.
    found = {s: street(folder, word, s, gain) for s in STREETS}
    print(f"{word}: it wins {gain[0]:+.2f} ± {gain[1]:.2f} among copies of its file, and that is taken off below")
    for s, x in found.items():
        print(f"{s}: {x['deals']:,} deals, {x['spots']:,} spots; in 100 hands the file comes there {x['often'][0]:.1f} times, the bot {x['often'][1]:.1f}")
        for _, said in SIZES:
            y = x[said]
            print(f"  {said}: his perfect play brings {str(y['file']).strip()} from the file, {str(y['bot']).strip()} from the bot, apart {str(y['apart']).strip()}")
            print("    " + both.say("WINS MORE IN ALL", *y["all"]) + (f"   {x['word']}" if said == "every size" else ""))
    print(json.dumps({"hole finder": summary(word, found)}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])

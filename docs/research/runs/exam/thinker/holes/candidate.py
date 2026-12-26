"""Reads what candidate.sh (or both.sh) wrote of the one bot that sits the exam, all machines together:

    python3 candidate.py C|C5|C-open|C5-open [ROWS_FOLDER]           it plays as its file before the river, so there is no gain to take off: the plain difference
    python3 candidate.py full|D|D2 --gain MEAN SE [ROWS_FOLDER]      the gain from the exam's own row of copies: way `all`, bb/100, once that row is open
    python3 candidate.py full|D|D2 [ROWS_FOLDER]                     the gain from STEPS="gain"

With the reading tiny-first: C-tiny, C-open-tiny, C5-tiny, D2-tiny and so on. five-D-tiny: D's thinking on the new file `five`, held against `five` itself. C-open is C, and C5-open is C5, for somebody whom its council doesn't know, as the finder's opponent: the same rows.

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
RIVER_ALONE = ("C", "C5")          # they play as their file before the river
NEEDS = {w + tag: {"river": 80, "turn": 240} for w in RIVER_ALONE for tag in ("", "-tiny")} | {w: {"river": 80, "turn": 240, "gain": 200} for w in ("D-tiny", "five-D-tiny")}
SIZES = ((0, "every size"), (1, "the file's sizes"))


def bot(word):
    """The bot without its reading."""
    return word.removesuffix("-tiny")


def street(folder, word, name, gain):
    """The figures of a street by the way to choose: what he wins more from the bot, its error, and the limit's word. Without a gain: the bot must come to the
    street exactly as its file, in every spot, and the plain difference counts."""
    paths = sorted(glob.glob(os.path.join(folder, f"{word}-{name}-*.jsonl")))
    needs = NEEDS.get(word, both.NEEDS)[name]
    twice = len({r["number"] for r in both.holes.rows(paths)}) > needs
    spots, deals, _, often = both.spots(paths, needs * (1 + twice))
    out = {"deals": deals, "spots": len(spots), "often": often}
    plain = both.holes.figures(*both.holes.look(paths)[:2]) if gain is None else None
    assert plain is None or plain["same"], "the bot doesn't play as its file before the street: it needs a gain"
    for how, said in SIZES:
        each = [both.holes.Mean(deals, [x[who][how] for x in spots.values()]) for who in (0, 1)]
        more = both.holes.Mean(deals, [x[1][how] - x[0][how] for x in spots.values()])
        out[said] = {"file": each[0], "bot": each[1], "apart": more, "all": (plain[said]["total"].mean, plain[said]["total"].se) if plain else (more.mean - gain[0], math.hypot(more.se, gain[1]))}
    m, e = out["every size"]["all"]
    says = both.verdict(m, e)
    out["word"] = "BETWEEN after twice the deals: the owner decides" if says.startswith("BETWEEN") and twice else says
    return out


def summary(word, found):
    """For the kit's settings: whether the finder clears the bot, and why."""
    words = [found[s]["word"] for s in STREETS]
    holds = all(w == "NO HOLE" for w in words)          # the kit wants yes or no: "between" doesn't clear him
    said = "; ".join(f"on the {s} a perfect opponent wins {found[s]['every size']['all'][0]:+.1f} ± {found[s]['every size']['all'][1]:.1f} more from it than from its file: {found[s]['word'].lower()}" for s in STREETS)
    return {"holds": holds, "said": f"{word}: {said}"}


def main(args):
    gain = None
    if "--gain" in args:
        at = args.index("--gain")
        gain, args = tuple(float(x) for x in args[at + 1:at + 3]), args[:at] + args[at + 3:]
    word, folder = args[0], args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "rows")
    assert bot(word).removesuffix("-open") in ("full", "D", "D2", "five-D", *RIVER_ALONE), word
    rows_of = word.replace("-open", "")
    assert gain is None or bot(rows_of) not in RIVER_ALONE, f"{word} plays as its file before the river: no gain"
    if gain is None and bot(rows_of) not in RIVER_ALONE:
        rows, needs = both.forks.rows_of(sorted(glob.glob(os.path.join(folder, f"{rows_of}-gain-*.jsonl")))), NEEDS.get(rows_of, both.NEEDS)["gain"]
        assert len(rows) == needs == len({r["number"] for r in rows}), f"{len(rows)} of {needs} table numbers of the gain"
        gain = both.forks.read(rows, lambda r: r["arms"][-1]["ways"][both.WAY])[:2]
    # Both streets are opened together or not at all.
    found = {s: street(folder, rows_of, s, gain) for s in STREETS}
    print(f"{word}: it plays as its file before the river, so nothing is taken off below" if gain is None else f"{word}: it wins {gain[0]:+.2f} ± {gain[1]:.2f} among copies of its file, and that is taken off below")
    for s, x in found.items():
        print(f"{s}: {x['deals']:,} deals, {x['spots']:,} spots; in 100 hands the file comes there {x['often'][0]:.1f} times, the bot {x['often'][1]:.1f}")
        for _, said in SIZES:
            y = x[said]
            print(f"  {said}: his perfect play brings {str(y['file']).strip()} from the file, {str(y['bot']).strip()} from the bot, apart {str(y['apart']).strip()}")
            print("    " + both.say("WINS MORE IN ALL", *y["all"]) + (f"   {x['word']}" if said == "every size" else ""))
    print(json.dumps({"hole finder": summary(word, found)}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])

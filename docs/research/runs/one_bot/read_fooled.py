"""Reads fooled.sh's rows by the rule of FOOLED.md: python3 read_fooled.py C DIR        or   python3 read_fooled.py D DIR DIR_OF_C   or   python3 read_fooled.py five DIR   (DIR has rows/ATTACKER-SET.jsonl)

Every figure is what the attacker wins more a hand than from five plain files, in big blinds, by the forks. The error is over the sets of notes. --practice: whatever is there.
"""

import glob
import json
import math
import os
import re
import sys

OPEN, ALLOWED, PRICE = 8, 5.0, 0.30


def mean(x):
    m = sum(x) / len(x)
    return m, math.sqrt(sum((y - m) ** 2 for y in x) / (len(x) - 1) / len(x)) if len(x) > 1 else math.nan


def load(folder, who):
    out = {}
    for path in glob.glob(f"{folder}/rows/{who}-*.jsonl"):
        out[int(re.search(r"-(\d+)\.jsonl$", path)[1])] = [json.loads(line) for line in open(path)]
    return out


def verdict(m, s):
    """The three lines for one attacker: (passed, failed, what is wrong)."""
    top, low = (lambda x: OPEN * (x[0] + 1.645 * x[1])), (lambda x: OPEN * (x[0] - 1.645 * x[1]))
    dear = s[0] - 2 * s[1] > PRICE
    broken = dear and m[0] - 2 * m[1] > 0
    failed = low(m) > ALLOWED or low(s) > ALLOWED or broken
    return top(m) < ALLOWED and top(s) < ALLOWED and not broken, failed, dear, broken, top(m), top(s)


def main(words):
    practice = "--practice" in words
    bot, folder, *other = [x for x in words if not x.startswith("--")]
    sets, count = 40, {"C": 12, "D": 6, "five": 6}[bot]
    than = "from the council alone on the same file, its notes" if bot == "five" else "from today's best with the same"
    best = "" if bot == "five" else " (today's best)"
    say, good, bad, whole = [], [], [], True
    for who in ("trap6", "fcpa6"):
        rows = load(folder, who)
        if other:
            alone = {r["number"]: r for x in load(other[0], who).values() for r in x}
            for x in rows.values():
                for r in x:
                    assert alone[r["number"]]["file"] == r["file"], f"{who} {r['number']}: other cards than C's"
                    r["arms"].append(alone[r["number"]]["arms"][2])
        flat = [r for x in rows.values() for r in x]
        n, odd = sum(r["hands"] for r in flat), sum(a["odd"] for r in flat for a in r["arms"])
        whole &= len(rows) == sets and all(len(x) == count for x in rows.values()) and odd == 0
        print(f"{who}: {len(rows)} sets of notes, {n} hands, {sum(r['seconds'] for r in flat) / n:.2f} core s a hand, odd {odd}")
        a_hand = lambda get: mean([sum(get(r["arms"]) for r in x) / sum(r["hands"] for r in x) / 100 for x in rows.values()])
        got = {}
        for key, name, get in [
            ("", f"{bot}, notes shut", lambda a, k: a[0][k]),
            ("", f"the council with {bot}, fooled", lambda a, k: a[1][k]),
            ("S0", "S0: the council alone, fooled", lambda a, k: a[2][k]),
            ("S", f"S: fooling the council with {bot}", lambda a, k: a[1][k] - a[0][k]),
            ("M", f"M: the council with {bot} less the council alone, both fooled", lambda a, k: a[1][k] - a[2][k]),
        ]:
            forks = a_hand(lambda arms: get([{"x": a["ways"][2]} for a in arms], "x"))
            chips = a_hand(lambda arms: get(arms, "chips"))
            got[key] = forks
            print(f"  {name:62} {forks[0]:+7.3f} ± {forks[1]:5.3f}   by the chips {chips[0]:+6.2f} ± {chips[1]:4.2f}")
        passed, failed, dear, broken, top_m, top_s = verdict(got["M"], got["S"])
        good.append(passed)
        bad.append(failed)
        print(f"  over a session with {OPEN} of 100 hands open, upper 95% bounds: M {top_m:+.2f}, S {top_s:+.2f} bb/100 (limit {ALLOWED:g})")
        print(f"  S above {PRICE:.2f} by two errors: {'yes' if dear else 'no'}{', and M above 0 by two errors: line 3 breaks' if broken else ', but M is not above 0 by two errors: line 3 holds' if dear else ''}")
        print(f"  the council alone{best}: S0 {'IS' if got['S0'][0] - 2 * got['S0'][1] > PRICE else 'is not'} above {PRICE:.2f} by two errors")
        print(f"  {who}: {'passed' if passed else 'FAILED' if failed else 'still open'}")
        say.append(f"{who} wins {got['M'][0]:+.2f} ± {got['M'][1]:.2f} big blinds a hand more from it than {than} fooled{'' if bot == 'five' else ' notes'} (at most {top_m:+.1f} bb/100 over a session, {ALLOWED:g} allowed)")
    thinkers = [r for x in load(folder, "thinkers").values() for r in x]
    if thinkers:
        n = sum(r["hands"] for r in thinkers)
        print(f"among five that think as {bot}: {len(thinkers)} sessions, {n} hands, odd {sum(a['odd'] for r in thinkers for a in r['arms'])}; it decides nothing")
        for k, name in enumerate(["the council alone", f"the council with {bot}"]):
            m, e = mean([r["arms"][k]["ways"][2] / r["hands"] for r in thinkers])
            print(f"  {name:28} {m:+6.2f} ± {e:4.2f} bb/100 more than the file; other chances than the file's in {sum(r['arms'][k]['forks'] for r in thinkers)} of {sum(r['arms'][k]['decisions'] for r in thinkers)} decisions")
    if not whole and not practice:
        sys.exit("NOT WHOLE, or odd isn't 0: no answer")
    answer = "passed" if all(good) else "FAILED" if any(bad) else "still open"
    print(f"\nTHE ANSWER for {bot}: {answer}" + (" (practice, it means nothing)" if practice else ""))
    print(json.dumps({"somebody who fools the notes": {"holds": all(good), "said": f"{answer}, 40 sets of fooled notes: " + "; ".join(say) + "."}}, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1:])

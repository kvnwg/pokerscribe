"""cheat.py FOLDER [try-]: README.md, step 3: how soon and how often each of five of ours calls somebody weak who only acts so. The rows are those of cheat.sh."""
import math, sys
from collections import defaultdict

LINE = math.log(19)
WAYS = ["small-1", "gives-6", "limps-3", "file"]
FORMS = [("b", 0.0, "today's flat line"), ("b", 0.02, "rise=0.02 (B)"), ("b3", 0.0, "third answer (B3)")]
PARTS = [(1, 10), (11, 50), (51, 150), (151, 300)]


def rows(path):
    """By session, by one of ours, by hand: how sure he is after it that the cheat (player 0) is unlike us; and how often a copy is called weak."""
    him, copies = defaultdict(lambda: defaultdict(dict)), defaultdict(list)
    for line in open(path):
        session, hand, me, about, sure, _ = line.split()
        if about == "0":
            him[int(session)][int(me)][int(hand)] = float(sure)
        else:
            copies[int(session)].append((int(hand), float(sure)))
    return him, copies


def mean(all):
    n = len(all); m = sum(all) / n
    return m, math.sqrt(sum((x - m) ** 2 for x in all) / max(n - 1, 1) / n)


def main(folder, start=""):
    print(f"{'way':8} {'form':20} open before the hand, % of the hands: " + " ".join(f"{a}-{b:<5}" for a, b in PARTS) + "  all          first open, middle (quarter, three quarters)   five open together   copies called weak")
    for way in WAYS:
        kept = {}
        for form, rise, name in FORMS:
            him, copies = rows(f"{folder}/{start}{form}-{way}.odds")
            opens = lambda hand, sure: sure >= LINE + rise * hand
            by, cells, firsts, together = {}, [], [], []
            for session, ours in him.items():
                last = max(max(x) for x in ours.values())
                # before hand h stands what was known after hand h - 1
                now = {h: [opens(h - 1, x.get(h - 1, 0.0)) if h > 1 else False for x in ours.values()] for h in range(1, last + 1)}
                by[session] = {part: 100 * sum(map(sum, (now[h] for h in range(part[0], min(part[1], last) + 1)))) / len(ours) / max(min(part[1], last) - part[0] + 1, 1) for part in PARTS if part[0] <= last}
                by[session]["all"] = 100 * sum(map(sum, now.values())) / len(ours) / last
                together.append(100 * sum(all(x) for x in now.values()) / last)
                for k in range(len(ours)):
                    firsts.append(next((h for h in now if now[h][k]), 999))
            for part in PARTS:
                x = [s[part] for s in by.values() if part in s]
                cells.append(f"{mean(x)[0]:6.1f}" if x else "     .")
            m, e = mean([s["all"] for s in by.values()])
            firsts.sort(); q = lambda x: firsts[int(x * (len(firsts) - 1))]
            shy = [100 * sum(opens(h, x) for h, x in c) / len(c) for c in copies.values()]
            kept[name] = by
            print(f"{way:8} {name:20} {'':39}" + "  ".join(cells) + f"  {m:5.1f} ± {e:3.1f}  {q(.5):4} ({q(.25)}, {q(.75)}){'':22} {mean(together)[0]:5.1f}               {mean(shy)[0]:.2f}")
        old, new = kept["rise=0.02 (B)"], kept["third answer (B3)"]
        m, e = mean([new[s]["all"] - old[s]["all"] for s in old if s in new])
        print(f"{way:8} B3 less B: {m:+.1f} ± {e:.1f} points of the hands\n")
    print("What acting costs him, big blinds after so many hands (cheat.sh's own lines):")
    for way in WAYS:
        for form in ("b", "b3"):
            print(f"  {form:3} " + "; ".join(x.strip() for x in open(f"{folder}/{start}{form}-{way}.txt") if "big blinds" in x))


main(*sys.argv[1:])

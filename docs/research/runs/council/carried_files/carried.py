"""README.md: carried.py ROWS look | pick SIZES | count SET. ROWS: the folder of track.sh.
look: the `try` evenings; for each file, whole and cut, how much it closes against each examiner whose own file it isn't. Decides nothing.
pick: the practice evenings: every set of files that are all cut at the same street. SIZES: a file with lines `GUESS MB`, a guess being NAME-1, -2 or -3 (cut before the flop, the turn, the river).
Rows of one table that were played with other guesses on other machines (`practice-gut.schoolA+schoolC.csv`) are joined by session, player and hand, and refused if anything else in them differs.
count: the counted evenings, once, for one set, its guesses joined by +."""
import csv, glob, itertools, math, os, sys
import numpy as np
KINDS, EXAMINERS, GATE = ("folk", "formula", "amateur", "learned", "gut"), ("second", "small", "out"), math.log(19)


def lines(path):
    """A file of rows: by session, player and hand everything that has nothing to do with the guesses, and the guesses' columns."""
    rows = csv.reader(x for x in open(path) if not x.startswith("#"))
    head = next(rows); at = head.index("file"); base, own, by = {}, [], []
    for i, r in enumerate(rows):
        base[r[1], r[2], r[4]] = i; own.append((r[3], r[6:at], float(r[5]), float(r[at]))); by.append([float(x) for x in r[at + 1:]])
    return base, own, head[at + 1:], np.array(by, dtype=np.float32).reshape(len(own), -1)


def joined(paths):
    """The same evenings, played on several machines with other guesses, as one. Refused if they aren't the same evenings: other hands, other moves, or our own file and the notes say something else."""
    first, *more = map(lines, paths); names, by = list(first[2]), [first[3]]
    for path, (base, own, head, cells) in zip(paths[1:], more):
        no = lambda what: sys.exit(f"{path} and {paths[0]} aren't the same evenings: {what}")
        if base != first[0]: no("other sessions, players or hands")
        for k, (a, b) in enumerate(zip(first[1], own)):
            if a[:2] != b[:2]: no(f"row {k}: {a[:2]} and {b[:2]}")
            if abs(a[2] - b[2]) > 0.0015 or abs(a[3] - b[3]) > 0.0015: no(f"row {k}: the notes and our file say {a[2:]} and {b[2:]}")
        for i, n in enumerate(head):
            if n in names:      # played twice
                if np.abs(np.concatenate(by, 1)[:, names.index(n)] - cells[:, i]).max() > 0.0015: no(f"{n} says something else")
            else: names.append(n); by.append(cells[:, i:i + 1])
    return first[0], first[1], names, np.concatenate(by, 1)


def load(paths, weak):
    """By player: his session, and before each hand from the second on how sure today's notes are, and how much better each guess explains him than our own file."""
    base, own, names, by = joined(paths); all_ = {}
    for (session, player, hand), i in base.items():
        if own[i][0] == weak: all_.setdefault((int(session), int(player)), []).append((int(hand), i))
    who = sorted(all_); at = np.array([[i for _, i in sorted(all_[k])] for k in who]); sure = np.array([x[2] for x in own], dtype=np.float32); ours = np.array([x[3] for x in own], dtype=np.float32)
    return np.array([k[0] for k in who]), sure[at][:, 1:], {n: (by[:, i] - ours)[at][:, 1:] for i, n in enumerate(names)}


def is_open(group, guesses, rise=0.0):
    _, sure, by = group; n = np.arange(1, sure.shape[1] + 1)
    s = sure - np.maximum(0, np.max([by[g] for g in guesses], axis=0)) if guesses else sure
    return s >= GATE + rise * n


class Evenings:
    def __init__(self, folder, which):
        path = lambda x: sorted(glob.glob(os.path.join(folder, f"{which}-{x}.csv")) + glob.glob(os.path.join(folder, f"{which}-{x}.*.csv")))
        self.strong = {x: load(path("strong-" + x), "0") for x in EXAMINERS if path("strong-" + x)}
        self.weak = {k: load(path(k), "1") for k in KINDS if path(k)}; self.copies = load(path("copies"), "0")
        if len(self.strong) < 3 or len(self.weak) < 5: print(f"NOT WHOLE: only {list(self.strong)} and {list(self.weak)}")
        groups = [*self.strong.values(), *self.weak.values(), self.copies]; everywhere = set.intersection(*(set(g[2]) for g in groups))
        if gone := set.union(*(set(g[2]) for g in groups)) - everywhere: print(f"left out, because not every table has them: {sorted(gone)}")
        for g in groups: [g[2].pop(n) for n in gone if n in g[2]]
        self.names = everywhere
        print(f"{which}: strangers {[len(g[0]) for g in self.strong.values()]}, weak ones {[len(g[0]) for g in self.weak.values()]}, copies {len(self.copies[0])}")

    def read(self, guesses, rise=0.0):
        s = [100 * is_open(g, guesses, rise).mean() for g in self.strong.values()]
        w = [100 * is_open(g, guesses, rise).mean() for g in self.weak.values()]
        return s, w, 100 * is_open(self.copies, guesses, rise).mean()

    def show(self, name, guesses, rise=0.0):
        s, w, c = self.read(guesses, rise)
        print(f"{name:34} strangers " + ", ".join(f"{k} {x:5.2f}" for k, x in zip(self.strong, s)) + f", mean {np.mean(s):5.2f}% | weak {np.mean(w):.1f}% (" + ", ".join(f"{k} {x:.0f}" for k, x in zip(KINDS, w)) + f") | copies {c:.2f}%")

    def bar(self, guesses):
        """The mean over rise=0.02's, at each examiner no more, the weak ones' points less: passed or not."""
        (s, w, c), (s0, w0, _), (_, _, c0) = self.read(guesses), self.read([], 0.02), self.read([])
        ratio, less = np.mean(s) / np.mean(s0), np.mean(w) - np.mean(w0)
        return ratio, less, ratio <= 0.5 and all(a <= b for a, b in zip(s, s0)) and less >= -2 and c <= c0 + 1e-9

    def range(self, guesses, rounds=2000):
        rng = np.random.default_rng(1); a, b = [], []
        for g in self.strong.values():
            ids = np.unique(g[0]); one, two = (np.array([m[g[0] == i].mean() for i in ids]) for m in (is_open(g, guesses).mean(1), is_open(g, [], 0.02).mean(1)))
            at = rng.integers(0, len(ids), (rounds, len(ids))); a.append(one[at].mean(1)); b.append(two[at].mean(1))
        return np.percentile(np.mean(a, 0) / np.maximum(np.mean(b, 0), 1e-9), [2.5, 97.5])


def look(e):
    e.show("today's line", []); e.show("rise=0.02", [], 0.02)
    names = list(next(iter(e.strong.values()))[2]); base = {k: 100 * is_open(g, [], 0.02).mean() for k, g in e.strong.items()}
    print("open hands over those of rise=0.02, by examiner (his own file as the guess is the ceiling, in brackets), then the weak ones' points less than rise=0.02:")
    for n in names:
        own = n.split("-")[0]
        cells = [f"({x:.2f})" if k == own else f" {x:.2f} " for k, g in e.strong.items() for x in [100 * is_open(g, [n]).mean() / max(base[k], 1e-9)]]
        print(f"  {n:16} " + "  ".join(f"{k} {c}" for k, c in zip(e.strong, cells)) + f"   weak {e.bar([n])[1]:+.1f}")
    print("every other file together, whole and cut before the river, the turn and the flop:")
    files = sorted({n for n in names if not n[-2:] in ("-1", "-2", "-3")}, key=names.index)
    for cut in ("", "-3", "-2", "-1"):
        cells = [100 * is_open(g, [f + cut for f in files if f != k]).mean() / max(base[k], 1e-9) for k, g in e.strong.items()]
        print(f"  {'whole' if not cut else 'cut ' + cut[1:]:16} " + "  ".join(f"{k} {c:.2f}" for k, c in zip(e.strong, cells)) + f"  mean {np.mean(cells):.2f}   weak {e.bar([f + cut for f in files])[1]:+.1f}")


def pick(e, sizes):
    mb = {x.split()[0]: float(x.split()[1]) for x in open(sizes) if x.strip() and not x.startswith("#") and x.split()[0] in e.names}
    e.show("today's line", []); e.show("rise=0.02", [], 0.02); got = []
    cut = lambda x: x[-2:] if x[-2:] in ("-1", "-2", "-3") else ""
    for c in ("-3", "-2", "-1"):
        same = [x for x in mb if cut(x) == c]
        for s in (s for k in range(1, len(same) + 1) for s in itertools.combinations(same, k)):
            got.append((*e.bar(list(s)), sum(mb[x] for x in s), s))
    got.sort(key=lambda x: x[0])
    for limit in (100, 400, 1e9):
        inside = [x for x in got if x[3] <= limit]
        print(f"-- at most {limit:.0f} MB, {len(inside)} sets, {sum(bool(x[2]) for x in inside)} pass:")
        for ratio, less, ok, size, s in ([x for x in inside if x[2]] or inside)[:8]: print(f"  {ratio:.2f} times, weak {less:+.1f}, {size:6.1f} MB, {'passes' if ok else 'fails '}  {'+'.join(s)}")
    best = next((x for x in got if x[2] and x[3] <= 400), None)
    if not best: print("PICKED: nothing passes within 400 MB"); return
    light = next((x for x in got if x[2] and x[3] <= 100 and x[0] <= 1.25 * best[0]), None); best = light or best
    print("PICKED: " + "+".join(best[4])); e.show("+".join(best[4]), list(best[4]))


def count(e, s):
    e.show("today's line", []); e.show("rise=0.02", [], 0.02); e.show("+".join(s), s)
    ratio, less, ok = e.bar(s); lo, hi = e.range(s)
    print(f"against strangers {ratio:.2f} times as often open as rise=0.02 ({lo:.2f} to {hi:.2f}), against weak ones {less:+.1f} points: {'PASSED' if ok else 'NOT PASSED'}")


def main():
    folder, what = sys.argv[1:3]; e = Evenings(folder, os.environ.get("WHICH") or {"look": "try", "pick": "practice", "count": "counted"}[what])
    look(e) if what == "look" else pick(e, sys.argv[3]) if what == "pick" else count(e, sys.argv[3].split("+"))


main()

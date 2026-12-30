"""The learner for the answers, tried out before it is built into the engine (README.md here, step 1).

    python3 answers.py prior DATA/train OUT.npz [--without=G,T]                 what a made-up player's numbers usually are, from hands with known cards
    python3 answers.py bits DATA/choose PRIORDIR [--crowds=G,T] [--rows=FILE]   bits an answer against the council's own models, every crowd by a prior that never met it

    python3 answers.py show ROWS.npz                                            the same table again
    python3 answers.py file PRIOR.npz answers.bin                               a first guess for the engine

`bits.rs --answers` writes the tables, data.sh runs it. Needs numpy.
"""

import json
import multiprocessing
import os
import pathlib
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "reading"))

CROWDS = ["G", "T", "D", "R", "folk", "gut"]
FIELDS = ["hand", "who", "turn", "street", "did", "up", "bet", "call", "pot", "most", "live", "can", "raises", "put", "ours", "button", "to", "cell", "start", "place", "draw", "sees"]
FOLD, CHECK, CALL, RAISE = range(4)
COULD = 64
FLOOR = 0.01

# The numbers of a player, by what is asked: entering the pot, answering a raise before the flop, answering a bet after it, betting himself after it. Staying in and raising each.
ENTER, BEFORE, AFTER, LEAD = range(4)
STAY = [6, 10, 16, 0]
UP = [5, 7, 12, 13]
SIZES = [s + u for s, u in zip(STAY, UP)]
START = np.cumsum([0] + SIZES)
D = int(START[-1])


def words(block, x, place, draw, sees):
    """What the formula sees: (stay, raise), [decision, hand, number]. `x`: the spot, by name, each [n, 1]; `place`, `draw`, `sees`: [n, hands]."""
    z = 2 * place - 1
    one = np.ones_like(z)
    b = lambda y: np.broadcast_to(y, z.shape)
    pack = lambda y: np.stack([np.asarray(v, dtype=np.float32) for v in y], -1) if y else np.zeros(z.shape + (0,), dtype=np.float32)
    more = x["live"] - 1
    if block == ENTER:
        top = np.maximum(z - 0.6, 0) * 2.5
        small, late, limps = x["put"] == 0.5, (x["button"] == 0) | (x["button"] == 5), np.minimum((x["pot"] - 1.5) / 2, 2)
        return pack([one, z, top, b(small), b(late), b(limps)]), pack([one, z, top, b(late), b(limps)])
    turn, river, again = x["street"] == 2, x["street"] == 3, x["raises"] >= 2
    if block == LEAD:
        top, low = np.maximum(z - 0.5, 0) * 2, np.maximum(-z - 0.2, 0)
        return pack([]), pack([one, z, top, low, draw == 2, sees >= 1, sees >= 2, sees >= 3, b(turn), b(river), b(more / 2), b(np.log2(x["pot"] / 5) / 2), b(x["button"] == 0)])
    price = 4 * (x["call"] / (x["pot"] + x["call"]) - 0.25)
    if block == BEFORE:
        top = np.maximum(z - 0.6, 0) * 2.5
        size = np.log2(x["bet"] / 3) / 2
        stay = [one, z, top, b(size), b(size) * z, b(again), b(price), b(np.minimum(x["put"], 4) / 2), b(more / 2), b(x["button"] == 2)]
        return pack(stay), pack([one, z, top, b(size), b(again), b(more / 2), b(price)])
    top = np.maximum(z - 0.5, 0) * 2
    deep = np.log2(np.maximum(x["call"], 0.5) / 4) / 2
    stay = [one, z, top, draw == 1, draw == 2, sees >= 1, sees >= 2, sees >= 3, b(price), b(price) * z, b(deep), b(deep) * z, b(turn), b(river), b(more / 2), b(again)]
    return pack(stay), pack([one, z, top, draw == 2, sees >= 2, sees >= 3, b(price), b(deep), b(turn), b(river), b(more / 2), b(again)])


def read(folder, maker, session, part, table):
    x = np.fromfile(f"{folder}/{maker}-{session}.{part}", dtype="<f4").reshape(-1, len(FIELDS) + (3 * COULD if table else 0))
    return {k: x[:, i] for i, k in enumerate(FIELDS)}, x[:, len(FIELDS):].reshape(len(x), -1, 3)


class Asked:
    """Decisions of one block: the formula's words for each hand (the one he had, or those he could have had), and what he did."""

    def __init__(self, block, x, stay, up):
        self.block, self.x, self.stay, self.up = block, x, stay, up

    def take(self, mask):
        return Asked(self.block, {k: v[mask] for k, v in self.x.items()}, self.stay[mask], self.up[mask])


def of_session(folder, maker, session, table):
    """The decisions of a session, block by block: by the hands he had, and (`table`) by those he could have had."""
    before, could_before = read(folder, maker, session, "before", table)
    after, could_after = read(folder, maker, session, "after", table)
    masks = [(before, could_before, before["bet"] <= 1), (before, could_before, before["bet"] > 1), (after, could_after, after["call"] > 0), (after, could_after, after["call"] <= 0)]
    out = []
    for block, (rows, could, mask) in enumerate(masks):
        rows = {k: v[mask] for k, v in rows.items()}
        x = {k: v[:, None] for k, v in rows.items()}
        c = could[mask]
        out.append((Asked(block, rows, *words(block, x, x["place"], x["draw"], x["sees"])), Asked(block, rows, *words(block, x, c[:, :, 0], c[:, :, 1], c[:, :, 2])) if table else None))
    return out


def soft(v):
    return 1 / (1 + np.exp(-np.clip(v, -30, 30)))


def said(b, t):
    """The chance of what he did, by hand, and those of staying in and of raising then."""
    a = t[START[b.block]:START[b.block + 1]].astype(np.float32)
    s = STAY[b.block]
    did, can = b.x["did"][:, None], b.x["can"][:, None] > 0
    raises = np.where(can, soft(b.up @ a[s:]), 0.0)
    stays = np.where(b.x["call"][:, None] > 0, soft(b.stay @ a[:s]), 1.0) if s else np.ones_like(raises)
    return np.where(did == FOLD, 1 - stays, np.where(did == RAISE, stays * raises, stays * (1 - raises))), stays, raises


class Player:
    """What was seen of one player: his hands whose cards are known, and those that could have been anything."""

    def __init__(self, groups):
        self.groups = []
        for bs in groups:
            bs = [b for b in bs if len(b.x["who"])]
            if bs:
                hands = np.unique(np.concatenate([b.x["hand"] for b in bs]))
                self.groups.append((bs, [np.searchsorted(hands, b.x["hand"]) for b in bs], len(hands), bs[0].up.shape[1]))

    def seen(self, t):
        """The logarithm of the chance of everything he did."""
        return sum(self.hands(g, t)[0] for g in self.groups)

    def hands(self, group, t):
        bs, at, n, k = group
        out, says = np.zeros((n, k)), [said(b, t) for b in bs]
        for (p, _, _), i in zip(says, at):
            np.add.at(out, i, np.log(np.maximum(p, 1e-12)))
        best = out.max(1, keepdims=True)
        w = np.exp(out - best)
        total = w.sum(1, keepdims=True)
        return (best[:, 0] + np.log(total[:, 0] / k)).sum(), w / total, says

    def slope(self, t):
        g, h = np.zeros(D), np.zeros((D, D))
        for group in self.groups:
            _, likely, says = self.hands(group, t)
            for b, i, (_, stays, raises) in zip(group[0], group[1], says):
                w, s, o = likely[i], STAY[b.block], START[b.block]
                did = b.x["did"][:, None]
                asked, could = (b.x["call"][:, None] > 0) * w, w * ((did != FOLD) & (b.x["can"][:, None] > 0))
                for x, a, y, yes, m in ((b.stay, o, stays, did != FOLD, asked), (b.up, o + s, raises, did == RAISE, could)):
                    if x.shape[-1]:
                        x, m, y = x.reshape(-1, x.shape[-1]), m.ravel(), y.ravel()
                        keep = m > 1e-5
                        x, m, y, yes = x[keep], m[keep], y[keep], np.broadcast_to(yes, likely[i].shape).ravel()[keep]
                        e = slice(a, a + x.shape[-1])
                        g[e] += (m * (yes - y)) @ x
                        h[e, e] += x.T @ (x * (m * y * (1 - y))[:, None])
        return g, h


def climb(players, t, middle, sharp, rounds, enough):
    """The likeliest numbers of all `players` at once, pulled to `middle` by the inverse covariance `sharp` of the whole row, by steps that never make it worse."""
    n = len(players)

    def worth(t):
        d = (t - middle).ravel()
        return sum(p.seen(x) for p, x in zip(players, t)) - 0.5 * d @ sharp @ d

    now = worth(t)
    for _ in range(rounds):
        full, g = sharp.copy(), -sharp @ (t - middle).ravel()
        for i, (p, x) in enumerate(zip(players, t)):
            a = slice(i * D, i * D + D)
            gi, hi = p.slope(x)
            g[a] += gi
            full[a, a] += hi
        step, size = np.linalg.solve(full, g).reshape(n, D), 1.0
        while size > 1e-2 and (new := worth(t + size * step)) < now:
            size /= 2
        if new < now:
            break
        t, gain, now = t + size * step, new - now, new
        if gain < enough:
            break
    return t


def one(job):
    folder, maker, session, middle, sharp = job
    x = of_session(folder, maker, session, False)
    out = []
    for who in range(5):
        p = Player([[known.take(known.x["who"] == who) for known, _ in x]])
        t = climb([p], middle[None].copy(), middle, sharp, 12, 1e-2)[0]
        out.append((t, np.linalg.inv(p.slope(t)[1] + sharp)))
    return out


def prior(folder, without, rounds=6):
    """The middle of all crowds, how unlike two crowds are (`between`) and two players of one (`within`): by turns the players from the prior and the prior from the players. Every
    crowd counts alike, all the wide ones together for as much as one."""
    jobs = {}
    for f in sorted(pathlib.Path(folder).glob("*.after")):
        maker, session = f.stem.rsplit("-", 1)
        if maker not in without:
            jobs.setdefault(maker, []).append(int(session))
    middle, sharp = np.zeros(D), np.eye(D) / 4
    with multiprocessing.Pool(4) as pool:
        for _ in range(rounds):
            crowds = []
            for maker, sessions in jobs.items():
                got = pool.map(one, [(folder, maker, s, middle, sharp) for s in sessions], chunksize=4)
                crowds += [(1 / len(got), x) for x in got] if maker == "wide" else [(1.0, [y for x in got for y in x])]
            weight = np.array([w for w, _ in crowds])
            weight /= weight.sum()
            means = np.array([np.mean([t for t, _ in x], 0) for _, x in crowds])
            within = sum(w * np.mean([np.outer(t - m, t - m) * len(x) / (len(x) - 1) + v for t, v in x], 0) for w, m, (_, x) in zip(weight, means, crowds))
            middle = weight @ means
            # Few crowds say little about how unlike two crowds can be in every direction, so a part of how unlike two players are is added.
            between = sum(w * np.outer(m - middle, m - middle) for w, m in zip(weight, means)) + 0.1 * within
            sharp = np.linalg.inv(within + between)
    print(f"{folder}: {len(crowds)} crowds, usual size of a number between two crowds {np.sqrt(np.diag(between)).mean():.2f}, within one {np.sqrt(np.diag(within)).mean():.2f}")
    # A tighter guess than the made-up players' own foretold every crowd that it had never met better (tried on the choosing players).
    return middle, 0.6 * between, 0.6 * within


def table(players, t, middle, between, within):
    """All five together: what they have in common, and each one's own numbers."""
    n = len(players)
    inside, outside = np.linalg.inv(within), np.linalg.inv(between)
    # The five as one long row of numbers, with the table's middle summed out.
    shared = inside @ np.linalg.inv(outside + n * inside) @ inside
    sharp = np.kron(np.eye(n), inside) - np.kron(np.ones((n, n)), shared)
    t = climb(players, np.tile(middle, (n, 1)) if t is None else t, middle, sharp, 30, 0.05)
    return np.linalg.solve(outside + n * inside, outside @ middle + inside @ t.sum(0)), t


def judged(job):
    """One session: by the hands seen, bits of the council's models and of the learner for each answer of the test hands."""
    import bits

    folder, maker, session, (middle, between, within) = job
    about = json.load(open(f"{folder}/told/{maker}.json"))
    base = bits.Session(f"{folder}/told", maker, session, about)
    fitted = bits.Fitted(f"{folder}/told", maker, session, about, base, 0)
    x = of_session(folder, maker, session, True)
    first = 300
    key = {(int(w), int(h), int(t)): i for i, (w, h, t) in enumerate(zip(base.rows["who"], base.rows["hand"], base.rows["turn"]))}
    truth = bits.of_truth(base)
    # The test hands: by player and hand his moves in their order.
    order = sorted((int(h), int(w), int(t), b, i) for b, (known, _) in enumerate(x) for i, (h, w, t) in enumerate(zip(known.x["hand"], known.x["who"], known.x["turn"])) if h >= first)
    out, t = [], None
    for at, n in enumerate(about["at"]):
        council = bits.says(fitted, about, list("GTDR"), at)
        away = bits.says(fitted, about, [k for k in "GTDR" if k not in bits.RELATED.get(maker, "")], at)
        see = lambda b, who, up: b.take((b.x["who"] == who) & (b.x["hand"] < n) & ((b.x["up"] > 0) == up))
        players = [Player([[see(known, who, True) for known, _ in x], [see(hidden, who, False) for _, hidden in x]]) for who in range(5)]
        m, t = table(players, t, middle, between, within)
        ways = [t, np.tile(m, (5, 1)), np.tile(middle, (5, 1))]
        if n == 300:  # the same with every card known
            ways.append(table([Player([[known.take((known.x["who"] == who) & (known.x["hand"] < n)) for known, _ in x]]) for who in range(5)], None, middle, between, within)[1])
        p = [[[said(b, y[who])[0] if len(b.x["who"]) else None for b in pair] for who in range(5) for pair in x] for y in ways]
        likely, now = None, None
        for h, who, turn, b, i in order:
            if (h, who) != now:
                now, likely = (h, who), [np.ones(COULD) / COULD for _ in ways]
            row = []
            for k, q in enumerate(p):
                known, hidden = q[who * 4 + b]
                together = likely[k] * hidden[i]
                row += [known[i, 0], together.sum() / likely[k].sum()]
                likely[k] = together + 1e-12
            row += row[:2] * (4 - len(ways))
            if b in (BEFORE, AFTER):
                j = key[(who, h - first, turn)]
                r = x[b][0].x
                two = np.log(2)
                out.append([session, n, b, who, r["did"][i], r["pot"][i], -truth["with"][j] / two, -council["with"][j] / two, -council["move"][j] / two, -away["with"][j] / two, -away["move"][j] / two]
                           + [-np.log2(max(FLOOR + (1 - 1.5 * FLOOR) * v, bits.LEAST_SHOWN)) for v in row])
    return np.array(out)


N, BLOCK, POT, TRUTH, FOUR, FOUR_MOVE, AWAY, AWAY_MOVE, LEARNER, LEARNER_MOVE, COMMON, _, PRIOR, _, KNOWN = 1, 2, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17


def show(rows):
    cell = lambda m, e: f"{m:+.3f} ± {e:.3f}"
    error = lambda d: (np.mean(d), np.std(d, ddof=1) / len(d) ** 0.5)

    def lead(column, against=AWAY, pick=lambda x: x[:, N] > 0):
        def of(sessions):
            d = []
            for x in sessions:
                y = x[pick(x)]
                if len(y):
                    d.append(np.mean([np.mean(z[:, against] - z[:, column]) for n in np.unique(y[:, N]) if len(z := y[y[:, N] == n])]))
            return error(d)
        return of

    makers = list(rows)
    rows = {m: [x.astype(float) for x in y] for m, y in rows.items()}
    print("Bits an answer. Ahead of the council's models is +, with one standard error over sessions. Sessions: " + ", ".join(f"{m} {len(rows[m])}" for m in makers))
    print("\n| | " + " | ".join(makers) + " | Mean |\n| --- |" + " ---: |" * (len(makers) + 1))

    def line(name, of):
        got = [of(rows[m]) for m in makers]
        print(f"| {name} | " + " | ".join(cell(*g) for g in got) + f" | {cell(np.mean([g[0] for g in got]), np.sqrt(sum(g[1] ** 2 for g in got)) / len(got))} |")

    plain = lambda c: lambda r: error([x[:, c].mean() for x in r])
    line("Bits of the council's models, without the crowd's relatives", plain(AWAY))
    line("... all four kinds", plain(FOUR))
    line("... of the truth (0 at gut: unknown)", plain(TRUTH))
    line("**The learner, ahead by**", lead(LEARNER))
    for n in (10, 30, 100, 300):
        line(f"... after {n} hands", lead(LEARNER, pick=lambda x, n=n: x[:, N] == n))
    line("... bets after the flop", lead(LEARNER, pick=lambda x: x[:, BLOCK] == AFTER))
    line("... raises before it", lead(LEARNER, pick=lambda x: x[:, BLOCK] == BEFORE))
    line("... in pots of 15 blinds and more", lead(LEARNER, pick=lambda x: x[:, POT] >= 15))
    line("... the move, without the cards", lead(LEARNER_MOVE, AWAY_MOVE))
    line("**... against all four kinds**", lead(LEARNER, FOUR))
    for name, theirs in (("without the relatives", AWAY), ("all four kinds", FOUR)):
        for w in (0.25, 0.5, 0.75):
            mixed = lambda c, w=w, theirs=theirs: lambda r: lead(-1, theirs)([np.c_[x, -np.log2(w * 2 ** -x[:, c] + (1 - w) * 2 ** -x[:, theirs])] for x in r])
            line(f"The council's models, {name}, with {w} of the learner, ahead of them alone by", mixed(LEARNER))
    line("Only what the table has in common", lead(COMMON))
    line("Only the first guess", lead(PRIOR))
    line("After 300 hands with every card known", lead(KNOWN, pick=lambda x: x[:, N] == 300))


def main():
    what, folder, *rest = sys.argv[1:]
    if what == "show":
        z = np.load(folder)
        return show({m: [z[k] for k in z if k.startswith(m + "-")] for m in CROWDS if any(k.startswith(m + "-") for k in z)})
    plain, options = [x for x in rest if not x.startswith("--")], dict(x[2:].split("=", 1) for x in rest if x.startswith("--"))
    if what == "prior":
        middle, between, within = prior(folder, [x for x in options.get("without", "").split(",") if x])
        return np.savez(plain[0], middle=middle, between=between, within=within)
    if what == "file":  # for the engine: python3 answers.py file PRIOR.npz answers.bin
        z = np.load(folder)
        return np.concatenate([z[k].ravel() for k in ("middle", "between", "within")]).astype("<f4").tofile(plain[0])
    rows = {}
    with multiprocessing.Pool(4) as pool:
        for maker in options.get("crowds", ",".join(CROWDS)).split(","):
            z = np.load(f"{plain[0]}/{maker}.npz")
            sessions = sorted(int(f.stem.rsplit("-", 1)[1]) for f in pathlib.Path(folder).glob(f"{maker}-*.after"))[:int(options.get("sessions", 1000))]
            rows[maker] = pool.map(judged, [(folder, maker, s, (z["middle"], z["between"], z["within"])) for s in sessions], chunksize=1)
    if "rows" in options:
        np.savez_compressed(options["rows"], **{f"{m}-{int(x[0, 0])}": x.astype(np.float32) for m in rows for x in rows[m]})
    show(rows)


if __name__ == "__main__":
    main()

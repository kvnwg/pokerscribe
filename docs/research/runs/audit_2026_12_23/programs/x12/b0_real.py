"""Audit test X12: the rule bot B0 in one seat among five given bots, and a strategy file in the same seat on the same
deals with the same random numbers. Offline, our own bots only, $0.

  python3 b0_real.py --bin X12 --base FILE.bps --tables K10_DIR --seats hqa,hqa,hqa,hqa,hqa --seed 5000 --first 0 --secs 2400 --out rows.json

Run it from the repository's root (it needs tools/b0_arena.py and the built pokerscribe_engine module).
Seats: hqa is the average player matched to real hands, hq0 to hq4 are five unlike ones; station, nit, tag, lag, maniac,
fish are the simulator's styles. A position number of a hand is its deal, so shards with different --first don't overlap."""
import argparse, collections, json, math, os, subprocess, sys, time

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(os.getcwd(), "tools"), os.getcwd()]
import b0_arena as ba
import pokerscribe_engine as pe

g = argparse.ArgumentParser()
for name in ("bin", "base", "tables", "seats", "out"):
    g.add_argument("--" + name, required=True)
g.add_argument("--seed", type=int, required=True)
g.add_argument("--first", type=int, default=0)
g.add_argument("--secs", type=float, required=True)
o = g.parse_args()
p = subprocess.Popen([o.bin, "--bp", o.base, "--tables", o.tables, "--seats", o.seats, "--seed", str(o.seed), "--libg", "1",
                      "--table-server", "yes", "--secs", "99999"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)


def ask(*w):
    p.stdin.write(" ".join(map(str, w)) + "\n")
    p.stdin.flush()
    return p.stdout.readline().split()


class V:
    def __init__(self, st, seat):
        self.st, self.seat, self.hole = st, seat, st.hole_cards(seat)

    @property
    def to_call(self):
        return min(self.st.max_bet - self.st.bets[self.seat], self.st.stacks[self.seat])

    def __getattr__(self, k):
        return getattr(self.st, k)


def acts(st):
    return [{"fold": "f", "check": "k", "call": "c"}.get(m["action"]) or f"r{m['amount']}" for m in st.history()]


b0 = ba.B0Player()
b0.places = 1
x, b, t0, h = [], [], time.time(), o.first
while time.time() - t0 < o.secs:
    btn, cards, board, net = ask("deal", h)
    cs = [cards[2 * i:2 * i + 2] for i in range(12)]
    st = pe.new_hand([10000] * 6, 50, 100, 0, int(btn), hole=[cs[2 * i:2 * i + 2] for i in range(6)],
                     board=[board[2 * i:2 * i + 2] for i in range(5)])
    while not st.is_terminal:
        q = st.current_player
        if q == 0:
            a = b0.act(V(st, 0))
            st.apply(a) if isinstance(a, str) else st.apply(a[0], int(a[1]))
        else:
            r = ask("opp", h, q, *acts(st))[0]
            if r[0] == "r":
                st.apply("raise", int(r[1:]))
            else:
                st.apply({"f": "fold", "k": "check", "c": "call"}[r])
    pay = st.payouts() if callable(st.payouts) else st.payouts
    x.append(pay[0] / 100)
    b.append(float(net))
    h += 1
p.kill()


def ms(v):
    m = sum(v) / len(v)
    return [round(100 * m, 2), round(100 * math.sqrt(sum((y - m) ** 2 for y in v) / (len(v) - 1) / len(v)), 2)]


if max(abs(y) for y in b) > 600:  # the server's figure is in chips
    b = [y / 100 for y in b]
print(json.dumps({"seats": o.seats, "seed": o.seed, "first": o.first, "hands": len(x), "b0": ms(x), "file": ms(b),
                  "b0_minus_file": ms([i - j for i, j in zip(x, b)]), "b0_illegal": dict(b0.illegal),
                  "seconds": round(time.time() - t0)}))
json.dump([x, b], open(o.out, "w"))

"""Audit test X15: five players in the same seat, on the same deals with the same random numbers. Offline, our own bots
only, $0.

  file    the strategy file alone
  b0      the rule bot B0 alone
  gateb0  the file, but B0's move whenever the add-on's gate says every live opponent is weak
  addon   the file, but the play-outs' move there (safety weight 0.3)
  mix     as addon, starting from B0's move and leaving it only for one that beats it by a standard error

  python3 five.py --bin X15 --base FILE.bps --tables K10_DIR --seats hq0,hq1,hq2,hq3,hq4 --seed 5001 --secs 2400 --out rows.json

Run it from the repository's root (it needs tools/b0_arena.py and the built pokerscribe_engine module). It prints one JSON
line. Seats: hqa is the average player matched to real hands, hq0 to hq4 five unlike ones; rec0 and rec1 are loose amateurs;
station, nit, tag, lag, maniac, fish247 are the simulator's styles; bp is the strategy file; sensible is the arena's tag."""
import argparse, collections, json, math, os, subprocess, sys, time

sys.dont_write_bytecode = True
sys.path[:0] = [os.path.join(os.getcwd(), "tools"), os.getcwd()]
import b0_arena as ba
import pokerscribe_engine as pe

g = argparse.ArgumentParser()
for name in ("bin", "base", "tables", "seats", "out"):
    g.add_argument("--" + name, required=True)
g.add_argument("--seed", type=int, required=True)
g.add_argument("--secs", type=float, required=True)
g.add_argument("--arms", default="b0,gateb0,addon,mix")
g.add_argument("--hands", type=int, default=10 ** 9)
o = g.parse_args()
secs, seed, seats, arms, most, L = o.secs, o.seed, o.seats, o.arms.split(","), o.hands, o.base
MEM = {"gateb0": 0, "addon": 1, "mix": 2}
p = subprocess.Popen([o.bin, "--multi", "yes", "--bp", L, "--tables", o.tables, "--seats", seats, "--seed", str(seed), "--libg", "300", "--session", "300", "--secs", "99999"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
def say(*w): p.stdin.write(" ".join(map(str, w)) + "\n"); p.stdin.flush()
def ask(*w): say(*w); return p.stdout.readline().split()
class V:
    def __init__(self, st, seat): self.st, self.seat, self.hole = st, seat, st.hole_cards(seat)
    @property
    def to_call(self): return min(self.st.max_bet - self.st.bets[self.seat], self.st.stacks[self.seat])
    def __getattr__(self, k): return getattr(self.st, k)
def acts(st): return [{"fold": "f", "check": "k", "call": "c"}.get(m["action"]) or f"r{m['amount']}" for m in st.history()]
def read(x): return {"f": "fold", "k": "check", "c": "call"}.get(x) or ("raise", int(x[1:]))
def show(a): return {"fold": "f", "check": "k", "call": "c"}[a] if isinstance(a, str) else f"r{int(a[1])}"
b0 = ba.B0Player(); b0.places = 1
got = {k: [] for k in ["file"] + arms}; n = collections.Counter(); t0 = time.time(); h = 0
while time.time() - t0 < secs and h < most:
    if h % 300 == 0: say("new")
    btn, cards, board, net = ask("deal", h)
    cs = [cards[2 * i:2 * i + 2] for i in range(12)]; hole = [cs[2 * i:2 * i + 2] for i in range(6)]
    row = {"file": float(net)}
    for arm in arms:
        st = pe.new_hand([10000] * 6, 50, 100, 0, int(btn), hole=hole, board=[board[2 * i:2 * i + 2] for i in range(5)])
        while not st.is_terminal:
            q = st.current_player; v = acts(st)
            if q != 0: a = read(ask("opp", h, q, *v)[0])
            elif arm == "b0": a = b0.act(V(st, 0))
            else:
                own, how = ask("gate", MEM[arm], h, *v)
                n[arm, "decisions"] += 1; n[arm, how] += 1
                if how == "b": a = read(own)
                elif arm == "gateb0": a = b0.act(V(st, 0))
                elif arm == "addon": a = read(ask("pick", 1, h, "-", 0, *v)[0])
                else:
                    c = show(b0.act(V(st, 0))); x = ask("pick", 2, h, c, 1, *v)[0]
                    n[arm, "left b0"] += x != c; a = read(x)
            st.apply(a) if isinstance(a, str) else st.apply(a[0], int(a[1]))
        row[arm] = (st.payouts() if callable(st.payouts) else st.payouts)[0] / 100
        if arm != "b0": say("end", MEM[arm], h, *acts(st))
    for k in row: got[k].append(row[k])
    h += 1
p.kill()
def ms(v):
    m = sum(v) / len(v); return f"{100 * m:+.1f} ± {100 * math.sqrt(sum((y - m) ** 2 for y in v) / (len(v) - 1) / len(v)):.1f}"
print(json.dumps({"seats": seats, "seed": seed, "hands": h, "seconds": round(time.time() - t0), "raw": {k: ms(v) for k, v in got.items()},
    "minus file": {k: ms([x - y for x, y in zip(got[k], got["file"])]) for k in arms}, "minus b0": {k: ms([x - y for x, y in zip(got[k], got["b0"])]) for k in arms if k != "b0"} if "b0" in arms else {},
    "open": {k: round(n[k, "x"] / max(1, n[k, "decisions"]), 3) for k in arms if k != "b0"}, "mix left b0": round(n["mix", "left b0"] / max(1, n["mix", "x"]), 3), "b0 illegal": dict(b0.illegal)}))
json.dump(got, open(o.out, "w"))

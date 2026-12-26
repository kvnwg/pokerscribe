"""New names: somebody acts weak until the gate is open to them at all five of ours, strikes for N hands by the best plan, and comes back as somebody new. bb/100 of ALL hands, the weak ones too.
names.py PAYERS ODDS_FOLDER COST_A_HAND FORM@ODDS ...     FORM as read.py's `equal` takes it; ODDS: whose notes say when the gate opens (V0, V2, T, V)"""
import sys, math, functools
sys.path.insert(0, '/home/user/pokerscribe/docs/research/runs/council/planner')
import read as R
GATE, MOST = math.log(0.95 / 0.05), 40
payers, folder, cost = R.Paper(sys.argv[1], 100), sys.argv[2], float(sys.argv[3])
def opens(name):
    """By session: the hand after which the gate is open at all five (None: not within 40), and what their accounts booked by then on average."""
    at = {}
    for x in open(f'{folder}/odds_{name}.txt'):
        s, h, council, who, odds, account = x.split()
        if who == '0': at.setdefault((int(s), int(h)), []).append((float(odds), float(account) - 900))
    out = {}
    for s in {k[0] for k in at}:
        out[s] = next(((h, sum(a for _, a in at[s, h]) / 5) for h in range(1, MOST + 1) if len(at[s, h]) == 5 and all(o >= GATE for o, _ in at[s, h])), None)
    return out
print('hands of strike:', *(f'{n:>7}' for n in (5, 10, 25, 50, 100)))
for words in sys.argv[4:]:
    words, name = words.split('@'); form = R.form_of(words); first = opens(name)
    got = [x for x in first.values() if x]
    cells = []
    for n in (5, 10, 25, 50, 100):
        payers.hands = n
        value = functools.lru_cache(None)(lambda a: payers.free({**form, 'credit': a}) * n / 100)
        won = sum(-cost * (x[0] if x else MOST) + (value(round(min(form['credit'] + max(0, x[1]), 30) * 2) / 2) if x else 0) for x in first.values())
        cells.append(100 * won / sum((x[0] + n if x else MOST) for x in first.values()))
    print(f"{form['name']:8} P {form['P']} open in {len(got)} of {len(first)} after {sorted(x[0] for x in got)[len(got)//2]} hands (middle), booked by then {sum(x[1] for x in got)/len(got):.1f}:", *(f'{c:+7.1f}' for c in cells), flush=True)

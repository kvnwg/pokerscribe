"""Do the environment's dynamics match the scorer's tree? A random fixed policy table; rollouts
by ToyEnv; compare mean payoffs with ToyGame.score's values, visit frequencies of each info set
with own*cf reach from walk, and mean return after (I, a) with q(I, a)."""
import sys, math, numpy as np
import pokerscribe_engine as pe
game, players, eps = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
g = pe.ToyGame(game, players)
keys, pl, tens, masks = g.info_sets()
n, w = g.num_info_sets, g.num_actions
mask = np.frombuffer(masks, np.uint8).reshape(n, w) == 1
rng = np.random.default_rng(11)
p = np.where(mask, rng.uniform(0.2, 1.0, (n, w)), 0.0)
p /= p.sum(1, keepdims=True)
p = p.astype("<f4").astype(np.float64)
rng = np.random.default_rng(int(sys.argv[5]) if len(sys.argv) > 5 else 99)
idx = {k: i for i, k in enumerate(keys)}
vals = g.score(p.astype("<f4").tobytes())["values"]
own, cf, v = g.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
own = np.frombuffer(own, "<f8"); cf = np.frombuffer(cf, "<f8"); v = np.frombuffer(v, "<f8").reshape(n, w)
reach = own * cf  # probability the set is visited in one game (cf includes chance)
q = np.where(cf[:, None] > 0, v / np.where(cf > 0, cf, 1)[:, None], 0)
B = 4096
env = pe.ToyEnv(game, players, B, int(sys.argv[5]) if len(sys.argv) > 5 else 7)
visits = np.zeros(n); ret_sum = np.zeros((n, w)); ret_cnt = np.zeros((n, w)); ret_sq = np.zeros((n, w)); pays = []
games = 0
while games < eps:
    env.reset()
    trail = [[] for _ in range(B)]
    payoff = np.zeros((B, players))
    while env.num_waiting:
        ws = env.waiting(); ks = env.keys()
        acts = []
        ii = np.array([idx[k] for k in ks])
        u = rng.random(len(ii))
        cum = np.cumsum(p[ii], 1); cum /= cum[:, -1:]
        aa = (u[:, None] > cum).sum(1)
        for e, i, a in zip(ws, ii, aa):
            i = int(i); a = int(a)
            acts.append(a); visits[i] += 1
            trail[e].append((i, a))
        for e, pay in env.step(acts):
            payoff[e] = pay
    _, plr, _, _ = g.info_sets()
    owner = np.frombuffer(plr, np.uint8)
    for e in range(B):
        for i, a in trail[e]:
            ret_sum[i, a] += payoff[e, owner[i]]; ret_cnt[i, a] += 1; ret_sq[i, a] += payoff[e, owner[i]]**2
    pays.append(payoff); games += B
pays = np.concatenate(pays)
print("values exact", np.round(vals, 4), "sampled", np.round(pays.mean(0), 4), "se", np.round(pays.std(0) / math.sqrt(len(pays)), 4))
f = visits / games
se = np.sqrt(reach * (1 - reach) / games) + 1e-12
zv = (f - reach) / se
print("visit z: max |z|", np.abs(zv).max(), "sets with |z|>5:", int((np.abs(zv) > 5).sum()), "of", n)
m = ret_cnt > 200
qs = ret_sum[m] / ret_cnt[m]
# se of conditional return: rough using payoff spread
sd = pays.std()
lsd = np.sqrt(np.maximum(ret_sq[m] / ret_cnt[m] - qs**2, 1e-9))
zq = (qs - q[m]) / (lsd / np.sqrt(ret_cnt[m]))
print("q z: max |z|", np.abs(zq).max(), "count |z|>5:", int((np.abs(zq) > 5).sum()), "of", int(m.sum()))
from math import lgamma, log, exp
def pois_two_sided(k, lam):
    # crude: normal on sqrt scale (Anscombe)
    return (math.sqrt(k + 3/8) - math.sqrt(lam + 3/8)) * 2
za = np.array([pois_two_sided(visits[i], reach[i]*games) for i in range(n)])
print("anscombe visit z: max", np.abs(za).max(), "n>5", int((np.abs(za)>5).sum()))
worst = np.argsort(-np.abs(za))[:3]
for i in worst: print(keys[i], visits[i], reach[i]*games, za[i])
mm = np.argwhere(m)
cnt = ret_cnt[m]
k = np.argmax(np.abs(zq)); i, a = mm[k]
print("q worst", keys[i], a, ret_cnt[i, a], qs[k], q[i, a], zq[k], "local sd", )

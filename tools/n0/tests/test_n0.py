"""tools/n0, N0's harness (docs/research/runs/n0/PREREG.md): the bindings it learns and scores on,
the objective's gradients against their closed forms, the schedules, the instability flags,
rollouts against the exact values, bit-for-bit resume, and the queue's deliberate stop and
resume. Small seeds outside the roadmap's block."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

from tools.n0 import flags, queue, report, spec  # noqa: E402
from tools.n0.train import Run, losses, masked_log_probs, entropy, reverse_kl, read_metrics  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


# ------------------------------------------------------------------------- the bindings

@pytest.mark.parametrize("game, players, sets, uniform", [
    ("kuhn", 2, 12, 0.4583333333333333), ("kuhn", 3, 48, 0.6875),
    ("leduc", 2, 936, 2.373611111111111), ("leduc", 3, 25800, 4.203740446796101)])
def test_every_information_set_and_the_uniform_policys_score(game, players, sets, uniform):
    g = pe.ToyGame(game, players)
    keys, pl, tens, masks = g.info_sets()
    assert g.num_info_sets == len(keys) == sets == len(set(keys))
    t = np.frombuffer(tens, "<f4").reshape(sets, g.tensor_len)
    assert len({row.tobytes() for row in t}) == sets  # every set its own tensor
    m = np.frombuffer(masks, np.uint8).reshape(sets, g.num_actions)
    probs = (m / m.sum(1, keepdims=True)).astype("<f4")
    s = g.score(probs.tobytes())
    assert abs(s["exploitability"] - uniform) < 1e-9
    assert abs(s["nash_conv"] - players * uniform) < 1e-9 and len(s["gains"]) == players
    assert abs(sum(s["values"])) < 1e-9
    with pytest.raises(ValueError):
        g.score(probs[1:].tobytes())


def test_the_environment_shows_the_tensors_the_scoring_reads():
    g = pe.ToyGame("leduc", 3)
    keys, _, tens, _ = g.info_sets()
    by_key = dict(zip(keys, np.frombuffer(tens, "<f4").reshape(len(keys), g.tensor_len)))
    env = pe.ToyEnv("leduc", 3, 64, 5)
    env.reset()
    rng = np.random.default_rng(0)
    while env.num_waiting:
        k = env.keys()
        pl, t, m = env.observe()
        t = np.frombuffer(t, "<f4").reshape(len(k), g.tensor_len)
        m = np.frombuffer(m, np.uint8).reshape(len(k), 3)
        for key, row in zip(k, t):
            assert np.array_equal(by_key[key], row)
        acts = [int(rng.choice(np.flatnonzero(mm))) for mm in m]
        env.step(acts)
    with pytest.raises(ValueError):
        pe.ToyEnv("leduc", 4, 1, 1)
    e = pe.ToyEnv("kuhn", 2, 3, 1)
    s = e.rng_state()
    e.set_rng_state(s)
    with pytest.raises(ValueError):
        e.set_rng_state([0, 0, 0, 0])


# ----------------------------------------------------------------------- the objective

class Fixed:
    """Stand-in networks: the policy's logits and the value are leaf tensors."""

    def __init__(self, logits, values):
        self.logits, self.values = logits, values

    def policy(self, obs):
        return self.logits

    def value(self, obs):
        return self.values[:, None]


def batch(n=6, width=3, seed=0):
    g = torch.Generator().manual_seed(seed)
    logits = torch.randn(n, width, generator=g, dtype=torch.float64)
    mask = torch.ones(n, width, dtype=torch.bool)
    mask[0, 0] = False
    mask[3, 2] = False
    lp = masked_log_probs(logits, mask)
    actions = torch.multinomial(lp.exp(), 1, generator=g).squeeze(1)
    returns = torch.randn(n, generator=g, dtype=torch.float64)
    values = torch.randn(n, generator=g, dtype=torch.float64)
    return logits, mask, lp, actions, returns, values


def test_the_surrogates_gradient_at_ratio_one_is_the_policy_gradient():
    logits, mask, lp, actions, returns, values = batch()
    cfg = spec.Config("t", "ppo", 0.0, False, norm_adv=False)
    leaf = logits.clone().requires_grad_(True)
    vleaf = values.clone().requires_grad_(True)
    adv = returns - values
    out = losses(Fixed(leaf, vleaf), cfg, 0.0, 0.0, None, mask, actions, lp.gather(1, actions[:, None]).squeeze(1),
                 lp, returns, adv)
    out["total"].backward()
    p = lp.exp()
    onehot = torch.nn.functional.one_hot(actions, 3).double()
    expect = -((onehot - p) * adv[:, None]) / len(actions)
    assert torch.allclose(leaf.grad, expect.masked_fill(~mask, 0.0), atol=1e-12)
    # The value's gradient: vf_coef * (v - return) / n.
    assert torch.allclose(vleaf.grad, cfg.vf_coef * (values - returns) / len(actions), atol=1e-12)
    assert float(out["clipped"].detach()) == 0.0 and abs(float(out["kl"].detach())) < 1e-12


def test_the_reverse_kl_is_zero_with_no_gradient_at_the_old_policy_and_entropy_is_masked():
    logits, mask, lp, actions, returns, values = batch(seed=1)
    leaf = logits.clone().requires_grad_(True)
    kl = reverse_kl(masked_log_probs(leaf, mask), lp, mask).sum()
    kl.backward()
    assert abs(float(kl)) < 1e-12 and float(leaf.grad.abs().max()) < 1e-12
    # Away from it, KL(new, old) is the closed form sum p (log p - log q).
    new = masked_log_probs(logits * 0.5, mask)
    direct = sum(float(new[i, a].exp() * (new[i, a] - lp[i, a])) for i in range(6) for a in range(3) if mask[i, a])
    assert abs(float(reverse_kl(new, lp, mask).sum()) - direct) < 1e-12
    two = masked_log_probs(torch.zeros(1, 3, dtype=torch.float64), torch.tensor([[False, True, True]]))
    assert abs(float(entropy(two, torch.tensor([[False, True, True]]))) - math.log(2)) < 1e-12
    assert float(two[0, 0].exp()) == 0.0


def test_the_entropy_and_kl_terms_have_their_signs():
    logits, mask, lp, actions, returns, values = batch(seed=2)
    lpa = lp.gather(1, actions[:, None]).squeeze(1)
    cfg = spec.Config("t", "mmd", 0.0, False, norm_adv=False)
    grads = {}
    for name, alpha, beta in [("ent", 1.0, 0.0), ("kl", 0.0, 1.0)]:
        leaf = (logits * 1.5).clone().requires_grad_(True)  # away from the old policy
        out = losses(Fixed(leaf, values.clone()), cfg, alpha, beta, None, mask, actions, lpa, lp,
                     returns, torch.zeros_like(returns))
        out["total"].backward()
        grads[name] = leaf.grad
    # A small step against the gradient raises the entropy and lowers the KL to the old policy.
    step = 1e-3
    lp_ent = masked_log_probs(logits * 1.5 - step * grads["ent"], mask)
    assert float(entropy(lp_ent, mask).mean()) > float(entropy(masked_log_probs(logits * 1.5, mask), mask).mean())
    lp_kl = masked_log_probs(logits * 1.5 - step * grads["kl"], mask)
    assert float(reverse_kl(lp_kl, lp, mask).mean()) < float(reverse_kl(masked_log_probs(logits * 1.5, mask), lp, mask).mean())


def test_the_schedules():
    p1, m2 = spec.CONFIGS["P1"], spec.CONFIGS["M2"]
    A = 1 << 20
    assert spec.entropy_coef(p1, 0, A) == spec.entropy_coef(p1, A, A) == 0.05
    assert spec.kl_coef(p1, A, A) == 0.0 and spec.kl_coef(spec.CONFIGS["M1"], 5, A) == 0.05
    assert math.isclose(spec.entropy_coef(m2, A, A), 0.05)
    assert math.isclose(spec.entropy_coef(m2, 0, A), 0.05 * 32)  # t' = A / 1024
    assert math.isclose(spec.entropy_coef(m2, A // 4, A), 0.1)
    assert math.isclose(spec.entropy_coef(m2, 4 * A, A), 0.025)  # past A, it keeps falling
    assert math.isclose(spec.kl_coef(m2, A, A), 20.0) and math.isclose(spec.kl_coef(m2, 0, A), 20.0 / 32)
    assert math.isclose(spec.kl_coef(m2, 4 * A, A), 40.0)
    # Sokota et al.'s eta_t = 0.05 sqrt(10M / t): beta = 1 / eta at A = 10M.
    assert math.isclose(spec.kl_coef(m2, 2_500_000, 10_000_000), 1 / (0.05 * math.sqrt(10_000_000 / 2_500_000)))


def test_the_grid_and_the_seeds_are_the_pre_registrations():
    assert spec.ORDER == ["P1", "P2", "P3", "P4", "P5", "P6", "M1", "M2", "M3", "M4", "M5", "M6"]
    assert spec.screen_seeds("kuhn2", "P1") == (1304201, 1304202)
    assert spec.screen_seeds("kuhn2", "M6") == (1304223, 1304224)
    assert spec.screen_seeds("leduc3", "M6") == (1304373, 1304374)
    assert spec.GAMES["leduc2"].gate_seeds == (1304021, 1304022, 1304023)
    assert [spec.GAMES[g].target for g in ("kuhn2", "kuhn3", "leduc2", "leduc3")] == [0.005, 0.01, 0.10, 0.0688]
    assert [spec.GAMES[g].length for g in ("kuhn2", "kuhn3", "leduc2", "leduc3")] == [2 ** 24, 2 ** 24, 2 ** 26, 2 ** 27]
    jobs = queue.screen_jobs("kuhn3", 30.0, root="/r")
    assert len(jobs) == 24 and jobs[0]["interrupt_after"] == 30.0 and not any(j["interrupt_after"] for j in jobs[1:])
    assert all(j["length"] == 2 ** 22 and j["cap_hours"] == 1.0 for j in jobs)
    g = queue.gate_jobs("kuhn3", "M2", None, 30.0, root="/r")
    assert [j["seed"] for j in g] == [1304011, 1304012, 1304013] and g[0]["interrupt_after"] == 30.0
    ext = queue.gate_jobs("kuhn3", "M2", 2 ** 25, 30.0, root="/r")
    assert all(j["anchor"] == 2 ** 24 and j["length"] == 2 ** 25 and not j["interrupt_after"] for j in ext)
    assert "--every" in queue.command(ext[0]) and queue.command(ext[0])[queue.command(ext[0]).index("--every") + 1] == str(2 ** 20)


# ----------------------------------------------------------------------- the flags

def test_the_instability_flags():
    assert flags.diverges([1.0, 0.1, 0.16, 0.16])           # 60% worse twice in a row
    assert not flags.diverges([1.0, 0.1, 0.16, 0.12, 0.16])  # not in a row
    assert not flags.diverges([1.0, 0.5, 0.25, 0.3, 0.3])    # 20% worse
    assert flags.has_nan([1.0, float("nan")])
    assert flags.collapses([0.7, 0.5], [0.69, 0.03], 0.1)        # entropy under 5%, E over 3x target
    assert not flags.collapses([0.7, 0.2], [0.69, 0.03], 0.1)    # E under 3x target
    assert flags.cycles([0.1, 0.2, 0.1, 0.2])        # swings 67% of the mean, slope positive
    assert not flags.cycles([0.4, 0.3, 0.2, 0.1])    # falling
    assert not flags.cycles([0.1, 0.11, 0.1, 0.11])  # swings under 30%
    assert flags.slope([1, 2, 3, 4]) == 1.0
    g = flags.gate_flags([{"nan": False, "diverges": True, "collapses": False, "cycles": False},
                          {"nan": False, "diverges": False, "collapses": False, "cycles": False},
                          {"nan": False, "diverges": False, "collapses": False, "cycles": True}])
    assert g == {"divergence": False, "collapse": False, "cycling": True}


def test_undertrained_and_stalled_read_the_doubling_checkpoints():
    every, L = 16, 256
    ck = [{"k": k, "exploitability": e} for k, e in enumerate([1.0] + [0.5] * 3 + [0.30] + [0.3] * 3 + [0.29] + [0.3] * 7 + [0.285])]
    # L/4 (k 4) 0.30, L/2 (k 8) 0.29, L (k 16) 0.285: under 5% twice, above target: stalled.
    assert flags.progress(ck, every, L, 0.1) == {"undertrained": False, "stalled": True}
    ck[16]["exploitability"] = 0.2
    assert flags.progress(ck, every, L, 0.1) == {"undertrained": True, "stalled": False}
    assert flags.progress(ck, every, L, 0.5)["stalled"] is False  # under the target
    assert [c["k"] for c in flags.doubling_points(ck, every, L)] == [1, 2, 4, 8, 16]


# --------------------------------------------------------------------- runs

def tiny(name="t", **kw):
    base = dict(name=name, form="mmd", entropy=0.05, entropy_annealed=True, kl=20.0, kl_annealed=True,
                hidden=32, episodes=64)
    base.update(kw)
    return spec.Config(**base)


def test_rollout_payoffs_match_the_policys_exact_values(tmp_path):
    run = Run("leduc2", tiny(episodes=2048), 3, 1 << 20, 1 << 20, 1 << 16, 1.0, str(tmp_path), log=lambda s: None)
    with torch.no_grad():
        lp = masked_log_probs(run.nets.policy(run.is_obs), run.is_mask)
    exact = run.game.score(lp.exp().numpy().astype("<f4").tobytes())["values"]
    pays = []
    for _ in range(4):
        obs, mask, actions, lpa, lpo, returns, values = run.rollout()
        pays.append(run.last_payoffs)
        # each decision's return is its player's payoff, scaled
        assert float(returns.abs().max()) <= 1.0 + 1e-6
    pays = np.concatenate(pays)
    for p in range(2):
        se = pays[:, p].std() / math.sqrt(len(pays))
        assert abs(pays[:, p].mean() - exact[p]) < 4 * se
    assert np.allclose(pays.sum(1), 0.0)


def strip(rows):
    return [{k: v for k, v in r.items() if k not in ("cpu_s", "wall_s")} for r in rows]


def test_a_run_stopped_and_resumed_ends_where_an_uninterrupted_one_does(tmp_path):
    L, every = 40_000, 5_000
    a = Run("kuhn2", tiny(), 11, L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    assert a.train() == 0
    b = Run("kuhn2", tiny(), 11, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
    calls = {"n": 0}
    real = b.update

    def update_then_stop():
        out = real()
        calls["n"] += 1
        if calls["n"] == 97:
            b.stop = True
        return out
    b.update = update_then_stop
    assert b.train() == 75
    assert not os.path.exists(tmp_path / "b" / "done.json")
    c = Run("kuhn2", tiny(), 11, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
    assert c.train() == 0
    ra, rb = read_metrics(str(tmp_path / "a")), read_metrics(str(tmp_path / "b"))
    assert strip(ra) == strip(rb) and len([r for r in ra if r["kind"] == "checkpoint"]) == 9
    sa = torch.load(tmp_path / "a" / "state.pt", weights_only=True)
    sb = torch.load(tmp_path / "b" / "state.pt", weights_only=True)
    for k in sa["nets"]:
        assert torch.equal(sa["nets"][k], sb["nets"][k])
    assert sa["t"] == sb["t"] and sa["env_rng"] == sb["env_rng"] and torch.equal(sa["gen"], sb["gen"])
    # Another run's state is refused, and an ended run is not run again.
    with pytest.raises(ValueError):
        Run("kuhn2", tiny(), 12, L, L, every, 1.0, str(tmp_path / "x"), log=lambda s: None).load(sa)
    assert Run("kuhn2", tiny(), 11, L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None).train() == 0


def test_an_extension_continues_the_run_and_a_cap_stops_it(tmp_path):
    L, every = 20_000, 5_000
    a = Run("kuhn2", tiny(), 13, L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    a.train()
    b = Run("kuhn2", tiny(), 13, 2 * L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    assert b.train() == 0
    ck = [r for r in read_metrics(str(tmp_path / "a")) if r["kind"] == "checkpoint"]
    assert [r["k"] for r in ck] == list(range(9)) and ck[-1]["t"] >= 2 * L
    m = json.load(open(tmp_path / "a" / "manifest.json"))
    assert m["length"] == 2 * L and m["extensions"][0]["from"] == L
    c = Run("kuhn2", tiny(), 14, L, L, every, 0.0, str(tmp_path / "c"), log=lambda s: None)
    assert c.train() == 0
    assert json.load(open(tmp_path / "c" / "done.json"))["status"] == "cap"


def test_mmd_self_play_learns_kuhn():
    """A short run of Sokota et al.'s schedule (M2's settings, small network) brings 2-player
    Kuhn from the uniform policy's 0.458 well down; a regression check on learning, not N0's
    gate."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        L = 300_000
        r = Run("kuhn2", tiny(entropy=0.05, hidden=64, episodes=256), 21, L, L, L // 4, 1.0, d, log=lambda s: None)
        r.train()
        ck = [x for x in read_metrics(d) if x["kind"] == "checkpoint"]
        assert ck[0]["exploitability"] > 0.4 and ck[-1]["exploitability"] < 0.1, [c["exploitability"] for c in ck]


@pytest.mark.alone  # the job has to be under way within 3 s (pytest.ini)
def test_the_queue_stops_the_first_job_on_purpose_and_resumes_it(tmp_path):
    j = queue.job("screen", "kuhn2", "M2", 5, 600_000, 1.0, interrupt_after=3.0, root=str(tmp_path))
    out = subprocess.run([sys.executable, "-c",
                          "import sys, json; from tools.n0 import queue; "
                          f"sys.exit(queue.Queue([json.loads({json.dumps(json.dumps(j))})], 1).run())"],
                         cwd=REPO, capture_output=True, text=True, timeout=600)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "SIGTERM on purpose" in out.stdout and "exit 75, state saved; resuming" in out.stdout
    assert os.path.exists(os.path.join(j["out"], "interrupted.json"))
    done = json.load(open(os.path.join(j["out"], "done.json")))
    assert done["status"] == "done" and done["t"] >= 600_000
    assert "resumed at t" in open(os.path.join(j["out"], "log.txt")).read()
    assert queue.finished(j)


# ------------------------------------------------- the diagnosis's additions (Addendum 5)

from tools.n0 import aqre  # noqa: E402
from tools.n0.average import Averages  # noqa: E402


def table(g, rng=None):
    """A policy table over every information set: uniform, or random with every legal
    probability in (0, 1)."""
    _, pl, _, masks = g.info_sets()
    m = np.frombuffer(masks, np.uint8).reshape(g.num_info_sets, g.num_actions) == 1
    p = m * (rng.uniform(0.2, 1.0, m.shape) if rng is not None else 1.0)
    return p / p.sum(1, keepdims=True), m, np.frombuffer(pl, np.uint8)


def walk(g, p):
    own, cf, v = g.walk(np.ascontiguousarray(p, dtype="<f8").tobytes())
    return (np.frombuffer(own, "<f8"), np.frombuffer(cf, "<f8"),
            np.frombuffer(v, "<f8").reshape(g.num_info_sets, g.num_actions))


@pytest.mark.parametrize("game, players", [("kuhn", 2), ("kuhn", 3), ("leduc", 2)])
def test_the_walk_adds_up_to_the_scorers_values(game, players):
    g = pe.ToyGame(game, players)
    p, m, owner = table(g, np.random.default_rng(3))
    p = p.astype("<f4").astype(np.float64)  # the table the scorer reads
    own, cf, v = walk(g, p)
    vals = g.score(p.astype("<f4").tobytes())["values"]
    for i in range(players):
        first = (owner == i) & (own == 1.0)  # every game passes one first decision of each player
        assert first.any()
        assert abs(cf[first].sum() - 1.0) < 1e-9
        assert abs((p[first] * v[first]).sum() - vals[i]) < 1e-6
    assert (own > 0).all() and (own <= 1).all()
    with pytest.raises(ValueError):
        g.walk(p[1:].astype("<f8").tobytes())


def test_the_walk_in_kuhn_by_hand():
    g = pe.ToyGame("kuhn", 2)
    keys, _, tens, _ = g.info_sets()
    t = np.frombuffer(tens, "<f4").reshape(len(keys), g.tensor_len)
    p, _, owner = table(g)
    root0 = (owner == 0) & (t[:, 5:].sum(1) == 0)
    p[root0] = [0.0, 1.0]  # player 0 always bets
    own, cf, v = walk(g, p)
    i = int(np.flatnonzero((owner == 1) & (t[:, 4] == 1) & (t[:, 6] == 1))[0])  # king, facing a bet
    assert abs(cf[i] - 1 / 3) < 1e-12 and abs(v[i, 1] / cf[i] - 2) < 1e-12 and abs(v[i, 0] / cf[i] + 1) < 1e-12
    assert (own[(owner == 0) & (t[:, 5:].sum(1) > 0)] == 0).all()  # never reached by player 0 now


@pytest.mark.parametrize("game, players", [("kuhn", 2), ("leduc", 2)])
def test_reach_weighted_averages_mix_the_sequence_form_strategies(game, players):
    """Player 1's part fixed, player 0's value is linear in player 0's sequence-form strategy:
    the average's value is the weighted mean of the snapshots' values, for each weighting."""
    g = pe.ToyGame(game, players)
    rng = np.random.default_rng(5)
    base, m, owner = table(g, rng)
    snaps = []
    for _ in range(3):
        p, _, _ = table(g, rng)
        p[owner != 0] = base[owner != 0]
        snaps.append(p.astype("<f4").astype(np.float64))
    av = Averages(m, half_life=2.0)
    ts = [100, 250, 600]
    for p, tk in zip(snaps, ts):
        av.add(p, walk(g, p)[0], tk)
    v0 = [g.score(p.astype("<f4").tobytes())["values"][0] for p in snaps]
    d = 0.5 ** (1 / 2.0)
    for kind, w in [("uniform", [1, 1, 1]), ("linear", ts), ("exp", [d * d, d, 1.0])]:
        got = g.score(av.policy(kind).astype("<f4").tobytes())["values"][0]
        assert abs(got - np.dot(w, v0) / sum(w)) < 2e-6, kind
    # A constant sequence averages to itself; the state round-trips.
    av2 = Averages(m)
    for tk in (1, 2, 3):
        av2.add(snaps[0], walk(g, snaps[0])[0], tk)
    reached = walk(g, snaps[0])[0] > 0
    for kind in ("uniform", "linear", "exp"):
        assert np.allclose(av2.policy(kind)[reached], snaps[0][reached], atol=1e-12)
    av3 = Averages(m)
    av3.load(av2.state())
    assert all(np.array_equal(av3.policy(k), av2.policy(k)) for k in ("uniform", "linear", "exp"))


def test_the_aqre_solver():
    """Part A: the fixed point is reached; a best response gains at most tau ln k at each of
    its decisions (2 at most a player in Kuhn, k = 2); a large tau is near uniform."""
    r = aqre.solve("kuhn2", [5.0, 0.1, 0.035, 0.01], log=lambda s: None)
    by = {p["tau"]: p for p in r["points"]}
    for tau, p in by.items():
        assert p["converged"] and p["residual"] <= 1e-7 and p["inactive_sets"] == 0
        assert p["exploitability"] <= 2 * tau * math.log(2) + 1e-6
    assert by[5.0]["entropy_info_sets"] > 0.98 * math.log(2)
    assert by[0.01]["exploitability"] < by[0.035]["exploitability"] < by[0.1]["exploitability"]
    r3 = aqre.solve("kuhn3", [0.1], log=lambda s: None)
    p3 = r3["points"][0]
    assert p3["converged"] and p3["exploitability"] <= 2 * 0.1 * math.log(2) + 1e-6
    assert aqre.schedule([1.0, 0.5])[-1] == 0.5 and all(
        a / b <= aqre.FACTOR + 1e-9 for a, b in zip([10.0] + aqre.schedule([1.0, 0.5]), aqre.schedule([1.0, 0.5])))


def test_the_matrix_free_solve_finds_the_same_equilibrium():
    """Leduc 3p's Part A solves each Newton step by GMRES on Jacobian-vector products: it must
    reach the dense solve's equilibrium (Kuhn 2p and 3p), and GMRES must solve a plain system."""
    rng = np.random.default_rng(3)
    a = np.eye(120) + 0.5 * rng.standard_normal((120, 120)) / math.sqrt(120)
    b = rng.standard_normal(120)
    x, used = aqre.gmres(lambda v: a @ v, b, 1e-10, 1000, 7)
    assert np.linalg.norm(a @ x - b) <= 1e-10 * np.linalg.norm(b) and 0 < used < 1000
    for game, taus in (("kuhn2", [0.1, 0.035]), ("kuhn3", [0.1])):
        dense = aqre.solve(game, taus, log=lambda s: None, method="dense")
        krylov = aqre.solve(game, taus, log=lambda s: None, method="krylov")
        assert krylov["method"] == "krylov" and dense["method"] == "dense"
        for p, q in zip(dense["points"], krylov["points"]):
            assert q["converged"] and q["residual"] <= 1e-7 and q["krylov_products"] > 0
            assert abs(p["exploitability"] - q["exploitability"]) <= 1e-7


# Figures from the harness on main before the diagnosis's changes (commit c224efd): the
# registered configurations must train exactly as they did.
MAIN_FIGURES = {
    ("kuhn2", "mmd"): [(0, 0, 0.458250991322638), (432, 3, 0.4182830497958877), (863, 6, 0.3727695324722399),
                       (1301, 9, 0.3272782814692431), (1725, 12, 0.2883231317714291)],
    ("leduc2", "mmd"): [(0, 0, 2.3700731088872553), (1062, 4, 2.3539189844857953), (1851, 7, 2.3624841708916273),
                        (2639, 10, 2.3116626409989918), (3461, 13, 2.233511843747386)],
    ("kuhn3", "ppo"): [(0, 0, 0.6861675098708561), (448, 2, 0.6546310261548753), (892, 4, 0.6129323841296386),
                       (1338, 6, 0.5585023028833422), (1776, 8, 0.5110828452113273)],
}


@pytest.mark.parametrize("game, form", list(MAIN_FIGURES))
def test_the_registered_configurations_train_as_before(tmp_path, game, form):
    if form == "mmd":
        cfg = spec.Config("m2", "mmd", 0.05, True, kl=20.0, kl_annealed=True, hidden=32, episodes=64)
    else:
        cfg = spec.Config("p1", "ppo", 0.05, False, hidden=32, episodes=64)
    L = 3200 if game == "leduc2" else 1600
    Run(game, cfg, 7, L, L, L // 4, 1.0, str(tmp_path), log=lambda s: None).train()
    ck = [(c["t"], c["updates"], c["exploitability"]) for c in read_metrics(str(tmp_path)) if c["kind"] == "checkpoint"]
    want = MAIN_FIGURES[(game, form)]
    assert [c[:2] for c in ck] == [w[:2] for w in want]
    for c, w in zip(ck, want):
        assert math.isclose(c[2], w[2], rel_tol=1e-4)


def test_the_diagnosis_arms_seeds_and_schedule():
    m2 = spec.CONFIGS["M2"]
    d = spec.DIAG
    assert spec.DIAG_ORDER == ["D0", "D1", "D2", "D3", "D4"]
    same = lambda c, **kw: {**m2.to_dict(), **kw, "name": c.name} == c.to_dict()  # noqa: E731
    assert same(d["D0"]) and same(d["D1"], lr_decay_from=1 / 16) and same(d["D2"], episodes=4096)
    assert same(d["D3"], magnet="checkpoint") and same(d["D4"], lr_decay_from=1 / 16, magnet="checkpoint")
    A = 1 << 24
    assert spec.learning_rate(m2, 5 * A, A) == 2.5e-4
    assert spec.learning_rate(d["D1"], A // 16, A) == 2.5e-4 and spec.learning_rate(d["D1"], 0, A) == 2.5e-4
    assert math.isclose(spec.learning_rate(d["D1"], A, A), 2.5e-4 / 16)
    assert math.isclose(spec.learning_rate(d["D4"], 2 * A, A), 2.5e-4 / 32)
    assert spec.diag_seeds("kuhn2", "D0") == (1304401, 1304402) and spec.diag_seeds("kuhn2", "D4") == (1304409, 1304410)
    assert spec.diag_seeds("leduc2", "D0") == (1304441, 1304442) and spec.diag_seeds("leduc3", "D4") == (1304469, 1304470)
    jobs = queue.diag_jobs(["kuhn2", "leduc2"], spec.DIAG_ORDER, False, 30.0, root="/r")
    assert len(jobs) == 20 and jobs[0]["interrupt_after"] == 30.0 and not any(j["interrupt_after"] for j in jobs[1:])
    assert jobs[0]["out"] == "/r/diagnosis/kuhn2/D0-1304401" and jobs[-1]["length"] == 2 ** 26
    ext = queue.diag_jobs(["kuhn3"], ["D1"], True, 30.0, root="/r")
    assert [j["seed"] for j in ext] == [1304423, 1304424]
    assert all(j["length"] == 2 ** 25 and j["anchor"] == 2 ** 24 and not j["interrupt_after"] for j in ext)


def test_the_moving_magnet_agrees_with_m2_until_its_first_copy(tmp_path):
    L, every = 12_000, 3_000
    rows = {}
    for magnet in ("uniform", "checkpoint"):
        cfg = tiny(name="m", magnet=magnet)
        Run("kuhn2", cfg, 17, L, L, every, 1.0, str(tmp_path / magnet), log=lambda s: None).train()
        rows[magnet] = [c for c in read_metrics(str(tmp_path / magnet)) if c["kind"] == "checkpoint"]
    u, c = rows["uniform"], rows["checkpoint"]
    assert [x["exploitability"] for x in u[:2]] == [x["exploitability"] for x in c[:2]]
    assert u[2]["exploitability"] != c[2]["exploitability"]
    assert [x["magnet"] for x in c] == ["uniform", "uniform", "copy", "copy", "copy"]
    ws = [w for w in read_metrics(str(tmp_path / "checkpoint")) if w["kind"] == "window"]
    assert ws[0]["kl_magnet"] == 0.0 and ws[-1]["kl_magnet"] > 0.0 and ws[-1]["adv_std"] > 0.0
    # The averages are scored from the first checkpoint after t = 0 on.
    assert c[0]["avg_linear"] is None and all(x["avg_linear"] > 0 and x["avg_snapshots"] > 0 for x in c[1:])


def test_a_run_with_every_new_part_resumes_bit_for_bit(tmp_path):
    L, every = 30_000, 5_000
    cfg = tiny(name="d4", magnet="checkpoint", lr_decay_from=0.25)
    a = Run("kuhn2", cfg, 19, L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    assert a.train() == 0
    b = Run("kuhn2", cfg, 19, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
    real, calls = b.update, {"n": 0}

    def update_then_stop():
        out = real()
        calls["n"] += 1
        if calls["n"] == 120:
            b.stop = True
        return out
    b.update = update_then_stop
    assert b.train() == 75
    assert Run("kuhn2", cfg, 19, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None).train() == 0
    ra, rb = read_metrics(str(tmp_path / "a")), read_metrics(str(tmp_path / "b"))
    assert strip(ra) == strip(rb)
    ck = [r for r in ra if r["kind"] == "checkpoint"]
    assert ck[-1]["lr"] < cfg.lr and ck[-1]["magnet"] == "copy" and ck[-1]["avg_exp"] is not None
    sa = torch.load(tmp_path / "a" / "state.pt", weights_only=True)
    sb = torch.load(tmp_path / "b" / "state.pt", weights_only=True)
    for k in sa["magnet"]:
        assert torch.equal(sa["magnet"][k], sb["magnet"][k])
    for k in sa["avg"]["sums"]:
        assert torch.equal(sa["avg"]["sums"][k], sb["avg"]["sums"][k])
    assert sa["next_snap"] == sb["next_snap"] and sa["avg"]["count"] == sb["avg"]["count"]


def test_the_diagnosis_reading_rules():
    ok = {"nan": False, "diverges": False, "collapses": False, "cycles": False}
    assert report.reaches([0.004, 0.0049], [ok, ok], 0.005)
    assert not report.reaches([0.004, 0.0051], [ok, ok], 0.005)
    assert report.reaches([0.004, 0.004], [ok, {**ok, "diverges": True}], 0.005)
    assert not report.reaches([0.004, 0.004], [{**ok, "diverges": True}, {**ok, "diverges": True}], 0.005)
    assert not report.reaches([0.004, 0.004], [ok, {**ok, "cycles": True}], 0.005)
    assert not report.reaches([0.004, 0.004], [ok, {**ok, "collapses": True}], 0.005)
    assert not report.reaches([0.004, float("nan")], [ok, ok], 0.005)
    assert report.series_flags([0.3, 0.1, 0.2, 0.2, 0.1, 0.25]) == {"nan": False, "diverges": True, "cycles": True}
    assert report.series_flags([0.3, 0.2, 0.15, 0.12, 0.1]) == {"nan": False, "diverges": False, "cycles": False}


# ------------------------------------------- the gate on the linear average (Addendum 6)

def test_the_gate_on_the_linear_average_is_the_addendums():
    g = spec.GATE_AVG
    assert {k: (v.arm, v.length) for k, v in g.items()} == {
        "kuhn2": ("D3", 2 ** 24), "kuhn3": ("D1", 2 ** 26), "leduc2": ("D0", 2 ** 28), "leduc3": ("D1", 2 ** 29)}
    assert [g[k].seeds for k in ("kuhn2", "kuhn3", "leduc2", "leduc3")] == [
        (1304051, 1304052, 1304053), (1304061, 1304062, 1304063), (1304071, 1304072, 1304073),
        (1304081, 1304082, 1304083)]
    assert spec.GATE_AVG_SCORED == "linear"
    # gate-n0's repeat span, and none of the earlier gates' seeds
    used = {s for v in g.values() for s in v.seeds}
    assert all(1304051 <= s <= 1304083 for s in used) and len(used) == 12
    assert not used & {s for v in spec.GAMES.values() for s in v.gate_seeds}
    jobs = queue.gate_avg_jobs(["kuhn2", "leduc3"], 0, 60.0, root="/r")
    assert [j["out"] for j in jobs[:1]] == ["/r/gate_avg/kuhn2/D3-1304051"]
    assert [j["interrupt_after"] for j in jobs] == [60.0, None, None, 60.0, None, None]
    assert [(j["length"], j["anchor"], j["cap_hours"]) for j in jobs[3:4]] == [(2 ** 29, 2 ** 27, 100.0)]
    ext = queue.gate_avg_jobs(["kuhn3"], 1, 60.0, root="/r")
    assert all(j["length"] == 2 ** 27 and j["anchor"] == 2 ** 24 and not j["interrupt_after"] for j in ext)
    cmd = queue.command(ext[0])
    assert cmd[cmd.index("--every") + 1] == str(2 ** 20) and cmd[cmd.index("--config") + 1] == "D1"


def test_addendum_7s_gate_is_its_own():
    g7 = spec.GATE_A7
    assert {k: (v.arm, v.length) for k, v in g7.items()} == {"kuhn2": ("D1", 2 ** 27)}
    assert g7["kuhn2"].seeds == (1304054, 1304055, 1304056)
    assert spec.GATE_SETS == {"gate_avg": spec.GATE_AVG, "gate_a7": g7}
    # fresh seeds of gate-n0's repeat span: none of Addendum 6's, none of the earlier gates'
    used = [s for v in g7.values() for s in v.seeds]
    assert len(set(used)) == len(used) and all(1304051 <= s <= 1304100 for s in used)
    assert not set(used) & {s for v in spec.GATE_AVG.values() for s in v.seeds}
    assert not set(used) & {s for v in spec.GAMES.values() for s in v.gate_seeds}
    assert all(v.arm in spec.ALL_CONFIGS for v in g7.values())
    jobs = queue.gate_avg_jobs(["kuhn2"], 0, 60.0, root="/r", which="gate_a7")
    assert [j["out"] for j in jobs] == [f"/r/gate_a7/kuhn2/D1-{s}" for s in g7["kuhn2"].seeds]
    assert [j["interrupt_after"] for j in jobs] == [60.0, None, None]
    assert all((j["length"], j["anchor"], j["cap_hours"]) == (2 ** 27, 2 ** 24, 4.0) for j in jobs)
    cmd = queue.command(jobs[0])
    assert cmd[cmd.index("--every") + 1] == str(2 ** 20) and cmd[cmd.index("--config") + 1] == "D1"
    # Addendum 6's jobs are unchanged by the default
    assert queue.gate_avg_jobs(["kuhn2"], 0, 60.0, root="/r")[0]["out"] == "/r/gate_avg/kuhn2/D3-1304051"


def test_addendum_7s_gate_is_read_as_addendum_6s(tmp_path):
    root = str(tmp_path)
    g = spec.GATE_A7["kuhn2"]
    folder = lambda s: os.path.join(root, "gate_a7", "kuhn2", f"D1-{s}")  # noqa: E731
    falling = [0.02 / (1 + i / 8) for i in range(128)]          # ends at 0.0012, under 0.005
    assert report.gate_avg("kuhn2", root, "gate_a7")["complete"] is False
    for s in g.seeds:
        fake_run(folder(s), "kuhn2", "D1", s, g.length, falling)
    # Addendum 6's folder is not read for Addendum 7, nor the other way round
    assert report.gate_avg("kuhn2", root)["complete"] is False
    r = report.gate_avg("kuhn2", root, "gate_a7")
    assert r["complete"] and r["passed"] and math.isclose(r["median"], falling[-1]) and r["which"] == "gate_a7"
    assert r["magnet"] == "uniform"
    # cycling at the final checkpoint fails it as it failed Addendum 6's Kuhn 2p
    fake_run(folder(g.seeds[0]), "kuhn2", "D1", g.seeds[0], g.length,
             falling[:124] + [0.00161, 0.00258, 0.00226, 0.00228])
    r = report.gate_avg("kuhn2", root, "gate_a7")
    assert r["gate_flags"]["cycling"] and not r["passed"]
    assert "(Addendum 7)" in report.gate_avg_md(r) and "Fail" in report.gate_avg_md(r)


def test_the_averages_entropy_is_logged(tmp_path):
    from tools.n0.train import mean_entropy
    g = pe.ToyGame("leduc", 2)
    p, m, _ = table(g)
    assert math.isclose(mean_entropy(p), float(np.log(m.sum(1)).mean()), rel_tol=1e-12)
    assert mean_entropy(np.where(np.arange(m.shape[1]) == 1, 1.0, 0.0) * np.ones_like(p)) == 0.0
    L, every = 12_000, 3_000
    run = Run("kuhn2", tiny(), 23, L, L, every, 1.0, str(tmp_path), log=lambda s: None)
    run.train()
    ck = [c for c in read_metrics(str(tmp_path)) if c["kind"] == "checkpoint"]
    assert ck[0]["avg_linear_entropy"] is None
    for kind in ("uniform", "linear", "exp"):
        assert 0.0 < ck[-1][f"avg_{kind}_entropy"] <= math.log(2) + 1e-12
    assert math.isclose(ck[-1]["avg_linear_entropy"], mean_entropy(run.avg.policy("linear")), rel_tol=1e-12)


def fake_run(folder, game, arm, seed, length, avg, net=None, avg_h=None, status="done", cpu=0.5, every=None):
    """A run's files with the given checkpoint series (k >= 1) of the linear average."""
    os.makedirs(folder, exist_ok=True)
    every = every or length // len(avg)
    net = net or [0.5 * x + 0.01 for x in avg]
    avg_h = avg_h or [0.3] * len(avg)
    rows = [{"kind": "checkpoint", "k": 0, "t": 0, "exploitability": 0.46, "entropy_info_sets": 0.69,
             "avg_linear": None, "avg_linear_entropy": None, "avg_uniform": None, "avg_exp": None}]
    for k, (a, n, h) in enumerate(zip(avg, net, avg_h), start=1):
        rows.append({"kind": "checkpoint", "k": k, "t": k * every, "exploitability": n, "entropy_info_sets": 0.3,
                     "avg_linear": a, "avg_linear_entropy": h, "avg_uniform": 2 * a, "avg_exp": a})
    with open(os.path.join(folder, "metrics.jsonl"), "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    json.dump({"game": game, "seed": seed, "config": {"name": arm}, "anchor": length, "checkpoint_every": every,
               "git": {"commit": "c0"}}, open(os.path.join(folder, "manifest.json"), "w"))
    json.dump({"status": status, "length": length, "t": length, "cpu_hours": cpu},
              open(os.path.join(folder, "done.json"), "w"))


def test_the_gate_on_the_linear_average_reads_its_series(tmp_path):
    root = str(tmp_path)
    g = spec.GATE_AVG["kuhn3"]
    folder = lambda s: os.path.join(root, "gate_avg", "kuhn3", f"D1-{s}")  # noqa: E731
    falling = [0.04 / (1 + i / 4) for i in range(16)]           # ends at 0.0084, under 0.01
    assert report.gate_avg("kuhn3", root)["complete"] is False
    for s in g.seeds:
        fake_run(folder(s), "kuhn3", "D1", s, g.length, falling)
    r = report.gate_avg("kuhn3", root)
    assert r["complete"] and r["passed"] and math.isclose(r["median"], falling[-1])
    assert r["gate_flags"] == {"divergence": False, "collapse": False, "cycling": False}
    assert r["scored"] == "avg_linear" and r["last_iterate"]["final"][0] == 0.5 * falling[-1] + 0.01
    # the last iterate's flags are reported, never judged
    fake_run(folder(g.seeds[0]), "kuhn3", "D1", g.seeds[0], g.length, falling,
             net=[0.01] + [0.1] * 15)
    r = report.gate_avg("kuhn3", root)
    assert r["passed"] and r["last_iterate"]["flags"][0]["diverges"]
    # one seed above the target: the median still passes; two above, it fails
    fake_run(folder(g.seeds[1]), "kuhn3", "D1", g.seeds[1], g.length, [x * 2 for x in falling])
    assert report.gate_avg("kuhn3", root)["passed"]
    fake_run(folder(g.seeds[2]), "kuhn3", "D1", g.seeds[2], g.length, [x * 2 for x in falling])
    r = report.gate_avg("kuhn3", root)
    assert not r["passed"] and r["median"] > 0.01
    # undertrained in 2 of 3 (improved by at least 10% from R/2 to R): the extension is due
    assert r["extension_due"] and r["extension_fits"]
    # cycling of the scored series in one seed fails the gate even under the target
    for s in g.seeds:
        fake_run(folder(s), "kuhn3", "D1", s, g.length, falling)
    fake_run(folder(g.seeds[2]), "kuhn3", "D1", g.seeds[2], g.length, falling[:12] + [0.004, 0.008, 0.004, 0.008])
    r = report.gate_avg("kuhn3", root)
    assert r["flags"][2]["cycles"] and r["gate_flags"]["cycling"] and not r["passed"]
    # collapse: the average's entropy under 5% of the network's at t = 0 while above 3 times the target
    fake_run(folder(g.seeds[2]), "kuhn3", "D1", g.seeds[2], g.length, [0.2] * 16, avg_h=[0.01] * 16)
    r = report.gate_avg("kuhn3", root)
    assert r["flags"][2]["collapses"] and not r["passed"]
    # a NaN anywhere
    fake_run(folder(g.seeds[2]), "kuhn3", "D1", g.seeds[2], g.length, falling, status="nan")
    assert report.gate_avg("kuhn3", root)["gate_flags"]["divergence"]
    md = report.gate_avg_md(report.gate_avg("kuhn3", root))
    assert "Fail" in md and "D1" in md


# --------------------------------------------- the sampling options (sampling/, 18 Dec 2026)

def test_the_exploration_ratios_are_the_products_they_name():
    from tools.n0.train import exploration_ratios
    rng = np.random.default_rng(1)
    n = 300
    envs = rng.integers(0, 25, n)
    pos = np.zeros(n, dtype=np.int64)
    seen: dict = {}
    for i in range(n):
        pos[i] = seen.get(envs[i], 0)
        seen[envs[i]] = pos[i] + 1
    players = rng.integers(0, 3, n)
    lr = rng.normal(size=n)
    pre, act, post = exploration_ratios(envs, pos, players, lr)
    for i in range(n):
        same = envs == envs[i]
        assert math.isclose(pre[i], math.exp(lr[same & (pos < pos[i]) & (players != players[i])].sum()), rel_tol=1e-9)
        assert math.isclose(post[i], math.exp(lr[same & (pos > pos[i])].sum()), rel_tol=1e-9)
        assert math.isclose(act[i], math.exp(lr[i]), rel_tol=1e-12)


def test_explored_samples_weighted_back_estimate_the_policys_own_action_values(tmp_path):
    """With every seat exploring 30% of the time, the weighted returns at each (set, action)
    estimate the action values of the policy itself, with its beliefs (the exact walk);
    the unweighted returns estimate the explored play's and miss them by far."""
    cfg = tiny(episodes=4096, explore=0.3, belief_halflife=1e9)
    r = Run("kuhn3", cfg, 5, 10 ** 6, 10 ** 6, 10 ** 5, 1.0, str(tmp_path), log=lambda s: None)
    torch.manual_seed(3)
    with torch.no_grad():
        for p in r.nets.policy.parameters():
            p.add_(0.8 * torch.randn_like(p))
        probs = masked_log_probs(r.nets.policy(r.is_obs), r.is_mask).double().exp().numpy()
    _, cf, v = r.game.walk(np.ascontiguousarray(probs).tobytes())
    cf = np.frombuffer(cf, "<f8")
    q = np.frombuffer(v, "<f8").reshape(len(cf), -1) / np.maximum(cf, 1e-300)[:, None]
    index = {row.tobytes(): i for i, row in enumerate(r.is_obs.numpy())}
    shape = probs.shape
    num, den, raw, cnt, sq = (np.zeros(shape) for _ in range(5))
    for _ in range(60):
        (obs, _, actions, _, _, ret, _), pw, vw, fac = r.rollout_sampled()
        s = np.array([index[o.tobytes()] for o in obs.numpy()])
        a = actions.numpy()
        g = ret.numpy().astype(np.float64) * r.scale
        omega = pw.numpy().astype(np.float64)
        pa = probs[s, a]
        mu = 0.7 * pa + 0.3 / r.is_mask.numpy()[s].sum(1)
        post = fac.numpy() / (pa / mu)  # the advantage factor is rho_act rho_post
        assert np.allclose(vw.numpy(), omega * fac.numpy(), rtol=1e-5)
        np.add.at(num, (s, a), omega * post * g)
        np.add.at(den, (s, a), omega)
        np.add.at(raw, (s, a), g)
        np.add.at(cnt, (s, a), 1.0)
        np.add.at(sq, (s, a), (omega * post * g) ** 2)
    ok = (cnt > 200) & r.is_mask.numpy()
    est = num[ok] / den[ok]
    se = np.sqrt(np.maximum(sq[ok] / cnt[ok] - est ** 2, 0.0) / cnt[ok])
    live = se > 1e-6  # some values are certain (a fold), with no error to scale by
    z = np.abs(est - q[ok])[live] / se[live]
    z_raw = np.abs(raw[ok] / cnt[ok] - q[ok])[live] / se[live]
    assert live.sum() > 50 and z.mean() < 1.0 and z.max() < 4.5, (z.mean(), z.max())
    assert z_raw.max() > 20.0
    assert np.allclose(est[~live], q[ok][~live], atol=0.05)


def test_the_set_weights_follow_each_sets_visit_rate():
    from tools.n0.train import SetStats
    st = SetStats(4, tiny(set_weight=0.5, count_halflife=2.0, count_floor=0.01))
    for _ in range(40):
        st.count(np.array([0] * 50 + [1] * 5 + [2]), 100)
    assert np.allclose(st.rate() / 100, [0.5, 0.05, 0.01, 0.0])
    w = st.set_weights(np.array([0, 1, 2, 3]), 100)
    assert np.allclose(w, [0.5 ** -0.5, 0.05 ** -0.5, 10.0, 10.0])
    # the belief normalizer: a set's running mean of rho_pre, this batch included
    st2 = SetStats(2, tiny(explore=0.1, belief_halflife=1e9))
    assert np.allclose(st2.beliefs(np.array([0, 0, 1]), np.array([0.2, 0.4, 3.0])), [0.3, 0.3, 3.0])
    assert np.allclose(st2.beliefs(np.array([0]), np.array([0.6])), [0.4])


def test_weights_of_one_give_the_unweighted_objective():
    logits, mask, lp, actions, returns, values = batch(n=8)
    lpa = lp.gather(1, actions[:, None]).squeeze(1)
    nets = Fixed(logits, values)
    cfg = spec.CONFIGS["M2"]
    a = losses(nets, cfg, 0.1, 2.0, None, mask, actions, lpa, lp, returns, returns - values)
    b = losses(nets, cfg, 0.1, 2.0, None, mask, actions, lpa, lp, returns, returns - values,
               weights=torch.full((8,), 3.0, dtype=torch.float64))
    for k in ("total", "pg", "entropy", "kl", "v_loss"):
        assert torch.allclose(a[k], b[k], atol=1e-12)
    # a set's weight scales its surrogate and regularizers together
    w = torch.tensor([1.0, 1.0, 1.0, 1.0, 3.0, 3.0, 3.0, 3.0], dtype=torch.float64)
    c = losses(nets, cfg, 0.1, 2.0, None, mask, actions, lpa, lp, returns, returns - values, weights=w)
    ent = entropy(lp, mask)
    assert torch.allclose(c["entropy"], (w / w.mean() * ent).mean())


def test_the_sampling_options_leave_other_configurations_as_they_were():
    d1 = spec.DIAG["D1"].to_dict()
    assert not set(spec.SAMPLING_DEFAULTS) & set(d1) and not spec.DIAG["D1"].sampled
    x = spec.Config(**{**d1, "name": "x", "explore": 0.1, "set_weight": 0.5})
    assert x.sampled and x.to_dict()["explore"] == 0.1 and "count_floor" not in x.to_dict()
    assert spec.config_from_dict(x.to_dict()) == x


def test_a_run_with_the_sampling_options_resumes_bit_for_bit(tmp_path):
    L, every = 24_000, 4_000
    cfg = tiny(name="sx", explore=0.1, set_weight=0.5, count_floor=1e-3, lr_decay_from=0.25)
    a = Run("kuhn3", cfg, 23, L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    assert a.train() == 0
    b = Run("kuhn3", cfg, 23, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
    real, calls = b.update, {"n": 0}

    def update_then_stop():
        out = real()
        calls["n"] += 1
        if calls["n"] == 70:
            b.stop = True
        return out
    b.update = update_then_stop
    assert b.train() == 75
    assert Run("kuhn3", cfg, 23, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None).train() == 0
    ra, rb = read_metrics(str(tmp_path / "a")), read_metrics(str(tmp_path / "b"))
    assert strip(ra) == strip(rb)
    ws = [r for r in ra if r["kind"] == "window"]
    assert all(w["s_omega_max"] > 0 and w["s_set_w_ratio"] >= 1.0 for w in ws)
    sa = torch.load(tmp_path / "a" / "state.pt", weights_only=True)
    sb = torch.load(tmp_path / "b" / "state.pt", weights_only=True)
    for k in ("visits", "rho_sum", "rho_cnt"):
        assert torch.equal(sa["set_stats"][k], sb["set_stats"][k])
    assert sa["set_stats"]["updates"] == sb["set_stats"]["updates"] > 0


def test_the_logit_target_is_mmds_closed_form_step():
    """mmd_logit_target is argmax <pi, adv / sigma> + alpha H(pi) - beta KL(pi, pi_old): pi_old
    to the power beta / (alpha + beta) times exp(adv / (sigma (alpha + beta))), normalized; its
    logits are centered over the legal actions; with beta 0 it is the AQRE's softmax at alpha."""
    from tools.n0.train import centered, mmd_logit_target
    g = torch.Generator().manual_seed(5)
    mask = torch.tensor([[True, True, True], [True, False, True], [False, True, True]])
    logits = torch.randn(3, 3, generator=g, dtype=torch.float64)
    lp_old = masked_log_probs(logits, mask)
    adv = torch.randn(3, 3, generator=g, dtype=torch.float64).masked_fill(~mask, 0.0)
    sigma, alpha, beta = 0.3, 0.07, 12.0
    z = mmd_logit_target(adv, sigma, alpha, beta, lp_old, mask)
    pi = masked_log_probs(z, mask).exp()
    want = (lp_old.exp() ** (beta / (alpha + beta)) * torch.exp(adv / (sigma * (alpha + beta)))).masked_fill(~mask, 0.0)
    want = want / want.sum(-1, keepdim=True)
    assert torch.allclose(pi, want, atol=1e-12)
    assert torch.allclose(z.sum(-1), torch.zeros(3, dtype=torch.float64), atol=1e-12)
    assert torch.all(z[~mask] == 0.0)
    # the objective is larger at the target than at nearby policies
    def objective(p):
        lp = torch.log(p.clamp_min(1e-300)).masked_fill(~mask, 0.0)
        return ((p * adv / sigma).sum(-1) - alpha * (p * lp).sum(-1) - beta * (p * (lp - lp_old.masked_fill(~mask, 0.0))).sum(-1))
    best = objective(pi)
    for _ in range(20):
        other = masked_log_probs(z + 0.05 * torch.randn(3, 3, generator=g, dtype=torch.float64), mask).exp()
        assert torch.all(objective(other) <= best + 1e-12)
    aqre = masked_log_probs(mmd_logit_target(adv, sigma, alpha, 0.0, lp_old, mask), mask)
    assert torch.allclose(aqre, masked_log_probs(centered(adv / (alpha * sigma), mask), mask), atol=1e-12)


def test_the_critic_update_trains_the_critic_and_draws_sets_uniformly(tmp_path):
    """The critic form: the rollout's values are the critic's, sum_a pi(a) Q(I, a); the critic
    learns pi's action values on Kuhn 2p (a fixed policy, the policy step switched off); the
    sets for the policy step are drawn among those seen."""
    cfg = tiny(name="c", update="critic", explore=0.2, episodes=1024, policy_sets=256, lr=1e-3)
    r = Run("kuhn2", cfg, 8, 10 ** 7, 10 ** 7, 10 ** 6, 1.0, str(tmp_path), log=lambda s: None)
    (obs, mask, _, _, lp, _, values), _, _, _ = r.rollout_sampled()
    with torch.no_grad():
        want = (lp.exp() * r.qnet(obs)).masked_fill(~mask, 0.0).sum(-1)
    assert torch.allclose(values, want)
    assert r.set_stats.seen.sum() == len(r.set_keys)  # 2-player Kuhn: every set in one batch
    with torch.no_grad():
        probs = masked_log_probs(r.nets.policy(r.is_obs), r.is_mask).double().exp().numpy()
    _, cf, v = r.game.walk(np.ascontiguousarray(probs).tobytes())
    cf = np.frombuffer(cf, "<f8")
    q = np.frombuffer(v, "<f8").reshape(len(cf), -1) / np.maximum(cf, 1e-300)[:, None] / r.scale
    r.opt.step = lambda *a, **k: None  # the policy stays fixed
    for lr in [1e-3] * 150 + [3e-4] * 150 + [1e-4] * 150:
        r.critic_update(0.05, 10.0, lr)
    with torch.no_grad():
        est = r.qnet(r.is_obs).double().numpy()
    err = np.abs(est - q)[r.is_mask.numpy()]
    assert err.mean() < 0.02 and err.max() < 0.08, (err.mean(), err.max())
    with torch.no_grad():
        assert np.allclose(masked_log_probs(r.nets.policy(r.is_obs), r.is_mask).double().exp().numpy(), probs)


def test_a_run_with_the_critic_update_resumes_bit_for_bit(tmp_path):
    L, every = 24_000, 4_000
    cfg = tiny(name="cx", update="critic", explore=0.1, policy_sets=64, lr_decay_from=0.25)
    a = Run("kuhn3", cfg, 29, L, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    assert a.train() == 0
    b = Run("kuhn3", cfg, 29, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
    real, calls = b.update, {"n": 0}

    def update_then_stop():
        out = real()
        calls["n"] += 1
        if calls["n"] == 70:
            b.stop = True
        return out
    b.update = update_then_stop
    assert b.train() == 75
    assert Run("kuhn3", cfg, 29, L, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None).train() == 0
    ra, rb = read_metrics(str(tmp_path / "a")), read_metrics(str(tmp_path / "b"))
    assert strip(ra) == strip(rb)
    ws = [r for r in ra if r["kind"] == "window"]
    assert all(w["s_target_step_max"] > 0 and w["s_sets_seen"] > 0.9 for w in ws[3:])
    sa = torch.load(tmp_path / "a" / "state.pt", weights_only=True)
    sb = torch.load(tmp_path / "b" / "state.pt", weights_only=True)
    for k in sa["qnet"]:
        assert torch.equal(sa["qnet"][k], sb["qnet"][k])
    assert torch.equal(sa["set_stats"]["seen"], sb["set_stats"]["seen"])

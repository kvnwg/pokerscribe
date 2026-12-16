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

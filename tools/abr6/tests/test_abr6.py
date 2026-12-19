"""tools/abr6, ABR6's trainer (docs/research/runs/s0/abr6/PREREG.md): the Leduc fixed strategies
and their exact scoring, the Leduc and table environments the learner plays in, the engine's
forward pass of a policy file against PyTorch's, the advantage estimate, the held-out grid's
refusal, learning against a fixed strategy, and a run stopped and resumed bit for bit. Small
seeds outside the roadmap's block."""
from __future__ import annotations

import json
import os

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

from tools.abr6 import spec  # noqa: E402
from tools.abr6.leduc import LeducBr, Table, ratio  # noqa: E402
from tools.abr6.table import TableEnv, policy_probs  # noqa: E402
from tools.abr6.train import (LeducTarget, Run, TableTarget, check_gate, fix_losses,  # noqa: E402
                              gae, policy_json, read_metrics)
from tools.n0.train import Nets, losses, masked_log_probs  # noqa: E402


@pytest.fixture(scope="module")
def table():
    return Table("leduc", 3)


def quiet(_):
    return None


# ------------------------------------------------------------------- Leduc's fixed strategies

def test_the_fixed_strategies_are_distributions_over_legal_actions(table):
    for kind, arg in [("uniform", None), ("call", None), ("raise", None), ("dirichlet", 7),
                      ("es-mccfr", (2_000, 7))]:
        t = table.strategy(kind, arg)
        assert t.shape == (table.n, 3)
        assert np.allclose(t.sum(1), 1.0) and (t >= 0).all()
        assert (t[~table.mask] == 0).all()
    # The same seed, the same strategy.
    assert np.array_equal(table.dirichlet(7), table.dirichlet(7))
    assert np.array_equal(table.es_mccfr(2_000, 7), table.es_mccfr(2_000, 7))


def test_the_reference_values(table):
    ref = table.reference(table.uniform())
    assert abs(ref["exploitability"] - 4.203740446796101) < 1e-9
    assert abs(sum(ref["values"])) < 1e-9
    assert np.allclose(np.subtract(ref["br_values"], ref["values"]), ref["gains"])
    # A learner that plays the fixed strategy itself reaches none of the gain.
    for kind, arg in [("call", None), ("dirichlet", 7)]:
        t = table.strategy(kind, arg)
        r = table.reference(t)
        assert abs(ratio(table.learner_values(t, t), r)) < 1e-9


def test_the_leduc_environment_pays_the_learner_its_exact_value_on_average(table):
    # The learner plays uniformly against `call` in every seat in turn: its mean payoff over many
    # hands is its exact value, averaged over the seats, within 4 SE.
    fixed = table.call()
    env = LeducBr(table, fixed, 4096, 21)
    rng = np.random.default_rng(1)
    pays = []
    for _ in range(6):
        got = list(env.reset())
        while env.num_waiting:
            idx, obs, mask = env.observe()
            got += env.step([int(rng.choice(np.flatnonzero(m))) for m in mask])
        assert sorted(e for e, _ in got) == list(range(4096))
        pays += [p for _, p in got]
    exact = np.mean(table.learner_values(table.uniform(), fixed))
    se = np.std(pays) / np.sqrt(len(pays))
    assert abs(np.mean(pays) - exact) < 4 * se, (np.mean(pays), exact, se)


# ------------------------------------------------------------------------ the advantage

def test_gae():
    # Two hands: hand 0 with decisions 0 and 2, hand 1 with decision 1 alone.
    envs = np.array([0, 1, 0])
    v = np.array([0.5, -0.2, 0.1])
    pay = np.array([1.0, -1.0])
    one = gae(envs, v, pay, 1.0)
    assert np.allclose(one, [1.0 - 0.5, -1.0 + 0.2, 1.0 - 0.1])
    zero = gae(envs, v, pay, 0.0)
    assert np.allclose(zero, [0.1 - 0.5, -1.0 + 0.2, 1.0 - 0.1])
    half = gae(envs, v, pay, 0.5)
    assert np.allclose(half, [(0.1 - 0.5) + 0.5 * (1.0 - 0.1), -0.8, 0.9])


# ------------------------------------------------------------------------- the table

def play(env: TableEnv, batches: int, seed: int):
    rng = np.random.default_rng(seed)
    obs_seen, pays = [], []
    for _ in range(batches):
        got = env.reset()
        while env.num_waiting:
            idx, obs, mask = env.observe()
            obs_seen.append(obs.copy())
            got += env.step([int(rng.choice(np.flatnonzero(m))) for m in mask])
        assert sorted(e for e, _ in got) == list(range(env.env.episodes))
        pays += got
    return obs_seen, pays


def test_the_table_repeats_and_resumes_from_its_state():
    a = TableEnv("call", "wide-t", 6, 100, 24, 31)
    b = TableEnv("call", "wide-t", 6, 100, 24, 31)
    assert a.width == 12 and a.dim == 704 and a.feature_version == "abr6-features/1"
    oa, pa = play(a, 2, 5)
    ob, pb = play(b, 2, 5)
    assert pa == pb and all(np.array_equal(x, y) for x, y in zip(oa, ob))
    st = a.state()
    c = TableEnv("call", "wide-t", 6, 100, 24, 31)
    c.load(json.loads(json.dumps(st)))
    assert play(a, 1, 6)[1] == play(c, 1, 6)[1]
    assert a.illegal_target == 0
    with pytest.raises(ValueError):
        a.reset()
        a.step([])


def test_the_held_out_grid_is_refused_without_a_registered_gate():
    with pytest.raises(ValueError):
        TableEnv("call", "wide-h", 6, 100, 4, 1)
    with pytest.raises(ValueError):
        TableEnv("call", "wide-h", 6, 100, 4, 1, gate="gate-no-such-allocation")
    with pytest.raises(SystemExit):
        check_gate(None)
    with pytest.raises(SystemExit):
        check_gate("roadmap-s0-2-exploiters")
    with pytest.raises(SystemExit):
        check_gate("gate-no-such-allocation")


def test_the_engines_forward_pass_is_pytorchs(tmp_path):
    env = TableEnv("call", "fcpa", 6, 100, 64, 3)
    cfg = spec.replace(spec.TABLE, hidden=32)
    torch.manual_seed(4)
    nets = Nets(env.dim, env.width, cfg)
    path = str(tmp_path / "policy.json")
    with open(path, "w") as f:
        json.dump(policy_json(nets.policy, {"features": env.feature_version, "grid": "fcpa"}), f)
    env.reset()
    idx, obs, mask = env.observe()
    with torch.no_grad():
        want = masked_log_probs(nets.policy(torch.from_numpy(obs.copy())),
                                torch.from_numpy(mask.copy())).double().exp().numpy()
    got = policy_probs(path, obs, mask)
    assert got.shape == want.shape
    assert np.abs(got - want).max() < 1e-5
    assert (got[~mask] == 0).all()


# ----------------------------------------------------------------------------- training

def tiny_leduc():
    return spec.replace(spec.LEDUC, name="tiny", hidden=32, episodes=256)


def test_the_learner_gains_against_always_call():
    cfg = tiny_leduc()
    target = LeducTarget("call", cfg, 41, strategies={"call": ("call", None)})
    run = Run(target, cfg, 41, 400_000, 400_000, 1.0, "/nonexistent", log=quiet)
    first = target.score(run, 0)["ratio"]
    while run.t < 400_000:
        run.update()
    last = target.score(run, 1)
    assert first < 0.2 and last["ratio"] > 0.5, (first, last["ratio"])


def strip(rows):
    keep = ("cpu_s", "wall_s")
    return [{k: v for k, v in r.items() if k not in keep} for r in rows]


FIX_OPTIONS = {"explore_learn": True, "explore_floor": 1.0, "explore_floor_down": 0.0,
               "explore_floor_end": 1.0}


@pytest.mark.parametrize("changes", [{"gae_lambda": 1.0}, {"gae_lambda": 0.9},
                                     {"gae_lambda": 0.9, **FIX_OPTIONS}],
                         ids=["gae-1", "gae-0.9", "fix"])
def test_a_run_stopped_and_resumed_ends_where_an_uninterrupted_one_does(tmp_path, changes):
    cfg = spec.replace(tiny_leduc(), **changes)
    L, every = 60_000, 15_000
    strategies = {"call": ("call", None)}

    def make(out):
        return Run(LeducTarget("call", cfg, 51, strategies), cfg, 51, L, every, 1.0, out, log=quiet)

    a = make(str(tmp_path / "a"))
    assert a.train() == 0
    b = make(str(tmp_path / "b"))
    calls = {"n": 0}
    real = b.update

    def update_then_stop():
        out = real()
        calls["n"] += 1
        if calls["n"] == 37:
            b.stop = True
        return out
    b.update = update_then_stop
    assert b.train() == 75
    assert not os.path.exists(tmp_path / "b" / "done.json")
    c = make(str(tmp_path / "b"))
    assert c.train() == 0
    ra, rb = read_metrics(str(tmp_path / "a")), read_metrics(str(tmp_path / "b"))
    assert strip(ra) == strip(rb) and len([r for r in ra if r["kind"] == "checkpoint"]) == 5
    sa = torch.load(tmp_path / "a" / "state.pt", weights_only=False)
    sb = torch.load(tmp_path / "b" / "state.pt", weights_only=False)
    for k in sa["nets"]:
        assert torch.equal(sa["nets"][k], sb["nets"][k])
    assert sa["t"] == sb["t"] and sa["env"] == sb["env"] and torch.equal(sa["gen"], sb["gen"])
    # Another run's state is refused, and an ended run is not run again.
    other = Run(LeducTarget("call", cfg, 52, strategies), cfg, 52, L, every, 1.0,
                str(tmp_path / "x"), log=quiet)
    with pytest.raises(ValueError):
        other.load(sa)
    assert make(str(tmp_path / "a")).train() == 0


def test_a_table_run_writes_policies_the_engine_reads(tmp_path):
    cfg = spec.replace(spec.TABLE, name="tiny", hidden=16, episodes=64, gae_lambda=0.9)
    target = TableTarget("call", "fcpa", cfg, 61)
    run = Run(target, cfg, 61, 3_000, 1_000, 1.0, str(tmp_path / "t"), log=quiet)
    assert run.train() == 0
    rows = [r for r in read_metrics(str(tmp_path / "t")) if r["kind"] == "checkpoint"]
    assert len(rows) >= 3 and all("train_bb_per_100" in r for r in rows[1:])
    last = os.path.join(str(tmp_path / "t"), rows[-1]["policy"])
    meta = json.load(open(last))
    assert meta["grid"] == "fcpa" and meta["features"] == "abr6-features/1"
    env = TableEnv("call", "fcpa", 6, 100, 16, 2)
    env.reset()
    idx, obs, mask = env.observe()
    with torch.no_grad():
        want = masked_log_probs(run.nets.policy(torch.from_numpy(obs.copy())),
                                torch.from_numpy(mask.copy())).double().exp().numpy()
    assert np.abs(policy_probs(last, obs, mask) - want).max() < 1e-5


# ----------------------------------------------------------------------- the fix (PREREG_FIX)

def test_the_fix_is_off_in_the_registered_learners_and_its_schedules():
    for cfg in (spec.LEDUC, spec.TABLE):
        assert not cfg.explore_learn and cfg.entropy_floor == 0.0
        for t in (0, 1_000, 8_000_000, 2 ** 24, 2 ** 25):
            assert spec.entropy_coef(cfg, t, 2 ** 24) == cfg.entropy * max(0.0, 1.0 - t / 2 ** 24)
    fix = spec.LEDUC_FIX
    assert fix.explore_learn and spec.TABLE_FIX == spec.replace(fix, name="T3")
    # Everything else is L2's.
    assert {k: v for k, v in fix.to_dict().items() if k not in FIX_OPTIONS and k != "name"} == \
        {k: v for k, v in spec.LEDUC.to_dict().items() if k not in FIX_OPTIONS and k != "name"}
    assert [spec.explore_floor(fix, t, 100) for t in (0, 25, 100, 150)] == [1.0, 0.75, 0.0, 0.0]
    floored = spec.replace(spec.LEDUC, entropy_floor=0.01)
    assert spec.entropy_coef(floored, 0, 100) == 0.03 and spec.entropy_coef(floored, 90, 100) == 0.01


def fix_batch():
    torch.manual_seed(3)
    cfg = spec.replace(spec.LEDUC_FIX, hidden=8)
    nets = Nets(4, 3, cfg)
    obs = torch.randn(5, 4)
    mask = torch.ones(5, 3, dtype=torch.bool)
    mask[1, 0] = False
    with torch.no_grad():
        lp = masked_log_probs(nets.policy(obs), mask)
    actions = torch.tensor([0, 1, 2, 0, 2])
    lpa = lp.gather(1, actions[:, None]).squeeze(1)
    returns = torch.tensor([0.3, -0.2, 0.1, 0.0, 0.5])
    return cfg, nets, obs, mask, actions, lpa, lp, returns


def test_the_fix_loss_on_policy_decisions_is_n0s():
    cfg, nets, obs, mask, actions, lpa, lp, returns = fix_batch()
    adv = torch.tensor([1.0, -1.0, 0.5, -0.2, 0.3])
    want = losses(nets, cfg, 0.02, 0.0, obs, mask, actions, lpa, lp, returns, adv)
    got = fix_losses(nets, cfg, 0.02, obs, mask, actions, lpa, lp, returns, adv,
                     torch.full((5,), 0.01), torch.ones(5, dtype=torch.bool), 1.0)
    for key in ("total", "pg", "entropy", "v_loss", "kl"):
        assert torch.allclose(want[key], got[key], atol=1e-7), key


@pytest.mark.parametrize("adv_x,isr_x,floor_up,weight", [
    (2.0, 0.01, 1.0, 1.0),      # an abandoned action that did better: the floor
    (2.0, 0.01, 0.25, 0.25),
    (2.0, 0.6, 0.25, 0.6),      # above the floor: the importance weight
    (-2.0, 0.01, 1.0, 0.01),    # one that did worse: the importance weight, however low
    (-2.0, 2.5, 1.0, 1.0),      # never above 1
])
def test_an_explored_decision_weighs_the_floor_above_0_and_its_importance_weight_below(
        adv_x, isr_x, floor_up, weight):
    cfg, nets, obs, mask, actions, lpa, lp, returns = fix_batch()
    adv_on = torch.tensor([1.0, -1.0, 0.5, -0.2])
    on = torch.tensor([True, True, True, True, False])
    alone = fix_losses(nets, cfg, 0.02, obs[:4], mask[:4], actions[:4], lpa[:4], lp[:4],
                       returns[:4], adv_on, torch.ones(4), torch.ones(4, dtype=torch.bool),
                       floor_up)
    both = fix_losses(nets, cfg, 0.02, obs, mask, actions, lpa, lp, returns,
                      torch.cat([adv_on, torch.tensor([adv_x])]),
                      torch.tensor([1.0, 1.0, 1.0, 1.0, isr_x]), on, floor_up)
    # The explored decision adds w times its normalized advantage (its ratio is 1 before a
    # step) to the on-policy decisions' surrogate sum, and changes nothing else.
    norm = (adv_x - adv_on.mean()) / (adv_on.std() + 1e-8)
    w = -(both["pg"] - alone["pg"]) * 4 / norm
    assert abs(float(w.detach()) - weight) < 1e-5
    for key in ("entropy", "v_loss", "kl"):
        assert torch.equal(alone[key], both[key]), key


def test_the_fixed_learner_raises_a_pair_against_always_call():
    """Against always-call L2 settles on raising by rank alone on the second round (0.750 in
    every counted run); learning from the exploring decision finds the pair's raise."""
    cfg = spec.replace(spec.LEDUC_FIX, name="tiny", hidden=32, episodes=256)
    target = LeducTarget("call", cfg, 43, strategies={"call": ("call", None)})
    length = 400_000
    run = Run(target, cfg, 43, length, length, 1.0, "/nonexistent", log=quiet)
    while run.t < length:
        run.update()
    last = target.score(run, 1)
    assert last["ratio"] > 0.9 and last["greedy_ratio"] > 0.9, last

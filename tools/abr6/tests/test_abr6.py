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
from tools.abr6.train import (LeducTarget, Run, TableTarget, check_gate, gae,  # noqa: E402
                              policy_json, read_metrics)
from tools.n0.train import Nets, masked_log_probs  # noqa: E402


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


@pytest.mark.parametrize("gae_lambda", [1.0, 0.9])
def test_a_run_stopped_and_resumed_ends_where_an_uninterrupted_one_does(tmp_path, gae_lambda):
    cfg = spec.replace(tiny_leduc(), gae_lambda=gae_lambda)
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

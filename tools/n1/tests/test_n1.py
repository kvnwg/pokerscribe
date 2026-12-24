"""tools/n1, N1's harness (docs/research/runs/n1/PREREG.md): the environment's bindings, the
Rust forward pass against PyTorch's (both forms, to 1e-5), the push-or-fold scorer against the
app's solver, the logit equilibrium, the flags, the mixture's weights and seeds, bit-for-bit
resume, the queue's deliberate stop and resume, and a short run of each game kind. Small seeds
outside the roadmap's block."""
from __future__ import annotations

import json
import math
import os
import subprocess
import sys
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest

torch = pytest.importorskip("torch")
pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

from tools.n1 import flags, queue, spec  # noqa: E402
from tools.n1.nets import COLUMNS, OBS_LEN, Nets, export_policy  # noqa: E402
from tools.n1.train import Run, read_metrics  # noqa: E402

REPO = Path(__file__).resolve().parents[3]
BIN = REPO / "engine" / "target" / "release" / "policynet"
needs_bin = pytest.mark.skipif(not BIN.exists(), reason=f"the engine's policynet program is not built ({BIN})")


def observations(game: str, envs: int, seed: int, rng_seed: int = 0):
    """Every observation and mask of one batch of hands played by uniform random legal actions."""
    env = pe.HuEnv(game, envs, seed)
    env.reset()
    rng = np.random.default_rng(rng_seed)
    obs, masks, ended = [], [], []
    while env.num_waiting:
        pl, t, m = env.observe()
        n = len(pl)
        t = np.frombuffer(t, "<f4").reshape(n, env.tensor_len)
        m = np.frombuffer(m, np.uint8).reshape(n, env.num_actions)
        obs.append(t.copy())
        masks.append(m.copy())
        ended += env.step([int(rng.choice(np.flatnonzero(mm))) for mm in m])
    return env, np.concatenate(obs), np.concatenate(masks), ended


# ------------------------------------------------------------------------- the environment

@pytest.mark.parametrize("game, stack", [("pf20", 2000), ("pf10", 1000), ("hu20", 2000), ("hu10", 1000)])
def test_the_environment_plays_whole_hands_zero_sum(game, stack):
    env, obs, masks, ended = observations(game, 256, 3)
    assert env.tensor_len == OBS_LEN == 389 and env.num_actions == COLUMNS == 5
    assert env.max_payoff == stack and env.num_players == 2
    assert sorted(e for e, _ in ended) == list(range(256))
    for _, (a, b) in ended:
        assert abs(a + b) < 1e-9 and abs(a) <= stack + 1e-9
    assert masks.any(1).all() and np.isfinite(obs).all()
    if game.startswith("pf"):
        # The small blind folds or jams; the big blind facing a jam folds or calls.
        assert set(map(tuple, masks)) <= {(1, 0, 0, 0, 1), (1, 1, 0, 0, 0)}
    else:
        assert masks[:, 2:4].any()  # the menu's raises are offered


def test_the_environment_replays_from_its_generator_state():
    env = pe.HuEnv("hu20", 64, 9)
    state = env.rng_state()
    a = play_all(env)
    env.set_rng_state(state)
    assert play_all(env) == a
    assert play_all(pe.HuEnv("hu20", 64, 9)) == a
    assert play_all(pe.HuEnv("hu20", 64, 10)) != a


def play_all(env):
    env.reset()
    rng = np.random.default_rng(1)
    out = []
    while env.num_waiting:
        _, t, m = env.observe()
        m = np.frombuffer(m, np.uint8).reshape(-1, env.num_actions)
        out.append(bytes(t))
        out += [repr(x) for x in env.step([int(rng.choice(np.flatnonzero(mm))) for mm in m])]
    return out


def test_suits_renamed_give_one_observation_a_starting_hand_and_the_chart_order():
    names, sb, bb, masks = pe.pf_observations("pf20")
    assert len(names) == 169 and names[:3] == ["AA", "AKs", "AQs"]
    sb = np.frombuffer(sb, "<f4").reshape(169, OBS_LEN)
    assert len({r.tobytes() for r in sb}) == 169
    # Every hand the environment deals the small blind before acting is one of the 169 rows.
    _, obs, masks_seen, _ = observations("pf20", 512, 4)
    first = obs[masks_seen[:, 4] == 1]
    rows = {r.tobytes() for r in sb}
    assert first.shape[0] > 400 and all(r.tobytes() in rows for r in first)


# ------------------------------------------------------------------------- the networks

def randomised(form: str, seed: int):
    torch.manual_seed(seed)
    nets = Nets(form, 64 if form == "ff" else 256, 2)
    with torch.no_grad():
        for p in nets.policy.parameters():
            p.add_(0.1 * torch.randn_like(p))
    return nets.policy


@pytest.mark.parametrize("form", ["ff", "tf"])
def test_the_rust_forward_pass_is_pytorchs(tmp_path, form):
    """Section 5: the network the agent plays is the one trained, checked on fixed inputs (every
    street, every action count) to 1e-5."""
    pol = randomised(form, 5)
    path = str(tmp_path / f"{form}.psnet")
    sha = export_policy(pol, form, path)
    _, obs, _, _ = observations("hu20", 128, 6)
    net = pe.PolicyNet(path)
    assert net.form == form
    got = np.frombuffer(net.logits(obs.astype("<f4").tobytes(), len(obs)), "<f4").reshape(len(obs), COLUMNS)
    with torch.no_grad():
        want = pol(torch.from_numpy(obs)).numpy()
    assert np.abs(got - want).max() < 1e-5 and np.abs(want).max() > 0.1
    # The file's checksum is checked on load: one changed byte is refused.
    raw = bytearray(open(path, "rb").read())
    raw[-3] ^= 0x40
    bad = tmp_path / "bad.psnet"
    bad.write_bytes(bytes(raw))
    with pytest.raises(Exception):
        pe.PolicyNet(str(bad))
    assert len(sha) == 64


def test_the_transformer_ignores_absent_tokens():
    pol = randomised("tf", 7)
    _, obs, _, _ = observations("hu20", 32, 8)
    x = torch.from_numpy(obs[:200].copy())
    # Absent card and action slots are zeros with a zero present flag; changing nothing else in
    # them must not move the output (they are masked out of attention).
    junk = x.clone()
    cards = junk[:, :126].view(-1, 7, 18)
    acts = junk[:, 136:376].view(-1, 24, 10)
    absent_c, absent_a = cards[:, :, 17] == 0, acts[:, :, 0] == 0
    assert absent_c.any() and absent_a.any()
    rc, ra = torch.randn_like(cards), torch.randn_like(acts)
    rc[:, :, 17], ra[:, :, 0] = 0.0, 0.0
    cards[absent_c] = rc[absent_c]
    acts[absent_a] = ra[absent_a]
    assert not torch.equal(x, junk)
    with torch.no_grad():
        assert torch.allclose(pol(x), pol(junk), atol=1e-5)
    assert sum(p.numel() for p in pol.parameters()) == 72_901


def test_the_packed_transformer_is_the_plain_masked_one():
    """Training runs the transformer packed (rows grouped by their number of present tokens,
    no padding, the last block on the summary token only); it is the same function, with the
    same gradients, as the plain masked form."""
    pol = randomised("tf", 9)
    _, obs, _, _ = observations("hu20", 128, 10)
    x = torch.from_numpy(obs)
    outs, grads = [], []
    for packed in (False, True):
        pol.packed = packed
        pol.zero_grad()
        y = pol(x)
        y.pow(2).sum().backward()
        outs.append(y.detach())
        grads.append([p.grad.clone() for p in pol.parameters()])
    assert torch.allclose(outs[0], outs[1], atol=1e-5)
    for a, b in zip(*grads):
        assert (a - b).abs().max() <= 1e-4 * a.abs().max().clamp_min(1e-6)


# ------------------------------------------------------------------------- push-or-fold

def test_the_push_or_fold_scorer_is_the_app_solvers():
    from app.solver.pushfold import solve_push_fold
    from tools.n1.pushfold import game
    g = game("pf20")
    obs, masks = g.observations()
    assert obs.shape == (338, OBS_LEN) and masks.shape == (338, 5)
    sol = solve_push_fold(20.0)
    table = np.zeros((338, 5))
    jam, call = np.asarray(sol.jam, float), np.asarray(sol.call, float)
    table[:169, 4], table[:169, 0] = jam, 1 - jam
    table[169:, 1], table[169:, 0] = call, 1 - call
    s = g.score_table(table)
    assert s["exploitability"] == pytest.approx(sol.exploitability, abs=1e-9)
    assert s["exploitability"] < 1e-4 and s["value_sb"] == pytest.approx(sol.value_sb, abs=1e-9)
    uniform = np.where(masks, 0.5, 0.0)
    assert g.score_table(uniform)["exploitability"] > 0.5


def test_the_logit_equilibrium_and_the_alpha_end_rule():
    from tools.n1.pushfold import choose_alpha_end, game, interpolate
    g = game("pf10")
    table = g.floor_table((1.0, 0.3, 0.1, 0.03))
    b = [r["exploitability"] for r in table]
    assert all(r["residual"] <= 1e-9 for r in table) and b == sorted(b, reverse=True) and b[-1] > 0
    # The fixed point: each probability is the logit response to its own values.
    jam, call, _ = g.aqre(0.3)
    d_sb, d_bb = g.deltas(jam, call)
    assert np.allclose(jam, 1 / (1 + np.exp(-d_sb / 0.3)), atol=1e-8)
    assert np.allclose(call, 1 / (1 + np.exp(-d_bb / 0.3)), atol=1e-8)
    assert interpolate(table, 0.3) == pytest.approx(table[1]["exploitability"])
    lo, hi = table[2], table[1]
    mid = math.sqrt(lo["tau"] * hi["tau"])
    assert interpolate(table, mid) == pytest.approx(math.sqrt(lo["exploitability"] * hi["exploitability"]))
    # The rule: the largest alpha_end of the ladder whose floor at 1.1 alpha sigma M is at most
    # 2.5 mbb.
    fake = [{"tau": t, "exploitability": 0.01 * t} for t in (0.01, 0.1, 1.0, 10.0)]
    pick = choose_alpha_end(fake, 300.0)  # B(tau) = 0.01 tau, so tau at most 0.25 bb
    assert pick["alpha_end"] == max(a for a in spec.ALPHA_LADDER if 1.1 * a * 3.0 <= 0.25)
    assert choose_alpha_end(fake, 1e6)["alpha_end"] == 0.003


# ------------------------------------------------------------------------- the rules

def test_the_seeds_and_the_mixture_are_the_pre_registrations():
    seeds = json.load(open(REPO / "docs" / "research" / "seeds.json"))
    text = json.dumps(seeds)
    for name in ("gate-n1", "n1-screen", "n1-checkpoint", "n1-development"):
        assert f'"{name}"' in text
    assert spec.GAMES["pf20"].gate_seeds == (1305001, 1305002, 1305003)
    assert spec.GAMES["hu20"].gate_seeds == (1305007, 1305008, 1305009)
    assert (spec.GAMES["hu20"].h2h_deals, spec.GAMES["hu20"].lbr_deals) == (1305021, 1305023)
    assert spec.GAMES["hu20"].pilot_deals == (1305025, 1305026)
    assert spec.SCREEN_SEEDS == {"ff": (1305201, 1305202), "tf": (1305203, 1305204)}
    assert spec.GAMES["hu20"].checkpoint_deals == 1305301
    every = 1000
    assert spec.mixture_checkpoints(0, every) == [(0, 1.0)]
    assert spec.mixture_checkpoints(3, every) == [(1, 1000.0), (2, 2000.0), (3, 3000.0)]
    assert [j for j, _ in spec.mixture_checkpoints(16, every)] == list(range(9, 17))
    assert spec.round_length(3.7e7, 1.5, True) == 2 ** 25
    assert spec.round_length(5.1e7, 6.0, False) == (int(5.1e7 * 6) // 2 ** 20) * 2 ** 20
    assert spec.game_arm("pf20") == "D1" and spec.game_arm("hu20") == "D0"
    c = spec.arm("D1", 0.0125, "tf")
    assert c.entropy == 0.0125 and c.net == "tf" and c.form == "mmd" and c.lr_decay_from > 0
    assert spec.arm("D0", 0.05, "ff").lr_decay_from == 0


def test_the_flags():
    T = 10.0
    # Divergence: two checkpoints in a row above m + 0.5 max(m, T).
    assert flags.diverges([50, 4, 9.5, 9.5], T) is True    # above 4 + 0.5 x 10 twice
    assert flags.diverges([50, 4, 9.5, 8, 9.5], T) is False
    assert flags.diverges([50, 4, 9.0, 9.0], T) is False
    assert flags.diverges([1.0, 0.1, 0.16, 0.16]) is True  # push-or-fold: 1.5 m
    # Collapse: entropy under 5% of H_0 while E > 3T.
    assert flags.collapses([50, 40], [1.0, 0.04], T) is True
    assert flags.collapses([50, 20], [1.0, 0.04], T) is False
    # Cycling over the last four, against max(mean, T).
    assert flags.cycles([5, 1, 4, 2, 5], T) is True     # range 4 > 3.0, slope not negative
    assert flags.cycles([5, 1, 3, 2, 3], T) is False    # range 2 < 3.0
    assert flags.cycles([0.5, 0.2, 0.4, 0.3, 0.45]) is True
    # 2.8 at A (k = 16): undertrained and stalled.
    ck = lambda es: [{"k": k, "E": e} for k, e in es]  # noqa: E731
    p = flags.progress(ck([(4, 40.0), (8, 30.0), (16, 20.0)]), "E", 16, T, T)
    assert p == {"undertrained": True, "stalled": False}
    p = flags.progress(ck([(4, 30.0), (8, 29.0), (16, 28.8)]), "E", 16, T, T)
    assert p == {"undertrained": False, "stalled": True}
    p = flags.progress(ck([(4, 3.0), (8, 2.9), (16, 2.8)]), "E", 16, T, T)
    assert p["stalled"] is False  # at the target
    runs = [{"nan": False, "diverges": True, "collapses": False, "cycles": False}] * 2 + \
           [{"nan": False, "diverges": False, "collapses": False, "cycles": False}]
    assert flags.gate_flags(runs)["divergence"] is True
    assert flags.gate_flags(runs[1:])["divergence"] is False


def test_the_exploiter_hand_counts_follow_the_cpu_budget():
    from tools.n1.plan import n_e
    costs = {"setup_cpu_seconds": 600.0, "cpu_seconds_a_hand": {"fcpa14": 0.05, "b56_14": 0.148}}
    # 0.05 s: 200,000 hands is 10,600 s, under 4 hours; 0.148 s: 100,000 is 15,400 s, over.
    assert n_e(costs) == {"fcpa14": 200_000, "b56_14": 50_000}
    # None of the four fits: the largest multiple of 100 that does (13,800 / 1.389 = 9,935).
    costs["cpu_seconds_a_hand"] = {"fcpa14": 0.69, "b56_14": 1.389}
    assert n_e(costs) == {"fcpa14": 20_000, "b56_14": 9_900}


# ------------------------------------------------------------------------- training

def tiny(game: str, form: str = "ff", alpha: float = 0.05):
    return replace(spec.arm(spec.game_arm(game), alpha, form), hidden=32, episodes=64)


def strip(rows):
    return [{k: v for k, v in r.items() if k not in ("cpu_s", "wall_s", "h2h_seconds")} for r in rows]


def test_a_push_or_fold_run_stopped_and_resumed_ends_where_an_uninterrupted_one_does(tmp_path):
    L, every = 24_000, 3_000
    cfg = tiny("pf20")
    a = Run("pf20", cfg, 11, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None)
    assert a.train() == 0
    b = Run("pf20", cfg, 11, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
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
    assert not (tmp_path / "b" / "done.json").exists()
    c = Run("pf20", cfg, 11, L, every, 1.0, str(tmp_path / "b"), log=lambda s: None)
    assert c.train() == 0
    ra, rb = read_metrics(str(tmp_path / "a")), read_metrics(str(tmp_path / "b"))
    ck = [r for r in ra if r["kind"] == "checkpoint"]
    assert strip(ra) == strip(rb) and [r["k"] for r in ck] == list(range(9))
    assert all(r["avg_linear"] is not None for r in ck[1:]) and ck[-1]["mixture"] == list(range(1, 9))
    sa = torch.load(tmp_path / "a" / "state.pt", weights_only=True)
    sb = torch.load(tmp_path / "b" / "state.pt", weights_only=True)
    for k in sa["nets"]:
        assert torch.equal(sa["nets"][k], sb["nets"][k])
    assert sa["t"] == sb["t"] and sa["env_rng"] == sb["env_rng"] and torch.equal(sa["gen"], sb["gen"])
    for k in sa["tables"]:
        assert torch.equal(sa["tables"][k], sb["tables"][k])
    # Another run's state is refused, and an ended run is not run again.
    with pytest.raises(ValueError):
        Run("pf20", cfg, 12, L, every, 1.0, str(tmp_path / "x"), log=lambda s: None).load(sa)
    assert Run("pf20", cfg, 11, L, every, 1.0, str(tmp_path / "a"), log=lambda s: None).train() == 0
    # The cap stops a run and it is read where it stopped.
    d = Run("pf20", cfg, 13, L, every, 0.0, str(tmp_path / "d"), log=lambda s: None)
    assert d.train() == 0 and json.load(open(tmp_path / "d" / "done.json"))["status"] == "cap"


def test_mmd_self_play_learns_push_or_fold():
    """A short run (small network) brings PF10 from the uniform policy well down; a regression
    check on learning, not N1's gate."""
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        L = 160_000
        r = Run("pf10", replace(tiny("pf10"), hidden=64, episodes=256), 21, L, L // 4, 1.0, d, log=lambda s: None)
        r.train()
        ck = [x for x in read_metrics(d) if x["kind"] == "checkpoint"]
        assert ck[0]["E"] > 0.3 and ck[-1]["E"] < 0.1, [c["E"] for c in ck]


@needs_bin
@pytest.mark.parametrize("form", ["ff", "tf"])
def test_a_full_game_run_scores_its_mixture_in_the_arena_and_resumes(tmp_path, form, monkeypatch):
    """The full game's path end to end on a cheap opponent (an arena test agent, never a
    result): checkpoints, the rolling mixture's file, its match and the last iterate's, every
    action legal, and a stop and resume that ends bit for bit where an uninterrupted run does."""
    monkeypatch.setattr("tools.n1.train.POLICYNET", str(BIN))
    L, every = 3_000, 1_000
    cfg = tiny("hu20", form)
    kw = dict(blueprint="builtin:call", checkpoint_deals=200, log=lambda s: None)
    a = Run("hu20", cfg, 31, L, every, 1.0, str(tmp_path / "a"), **kw)
    assert a.train() == 0
    ck = [r for r in read_metrics(str(tmp_path / "a")) if r["kind"] == "checkpoint"]
    assert [r["k"] for r in ck] == [0, 1, 2, 3] and all(r["illegal"] == 0 for r in ck)
    assert ck[0]["E"] == pytest.approx(-ck[0]["last_bb_per_100"]) and ck[0]["H"] > 0.5
    mix = json.load(open(tmp_path / "a" / "mixture-3.json"))
    assert [n["file"] for n in mix["networks"]] == ["ckpt-1.psnet", "ckpt-2.psnet", "ckpt-3.psnet"]
    b = Run("hu20", cfg, 31, L, every, 1.0, str(tmp_path / "b"), **kw)
    real = b.update

    def update_then_stop():
        out = real()
        b.stop = b.t > 1_500
        return out
    b.update = update_then_stop
    assert b.train() == 75
    c = Run("hu20", cfg, 31, L, every, 1.0, str(tmp_path / "b"), **kw)
    assert c.train() == 0
    assert strip(read_metrics(str(tmp_path / "a"))) == strip(read_metrics(str(tmp_path / "b")))


@needs_bin
def test_the_lbr_command_scores_a_mixture_and_pairs_its_deals(tmp_path):
    pol = randomised("ff", 3)
    export_policy(pol, "ff", str(tmp_path / "a.psnet"))
    pol2 = randomised("ff", 4)
    export_policy(pol2, "ff", str(tmp_path / "b.psnet"))
    json.dump({"game": "hu20", "networks": [{"file": "a.psnet", "weight": 1}, {"file": "b.psnet", "weight": 3}]},
              open(tmp_path / "m.json", "w"))
    out = []
    for spec_, label in ((str(tmp_path / "m.json"), "m"), (str(tmp_path / "a.psnet"), "a")):
        r = subprocess.run([str(BIN), "lbr", "--strategy", spec_, "--game", "hu20", "--settings", "b56_14",
                            "--hands", "8", "--seed", "5", "--threads", "2", "--deals", str(tmp_path),
                            "--label", label], capture_output=True, text=True, timeout=900)
        assert r.returncode == 0, r.stderr
        out.append(json.loads(r.stdout.strip().splitlines()[-1]))
    assert out[0]["hands"] == 8 and out[0]["extra"]["weights"] == [0.25, 0.75]
    r = subprocess.run([str(BIN), "minus", out[0]["deals_file"], out[1]["deals_file"]],
                       capture_output=True, text=True, timeout=60)
    m = json.loads(r.stdout)
    assert m["difference"] == pytest.approx(out[0]["bb_per_100"] - out[1]["bb_per_100"], abs=1e-6)


# ------------------------------------------------------------------------- the queue

@pytest.mark.alone  # the job has to be under way within 3 s (pytest.ini)
def test_the_queue_stops_the_first_job_on_purpose_and_resumes_it(tmp_path):
    plan = {"pf20": {"length": 400_000, "budget_hours": 0.8, "alpha_end": 0.05},
            "pf10": {"length": 400_000, "budget_hours": 0.8, "alpha_end": 0.05}}
    jobs = queue.pf_gate_jobs(plan, ["pf20"], 3.0, root=str(tmp_path))
    assert [j["seed"] for j in jobs] == [1305001, 1305002, 1305003]
    assert jobs[0]["interrupt_after"] == 3.0 and jobs[1]["interrupt_after"] is None
    assert jobs[0]["cap_hours"] == pytest.approx(1.0) and jobs[0]["arm"] == "D1"
    j = dict(jobs[0], seed=7, out=str(tmp_path / "gate" / "pf20" / "ff-7"))
    out = subprocess.run([sys.executable, "-c",
                          "import sys, json; from tools.n1 import queue; "
                          f"sys.exit(queue.Queue([json.loads({json.dumps(json.dumps(j))})], 1).run())"],
                         cwd=REPO, capture_output=True, text=True, timeout=900)
    assert out.returncode == 0, out.stdout + out.stderr
    assert "SIGTERM on purpose" in out.stdout and "exit 75, state saved; resuming" in out.stdout
    assert os.path.exists(os.path.join(j["out"], "interrupted.json"))
    done = json.load(open(os.path.join(j["out"], "done.json")))
    assert done["status"] == "done" and done["t"] >= 400_000
    assert "resumed at t" in open(os.path.join(j["out"], "log.txt")).read()
    assert queue.finished(j)
    screen = queue.screen_jobs({"hu20": {"alpha_end": 0.01, "screen": {"budget_hours": 6, "ff": {"length": 2 ** 30},
                                                                        "tf": {"length": 2 ** 28}}}},
                               60.0, "bp.bps", root=str(tmp_path))
    assert [(x["form"], x["seed"]) for x in screen] == [("ff", 1305201), ("ff", 1305202), ("tf", 1305203),
                                                        ("tf", 1305204)]
    assert screen[0]["interrupt_after"] == 60.0 and all(x["interrupt_after"] is None for x in screen[1:])
    assert all(x["arm"] == "D0" and x["cap_hours"] == 7.5 for x in screen)

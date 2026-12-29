"""Somebody who knows nothing and learns by playing against five of one bot: the repaired learner of tools/abr6 (T3, ../s0/abr6/PREREG_FIX.md).

    python3 learn.py --against 'blueprint:FILE?read=...' --tables CARDS --grid menu|wide-t|wide-t-before|wide-t-after --hands 1000000 --seed S --out DIR [--points 10000,100000]

Nothing in the learning is new. Three things are counted differently here: the learning rate, the entropy and the exploring weight fall over the HANDS that the
learner has, not over its decisions; its play is saved after given numbers of hands (policy-HANDS.json, for `abr6 eval`); and purse.jsonl says what it won or lost
in all its hands so far, the explored ones too, because that is what learning costs. A stopped run goes on with the same command.

For a slow bot (step U): --threads 4 asks it for four hands at once (other hands than with one thread, the same for any number above one; more than one needs the
engine's binding of 27 December 2026). --start RUN/state.pt begins with what another learner of the same grid had learned, not with nothing.
"""
import argparse
import json
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))

import torch  # noqa: E402

from tools.abr6 import spec, train  # noqa: E402

HANDS_AN_UPDATE = ((30_000, 256), (300_000, 1024))  # up to so many hands in all: so many an update (PLAN.md, chosen on practice seeds); more: T3's own 4,096


class Purse:
    """The table, and what the learner has won at it in every hand."""

    def __init__(self, env):
        self.env, self.chips, self.squares, self.hands = env, 0.0, 0.0, 0

    def __getattr__(self, name):
        return getattr(self.env, name)

    def count(self, ended):
        for _, chips in ended:
            self.chips += chips
            self.squares += chips * chips
            self.hands += 1
        return ended

    def reset(self):
        return self.count(self.env.reset())

    def step(self, actions):
        return self.count(self.env.step(actions))

    def state(self):
        return {**self.env.state(), "purse": [self.chips, self.squares, self.hands]}

    def load(self, st):
        self.env.load(st)
        self.chips, self.squares, self.hands = st["purse"]


def update_size(hands):
    return next((n for most, n in HANDS_AN_UPDATE if hands <= most), spec.TABLE_FIX.episodes)


def learn(against, tables, grid, hands, seed, out, points=(), episodes=None, lr=None, log=print, threads=1, start=None, entropy=None):
    cfg = spec.replace(spec.TABLE_FIX, episodes=episodes or update_size(hands), **({"lr": lr} if lr else {}), **({"entropy": entropy} if entropy is not None else {}))
    target = train.TableTarget(against, grid, cfg, seed, tables=tables, threads=threads)
    target.env = Purse(target.env)
    run = train.Run(target, cfg, seed, hands, hands, 100.0, out, log=log)
    os.makedirs(out, exist_ok=True)
    if os.path.exists(run.path("done.json")):
        return
    points = sorted({p for p in points if p < hands} | {hands})
    if os.path.exists(run.path("state.pt")):
        run.load(torch.load(run.path("state.pt"), weights_only=False))
    else:
        if start:
            run.nets.load_state_dict(torch.load(start, weights_only=False)["nets"])
        train.write_json(run.path("manifest.json"), {**run.manifest(), "hands": hands, "points": points, **({"start": str(start)} if start else {})})
        save(run, 0)
        run.save()
    saved = time.time()
    while run.hands < hands:
        before = run.hands
        u = run.update()
        assert not u["nan"], f"{out}: not a number after {run.hands} hands"
        run.t = run.hands  # the schedules read t against the length: both are hands here
        for p in points:
            if before < p <= run.hands:
                save(run, p)
        if time.time() - saved > 300:
            run.save()
            saved = time.time()
    run.save()
    train.write_json(run.path("done.json"), {"hands": run.hands, "updates": run.updates, "cpu_hours": run.cpu_s() / 3600, "illegal": target.env.illegal_target})
    log(f"{out}: {run.hands:,} hands, {run.cpu_s() / 60:.1f} minutes")


def save(run, point):
    env = run.env
    train.write_json(run.path(f"policy-{point}.json"), train.policy_json(run.nets.policy, {
        "against": run.target.against, "grid": run.target.grid, "checkpoint": point, "t": run.t, "tensor_len": env.tensor_len, "features": env.feature_version,
        "columns": env.column_names()}))
    path = run.path("purse.jsonl")
    rows = [r for r in map(json.loads, open(path)) if r["point"] < point] if os.path.exists(path) else []
    rows.append({"point": point, "hands": env.hands, "bb": env.chips / env.big_blind, "squares": env.squares / env.big_blind ** 2, "cpu_s": round(run.cpu_s(), 1)})
    with open(path + ".part", "w") as f:
        f.writelines(json.dumps(r) + "\n" for r in rows)
    os.replace(path + ".part", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("against", "out"):
        ap.add_argument(f"--{name}", required=True)
    ap.add_argument("--tables")
    ap.add_argument("--grid", required=True, choices=("menu", "wide-t", "wide-t-before", "wide-t-after"))
    for name in ("hands", "seed"):
        ap.add_argument(f"--{name}", required=True, type=int)
    ap.add_argument("--episodes", type=int)
    ap.add_argument("--lr", type=float)
    ap.add_argument("--points", default="")
    ap.add_argument("--threads", type=int, default=1)
    ap.add_argument("--start")
    ap.add_argument("--entropy", type=float)
    a = ap.parse_args()
    learn(a.against, a.tables, a.grid, a.hands, a.seed, a.out, [int(p) for p in a.points.split(",") if p], a.episodes, a.lr, threads=a.threads, start=a.start, entropy=a.entropy)

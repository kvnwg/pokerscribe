"""How much each luck-reduction tool narrows a match, from the arena's per-hand rows.

The rows come from `arena --rows FILE`, `blueprint table-match --rows FILE` or the
`six_max_lab` example (engine/crates/blueprint/examples): one row per hand for one agent
(the one being measured), with its real chips, the main score (all-in equity), AIVAT's score
and AIVAT's corrections by kind. See `docs/research/runs/variance/README.md`.

    python tools/variance.py ROWS [ROWS ...] [--effects 3,10] [--batches 20] [--json OUT]

Every estimator below has the same expected value as the real chips (each is the real
chips minus terms that average exactly 0), so they differ only in their standard error:

- `plain`: one hand per deal, the lineup rotated one seat a deal (the arena's plain play:
  the duplicate run's hand with rotation `deal % players` is exactly that hand).
- `plain+equity`, `plain+aivat`: the same hand, scored with all-in equity or AIVAT.
- `duplicate`: every rotation of the deal, real chips.
- `main`: duplicate with all-in equity (the arena's main figure, the gates' "plain figure").
- `aivat`: duplicate with AIVAT (the arena's AIVAT figure).
- `plain+deal`, `plain+deal+cards`, `duplicate+cards`, `duplicate+cards+own`: the real
  chips minus some of AIVAT's corrections (the deal's; the board cards'; the agent's own
  actions'), each with weight 1, so still unbiased: what each kind of luck term cuts.
  (In duplicate play the deal's correction adds up to 0 over the rotations.)
- `cv:*`: control variates, cross-fitted. The real chips minus a weighted sum of terms
  that average 0: AIVAT's corrections by kind and the all-in equity adjustment. The
  weights are fitted on the other half of the deals (even deals for odd ones and the other
  way round), so no deal's weights see its own result and the estimate keeps no bias;
  `--weights FILE` applies weights fitted elsewhere (frozen) instead.

The checks: AIVAT minus main, AIVAT minus the real chips and main minus the real chips,
deal by deal, with their SE; the z of each batch of deals, whose spread says whether the
SEs are right (their variance should be about 1); the kurtosis of the per-deal values. And
seat rotation's share: how much of one hand's variance lies between the seats.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

import numpy as np

# The kinds of AIVAT correction, in the rows' order (engine/crates/arena/src/aivat.rs).
PARTS = (
    "deal",
    "flop",
    "turn",
    "river",
    "own-preflop",
    "own-postflop",
    "others-preflop",
    "others-postflop",
)


def load_rows(path: str | Path) -> tuple[dict, np.ndarray]:
    """The header and the rows (one row per hand, one column per field)."""
    with open(path, "rb") as f:
        header = json.loads(f.readline())
        data = np.frombuffer(f.read(), dtype="<f8")
    fields = header["fields"]
    return header, data.reshape(-1, len(fields))


class Match:
    """One match's rows, deal by deal, in chips per hand for one seat of the agent."""

    def __init__(self, header: dict, rows: np.ndarray, name: str = ""):
        self.name = name
        self.header = header
        config = header["config"]
        self.lineup = config["lineup"]
        self.players = len(self.lineup)
        self.agent = header["agent"]
        self.places = self.lineup.count(self.agent)
        self.big_blind = config["big_blind"]
        self.duplicate = config["duplicate"]
        col = {f: i for i, f in enumerate(header["fields"])}
        deal = rows[:, col["deal"]].astype(np.int64)
        rotation = rows[:, col["rotation"]].astype(np.int64)
        deals = np.unique(deal)
        if not np.array_equal(deals, np.arange(len(deals))):
            raise ValueError(f"{name}: the deals are not 0 to {len(deals) - 1}")
        self.deals = len(deals)
        self.replays = len(rows) // self.deals
        if self.replays * self.deals != len(rows):
            raise ValueError(f"{name}: not the same number of hands in every deal")
        order = np.lexsort((rotation, deal))
        rows = rows[order]
        deal, rotation = deal[order], rotation[order]
        shape = (self.deals, self.replays)
        per_seat = 1.0 / self.places

        def grid(field: str) -> np.ndarray:
            return rows[:, col[field]].reshape(shape) * per_seat

        self.actual = grid("actual")
        self.main = grid("main")
        self.aivat = grid("aivat")
        self.parts = np.stack([grid("part:" + k) for k in PARTS], axis=-1)
        rot = rotation.reshape(shape)
        # The plain hand of each deal: the rotation plain play would have used.
        want = np.arange(self.deals) % self.players
        hit = rot == want[:, None]
        self.has_plain = self.duplicate and bool(np.all(hit.sum(axis=1) == 1))
        self.plain_index = np.argmax(hit, axis=1)

    def per_100(self, x: np.ndarray) -> np.ndarray:
        return x * 100.0 / self.big_blind

    def deal_mean(self, x: np.ndarray) -> np.ndarray:
        """Per deal, the mean over its hands (the arena's sample)."""
        return x.mean(axis=1)

    def plain(self, x: np.ndarray) -> np.ndarray:
        """Per deal, the one hand plain play would have played."""
        return x[np.arange(self.deals), self.plain_index]


def stats(samples: np.ndarray) -> tuple[float, float]:
    """Mean and its SE (sample sd over sqrt n)."""
    n = len(samples)
    return float(samples.mean()), float(samples.std(ddof=1) / math.sqrt(n))


def excess_kurtosis(x: np.ndarray) -> float:
    d = x - x.mean()
    v = (d * d).mean()
    return float((d**4).mean() / (v * v) - 3.0) if v > 0 else float("nan")


def batch_z(x: np.ndarray, batches: int) -> dict:
    """The z of each of `batches` equal blocks of deals, against 0, and what their spread
    says about the SE: variance about 1 if the SEs are right."""
    n = len(x) // batches
    zs = []
    for b in range(batches):
        m, se = stats(x[b * n : (b + 1) * n])
        zs.append(m / se if se > 0 else 0.0)
    zs = np.array(zs)
    return {
        "batches": batches,
        "deals_each": n,
        "z": [round(float(z), 3) for z in zs],
        "variance_of_z": float(zs.var(ddof=1)),
        "largest_abs_z": float(np.abs(zs).max()),
    }


def fit(y: np.ndarray, x: np.ndarray) -> np.ndarray:
    """Least-squares weights of y on the columns of x (with an intercept, not returned)."""
    a = np.column_stack([np.ones(len(y)), x])
    coef, *_ = np.linalg.lstsq(a, y, rcond=None)
    return coef[1:]


def crossfit(
    y: np.ndarray, x: np.ndarray, frozen: np.ndarray | None = None
) -> tuple[np.ndarray, np.ndarray]:
    """y minus a weighted sum of the zero-mean columns of x, per deal, with the weights
    fitted on the other half of the deals (by parity), or `frozen` if given. Returns the
    samples and the weights (the two halves' average, for the report)."""
    if frozen is not None:
        return y - x @ frozen, frozen
    odd = np.arange(len(y)) % 2 == 1
    out = np.empty_like(y)
    w_even = fit(y[odd], x[odd])  # used on the even deals
    w_odd = fit(y[~odd], x[~odd])
    out[~odd] = y[~odd] - x[~odd] @ w_even
    out[odd] = y[odd] - x[odd] @ w_odd
    return out, (w_even + w_odd) / 2


def estimators(m: Match, frozen: dict | None = None) -> dict[str, tuple[np.ndarray, int]]:
    """Every estimator's per-deal samples (bb/100), with the hands one sample costs."""
    out: dict[str, tuple[np.ndarray, int]] = {}
    r = m.replays
    if m.has_plain:
        out["plain"] = (m.per_100(m.plain(m.actual)), 1)
        out["plain+equity"] = (m.per_100(m.plain(m.main)), 1)
        out["plain+aivat"] = (m.per_100(m.plain(m.aivat)), 1)
    out["duplicate"] = (m.per_100(m.deal_mean(m.actual)), r)
    out["main"] = (m.per_100(m.deal_mean(m.main)), r)
    out["aivat"] = (m.per_100(m.deal_mean(m.aivat)), r)

    actual = m.per_100(m.deal_mean(m.actual))
    main = m.per_100(m.deal_mean(m.main))
    aivat = m.per_100(m.deal_mean(m.aivat))
    parts = m.per_100(m.deal_mean(m.parts))  # deals x kinds
    equity = main - actual  # the all-in equity adjustment: averages 0
    frozen = frozen or {}

    # Part of AIVAT: the real chips minus some of its corrections, each with weight 1, so
    # still unbiased; they show what each kind of luck term cuts.
    cards = [PARTS.index(k) for k in ("flop", "turn", "river")]
    own = [PARTS.index(k) for k in ("own-preflop", "own-postflop")]
    if m.has_plain:
        p_parts = m.per_100(m.plain(m.parts))
        p_actual = m.per_100(m.plain(m.actual))
        out["plain+deal"] = (p_actual - p_parts[:, 0], 1)
        out["plain+deal+cards"] = (p_actual - p_parts[:, [0] + cards].sum(axis=1), 1)
    out["duplicate+cards"] = (actual - parts[:, cards].sum(axis=1), r)
    out["duplicate+cards+own"] = (actual - parts[:, cards + own].sum(axis=1), r)

    def cv(name: str, y: np.ndarray, x: np.ndarray):
        w = frozen.get(name)
        samples, weights = crossfit(y, x, None if w is None else np.array(w))
        out[name] = (samples, r)
        out[name + ":weights"] = weights  # type: ignore[assignment]

    # main + b (AIVAT - main): AIVAT's difference from main as one control variate.
    cv("cv:main+aivat", main, (main - aivat)[:, None])
    # The real chips minus a weight per kind of AIVAT correction.
    cv("cv:parts", actual, parts)
    # The same with the all-in equity adjustment as one more term.
    cv("cv:parts+equity", actual, np.column_stack([parts, -equity]))
    if m.has_plain:
        p_actual = m.per_100(m.plain(m.actual))
        p_main = m.per_100(m.plain(m.main))
        p_parts = m.per_100(m.plain(m.parts))
        cv("cv:plain+parts+equity", p_actual, np.column_stack([p_parts, -(p_main - p_actual)]))
        out["cv:plain+parts+equity"] = (out["cv:plain+parts+equity"][0], 1)
    return out


def hands_for(sd_hand: float, effect: float, z: float = 2.5) -> float:
    """Hands for an edge of `effect` bb/100 to sit at z SEs, with this sd per hand."""
    return (z * sd_hand / effect) ** 2


def analyse(m: Match, effects: list[float], batches: int, frozen: dict | None = None) -> dict:
    est = estimators(m, frozen)
    rows = {}
    base_sd = None
    for name, value in est.items():
        if name.endswith(":weights"):
            continue
        samples, cost = value
        mean, se = stats(samples)
        hands = len(samples) * cost
        sd_hand = se * math.sqrt(hands)
        if base_sd is None:
            base_sd = sd_hand
        rows[name] = {
            "bb_per_100": mean,
            "se": se,
            "hands": hands,
            "sd_per_hand": sd_hand,
            "hands_ratio": (sd_hand / base_sd) ** 2,
            "hands_for": {str(e): hands_for(sd_hand, e) for e in effects},
        }
        w = est.get(name + ":weights")
        if w is not None:
            rows[name]["weights"] = [round(float(x), 4) for x in np.atleast_1d(w)]
    actual = m.per_100(m.deal_mean(m.actual))
    main = m.per_100(m.deal_mean(m.main))
    aivat = m.per_100(m.deal_mean(m.aivat))
    checks = {}
    for label, diff in (
        ("aivat-main", aivat - main),
        ("aivat-actual", aivat - actual),
        ("main-actual", main - actual),
    ):
        mean, se = stats(diff)
        checks[label] = {
            "mean": mean,
            "se": se,
            "z": mean / se if se > 0 else 0.0,
            "excess_kurtosis": excess_kurtosis(diff),
            "batches": batch_z(diff, batches),
        }
    # Seat rotation: the share of one hand's variance that lies between the seats (the
    # rotation of a duplicate deal fixes the agent's seat). Rotating the seats deal by deal,
    # as plain play does, removes it against seats drawn at random.
    seats = {}
    for label, g in (("actual", m.actual), ("main", m.main), ("aivat", m.aivat)):
        g = m.per_100(g)
        seats[label] = float(g.mean(axis=0).var() / g.var()) if g.var() > 0 else 0.0
    return {
        "name": m.name,
        "players": m.players,
        "lineup": m.lineup,
        "agent": m.agent,
        "deals": m.deals,
        "replays": m.replays,
        "seed": m.header["config"]["seed"],
        "estimators": rows,
        "checks": checks,
        "between_seats": seats,
    }


def markdown(result: dict, effects: list[float]) -> str:
    lines = [
        f"### {result['name']}: {result['players']} players, lineup {result['lineup']}, "
        f"{result['deals']:,} deals, seed {result['seed']}",
        "",
        "| Estimator | bb/100 | SE | sd a hand | Hands, share of the first | "
        + " | ".join(f"Hands for 2.5 SE at {e:g}" for e in effects)
        + " |",
        "| --- | ---: | ---: | ---: | ---: | " + " | ".join("---:" for _ in effects) + " |",
    ]
    for name, r in result["estimators"].items():
        lines.append(
            f"| {name} | {r['bb_per_100']:+.2f} | {r['se']:.2f} | {r['sd_per_hand']:.1f} | "
            f"{r['hands_ratio']:.3f} | "
            + " | ".join(f"{r['hands_for'][str(e)]:,.0f}" for e in effects)
            + " |"
        )
    weights = [(n, r["weights"]) for n, r in result["estimators"].items() if "weights" in r]
    if weights:
        lines.append("")
        for n, w in weights:
            lines.append(f"- {n} weights: {', '.join(f'{x:.3f}' for x in w)}")
    lines += ["", "| Check | Mean | SE | z | Excess kurtosis | Variance of batch z |",
              "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for label, c in result["checks"].items():
        lines.append(
            f"| {label} | {c['mean']:+.3f} | {c['se']:.3f} | {c['z']:+.2f} | "
            f"{c['excess_kurtosis']:.1f} | {c['batches']['variance_of_z']:.2f} "
            f"({c['batches']['batches']} of {c['batches']['deals_each']:,}) |"
        )
    seats = result.get("between_seats")
    if seats:
        lines += ["", "Share of one hand's variance between the seats: "
                  + ", ".join(f"{k} {v:.2%}" for k, v in seats.items())]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("rows", nargs="+")
    ap.add_argument("--effects", default="3,10", help="edges in bb/100 (default 3,10)")
    ap.add_argument("--batches", type=int, default=20)
    ap.add_argument("--weights", help="JSON of frozen control-variate weights by estimator")
    ap.add_argument("--json", help="save every result here")
    a = ap.parse_args(argv)
    effects = [float(x) for x in a.effects.split(",")]
    frozen = json.loads(Path(a.weights).read_text()) if a.weights else None
    results = []
    for path in a.rows:
        header, rows = load_rows(path)
        m = Match(header, rows, Path(path).stem)
        r = analyse(m, effects, a.batches, frozen)
        results.append(r)
        print(markdown(r, effects))
        print()
    if a.json:
        Path(a.json).write_text(json.dumps(results, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

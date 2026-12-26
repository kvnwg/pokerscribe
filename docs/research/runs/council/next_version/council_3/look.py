"""How often a look like council-3's last step says "buy the exam", if the true leads were these (README.md, "What it takes to buy the exam")::

    python3 docs/research/runs/council/next_version/council_3/look.py

Only the exam's weak tables, in numpy, because every made-up job needs its own chance: the exam's own reader (../../../exam/fourth/chances.py) would take an hour. A test holds the two together."""
import numpy as np

EXAM, STRONG = 1800, 0.975      # sessions a kind and test, and the chance that nothing among strong files stops a council that loses nothing there
TRUTHS = ((5, 5, 5), (3, 3, 3), (8, 0, 8), (8, -1, 8), (8, -3, 8))


def chance(leads: np.ndarray, error: float, apart: float, rng: np.random.Generator, draws: int = 1500) -> np.ndarray:
    """For each row of leads as read, each with this error: how often the exam adopts. No kind may be behind by 2, 1.96 errors included, and the mean wins by 2.5 errors in both tests."""
    one = apart / np.sqrt(EXAM)
    true = leads[:, None, :] + error * rng.normal(size=(draws, 3))[None]
    tests = true[:, :, None, :] + one * rng.normal(size=(draws, 2, 3))[None]
    kinds = (tests.mean(2) - 1.96 * one / np.sqrt(2) > -2).all(-1)
    return STRONG * (kinds & (tests.mean(-1) > 2.5 * one / np.sqrt(3)).all(-1)).mean(1)


def bought(truth: tuple, sessions: int, apart: float, rng: np.random.Generator, jobs: int = 1500) -> float:
    error = apart / np.sqrt(sessions)
    read = np.array(truth) + error * rng.normal(size=(jobs, 3))
    return float((np.concatenate([chance(x, error, apart, rng) for x in np.array_split(read, 30)]) >= 0.5).mean())


if __name__ == "__main__":
    r = np.random.default_rng(3)
    for a in (42, 55):
        for t in TRUTHS:
            true = chance(np.array([t], dtype=float), 0.0, a, r, 20000)[0]
            print(f"apart {a}, truly {t}: the exam's chance {true:.2f}. Bought: " + ", ".join(f"{n:,} sessions {bought(t, n, a, r):.2f}" for n in (600, 1200, 2400)), flush=True)

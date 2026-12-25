"""The planner's sums on paper (docs/research/runs/council/planner/read.py): checked against an exact recursion and against each other."""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council/planner/read.py"
spec = importlib.util.spec_from_file_location("planner_read", HERE)
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)


def test_the_best_plan_equals_the_exact_sum():
    payers = [(0.0, (-0.5, 0, 0, 0.25, 1.0, 2.0)), (-0.1, (0.5, 1.0, 0, 0))]
    ways = ((1.0, 0.6), (0.25, 0.137), (0.0, 0.0))

    @lru_cache(None)
    def worth(account, left):
        if left == 0:
            return 0.0
        return max(
            won + gain + sum(worth(round(max(0, account - price + b), 2), left - 1) for b in booked) / len(booked)
            for won, booked in payers for price, gain in ways if account >= price)

    chances = [(won, *R.in_steps(np.array(booked))) for won, booked in payers]
    assert abs(R.free_plan(chances, 1.0, 0.25, 0.6, 0.137, 7, 1.5) - worth(1.5, 7) / 7) < 1e-9


def test_one_way_to_play_is_the_old_sum():
    booked = np.random.default_rng(3).choice([0, 0, 0, -0.5, 0.4, 3.0], size=(20, 300))
    for price in (0.5, 0.95):
        old = np.mean([R.opened(list(x), price, 0.0, 5.0) for x in booked])
        opens, seconds = R.use(booked, price, 0.2, 5.0, "only open")
        assert abs(opens - old) < 1e-12 and seconds == 0


def test_a_second_file_only_takes_what_the_account_has():
    booked = np.zeros((1, 100))
    # a credit of 5 pays for five hands at 0.95 each, and the rest of 0.25 for one more at 0.2
    opens, seconds = R.use(booked, 0.95, 0.2, 5.0, "open first")
    assert (round(opens * 100), round(seconds * 100)) == (5, 1)
    opens, seconds = R.use(booked, 0.95, 0.2, 5.0, "only second")
    assert opens == 0 and round(seconds * 100) in (24, 25)      # 25 but for the rounding of the last one


def test_a_strike_that_books_something_itself_is_in_both_sums():
    payers = [(0.0, (-0.5, 0, 0, 0.25, 1.0, 2.0)), (-0.1, (0.5, 1.0, 0, 0))]
    ways = ((1.0, 0.6, 0.25), (0.25, 0.137, 0.25), (0.0, 0.0, 0.0))     # price, worth, and what it books on top

    @lru_cache(None)
    def worth(account, left):
        if left == 0:
            return 0.0
        return max(
            won + gain + sum(worth(round(max(0, account - price + b + more), 2), left - 1) for b in booked) / len(booked)
            for won, booked in payers for price, gain, more in ways if account >= price)

    chances = [(won, *R.in_steps(np.array(booked))) for won, booked in payers]
    assert abs(R.free_plan(chances, 1.0, 0.25, 0.6, 0.137, 7, 1.5, more=(0.25, 0.25)) - worth(1.5, 7) / 7) < 1e-9
    # between two steps the mean stays
    first, chance = R.shifted(*R.in_steps(np.array([0.0, 1.0])), 0.034)
    assert abs(sum((first + k) * 0.05 * x for k, x in enumerate(chance)) - 0.534) < 1e-12 and abs(sum(chance) - 1) < 1e-12
    # a hand that books its own price can be played for ever
    opens, seconds = R.use(np.zeros((1, 100)), 0.95, 0.25, 0.3, "open first", more=(0.0, 0.25))
    assert (opens, seconds) == (0, 1)

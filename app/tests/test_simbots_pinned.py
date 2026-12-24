"""The simulator's bots against the decisions their Rust copy repeats (engine/crates/arena/src/simbots.rs):
engine/crates/arena/tests/data/simbots_pinned.txt, written by tools/pin_simbots.py. The Rust side reads the same
file (engine/crates/arena/tests/simbots.rs), so neither copy can change alone."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import pin_simbots  # noqa: E402
import simulate as sim  # noqa: E402


def test_every_style_still_gives_its_pinned_answers():
    asked, wrong = pin_simbots.check(pin_simbots.PATH)
    assert not wrong, wrong[:10]
    assert set(asked) == set(sim.STYLES) | set(sim.HELD_OUT)
    assert min(asked.values()) >= 1000, asked


def test_the_one_known_difference_is_rounding_dust():
    """The audit's odd decision (1 of 10,583): a bot left with 200.00000000000003 chips facing a bet of 200 wants
    to raise and the simulator lets it raise by the dust, all in. The Rust copy plays whole chips and calls. The
    simulator keeps it, so that old runs replay to the same numbers."""
    dust = 200.00000000000003
    seats = [sim.Seat("maniac", stack=dust, name="maniac0", cards=("As", "Ks")),
             sim.Seat("app", bet=200.0, put_in=200.0, all_in=True)]
    h = sim.Hand(seats, 0, current=200.0, number=1)
    kind, to = sim.bot_decide(h, 0, None)
    assert (kind, to) == ("raise", dust)
    sim.act(h, 0, kind, to)
    assert h.log[-1][:2] == (0, "raise") and 0 < h.current - 200.0 < 1e-10

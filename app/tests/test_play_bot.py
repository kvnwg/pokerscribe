"""Playing against a bot yourself (tools/play_bot.py): your typed answers become the arena's
actions, wrong ones are asked again, and q stops with the hands so far counted."""
import itertools

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

from tools import play_bot  # noqa: E402
from tools.play_bot import You, describe, play, summary  # noqa: E402


def scripted(answers):
    said, asked = [], []
    it = iter(answers)

    def ask(prompt):
        asked.append(prompt)
        return next(it)

    return You(ask=ask, say=said.append), said, asked


def test_a_few_hands_against_a_bot():
    you, said, asked = scripted(itertools.cycle(["x", "r 5", "h", "c", "p", "c", "f"]))
    play("tag", 6, 200, 7, you)
    assert len(you.nets) == 6 and asked
    text = "\n".join(said)
    assert "Type f, c, r <to>, h, p, a or q." in text  # "x" isn't an answer: asked again
    assert "Raise to between 200 and 20,000" in text  # under the minimum raise: asked again
    assert "Hand 6" in text and "Total:" in text
    # chips only move between the two of you
    assert all(abs(n) <= 20000 for n in you.nets)


def test_q_stops_and_keeps_the_hands_played():
    you, said, _ = scripted(itertools.chain(["c"] * 6, ["q"]))
    play("call", 50, 200, 3, you)
    assert 0 < len(you.nets) < 50
    assert summary(you.nets).startswith(f"{len(you.nets)} hand")


def test_the_words_for_each_action():
    assert describe({"seat": 1, "action": "raise", "amount": 600, "added": 550}, 0) == "Bot raises to 600 (6 bb)"
    assert describe({"seat": 0, "action": "raise", "amount": 200, "added": 200}, 0, bet_before=False) == \
        "You bet 200 (2 bb)"
    assert describe({"seat": 1, "action": "call", "amount": None, "added": 250}, 0) == "Bot calls 250 (2.5 bb)"
    assert describe({"seat": 1, "action": "check", "amount": None, "added": 0}, 0) == "Bot checks"
    assert play_bot.summary([]) == "No hands finished."
    assert "+50.0" in summary([100.0, 0.0])

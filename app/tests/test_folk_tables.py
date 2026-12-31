"""The tables of engine/crates/folk (weak players made of single real people) from Python."""
import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")


class Folds:
    def act(self, view):
        return "check" if view.legal_actions().check else "fold"


def test_agents_share_the_seat_the_cards_and_the_people():
    twice = pe.folk_play(1317841, ["tag", "tag", Folds()], 3, hands=20)
    assert twice[0] == twice[1] != twice[2]
    # Somebody who always folds pays a small and a big blind a round: 1.5 big blinds in six hands.
    assert all(-30.0 < x < 0.0 for x in twice[2]), twice[2]
    assert pe.folk_play(1317841, ["tag"], 1, first=2, hands=20)[0] == twice[0][2:]


def test_sealed_seeds_and_strangers_are_refused():
    for seed in (1317861, 1317880, 5):
        with pytest.raises(ValueError):
            pe.folk_play(seed, ["tag"], 1)


def test_five_of_gut_sit_there_too():
    once = pe.folk_play(1322800, ["tag", Folds()], 3, hands=20, gut=True)
    assert once[0] != once[1] and all(-30.0 < x < 0.0 for x in once[1]), once
    assert pe.folk_play(1322800, ["tag"], 1, first=2, hands=20, gut=True)[0] == once[0][2:]

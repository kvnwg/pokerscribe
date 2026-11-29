"""Telling players apart from read to read (app/poker/players.py) and keeping what was learned
about each one between sessions (app/poker/profiles.py, players.json)."""
import json

import pytest

from app.poker import profiles as profiles_mod
from app.poker.players import Roster, close_names, name_key
from app.poker.profiles import Profiles
from app.state.model import Player
from app.tests.test_profiles import _play, chips, key, table

SEATS = {1: (100.0, 300.0), 2: (400.0, 50.0), 3: (700.0, 300.0)}


def read(roster: Roster, names: dict) -> dict:
    """One read: {seat: name} ("" = no name read). Returns {seat: key}."""
    players = [Player(seat=0, is_hero=True, name="Me", anchor=(400.0, 560.0))]
    for s, n in names.items():
        players.append(Player(seat=s, name=n, anchor=SEATS[s]))
    roster.identify(players)
    return {p.seat: p.ident for p in players[1:]}


def test_what_is_a_name():
    assert name_key("GEORGE.") == "name:george" and name_key("  j0hn_5 ") == "name:j0hn5"
    for not_a_name in ("", "7", "1,250", "Call", "Call 40", "Sitting Out", "All-in", "FOLD", "x"):
        assert name_key(not_a_name) is None, not_a_name


def test_misreads_of_one_name():
    assert close_names("J0hnny_5", "Johnny_S") and close_names("Barney", "Bamey")  # 0/O, 5/S, rn/m
    assert close_names("Christoph...", "Christopher") and close_names("Patricia", "Patrcia")
    assert not close_names("Bot12", "Bot13")  # other numbers: another player
    assert not close_names("Ann", "Amy") and not close_names("Ja...", "Jamal")  # too short to tell


def test_one_player_from_read_to_read():
    r = Roster()
    first = read(r, {1: "Marlow", 2: "Quinn", 3: "Rhea"})
    assert first == {1: "name:marlow", 2: "name:quinn", 3: "name:rhea"}
    # the plate shows a move instead of the name, the text reader slips: still the same players
    assert read(r, {1: "Call", 2: "Qu1nn", 3: ""}) == first
    # Quinn moves to the empty seat 3 after Rhea leaves; seat 2 empty
    assert read(r, {1: "Marlow", 3: "Quinn"}) == {1: "name:marlow", 3: "name:quinn"}
    assert r.people["name:quinn"].name == "Quinn"  # the spelling read most often is shown


def test_someone_new_in_a_seat_is_a_new_player():
    r = Roster()
    read(r, {2: "Quinn"})
    assert read(r, {2: "Dorian"}) == {2: "name:dorian"}
    assert read(r, {2: ""}) == {2: "name:dorian"}  # no name: the one who sits there now
    assert r.people["name:quinn"].seat is None


def test_a_near_spelling_elsewhere_is_someone_else():
    """A one-letter-off name counts only at the seat the player sits in: across the table it
    is more likely another player."""
    r = Roster()
    read(r, {1: "George", 2: "Quinn"})
    assert read(r, {1: "George", 2: "Quinn", 3: "Georgie"})[3] == "name:georgie"
    assert read(r, {1: "Ge0rge", 2: "Quinn", 3: "Georgie"})[1] == "name:george"


def test_a_seat_player_takes_their_name_and_what_was_learned():
    prof = Profiles()
    nameless = table(names=False)
    for hand in (1, 2):
        prof.update(nameless, chips({"John": 1, "Mike": 2, "George": 6}), hand)
    seat_key = prof.key_for(nameless.players[4])
    assert seat_key.startswith("seat:") and prof.stats_for(seat_key).hands == 2
    prof.update(table(), chips({"John": 1, "Mike": 2, "George": 6}), 3)
    assert prof.stats_for("name:george").hands == 3 and prof.stats_for("name:george").pfr == 3
    assert prof.stats_for(seat_key).hands == 3  # the old key leads to the same player


def test_profiles_are_kept_between_sessions(tmp_path):
    store = tmp_path / "players.json"
    prof = Profiles(store)
    for hand in range(1, 7):
        _play(prof, hand, "George", "raise")
    prof.update(table(), chips({"John": 1, "Mike": 2}), 7)  # hand 6 ends: saved
    saved = json.loads(store.read_text())["players"]
    assert saved["name:george"]["hands"] == 6 and saved["name:george"]["pfr"] == 6
    assert saved["name:george"]["names"] == {"George": max(saved["name:george"]["names"].values())}
    assert all(k.startswith("name:") for k in saved)  # seats mean nothing at another table
    again = Profiles(store)  # the app starts again
    assert again.known() == len(saved) and again.stats_for(key(again, "George")).hands == 6
    again.reset()  # watching starts again: named players are kept
    assert again.stats_for(key(again, "George")).hands == 6
    again.forget()
    assert again.known() == 0 and not store.exists()


def test_the_file_keeps_the_most_recently_seen(tmp_path, monkeypatch):
    store = tmp_path / "players.json"
    rows = {f"name:p{i}": {"hands": 1, "vpip": 0, "pfr": 0, "post_aggr": 0, "post_calls": 0, "faced_bets": 0,
                           "folds_to_bet": 0, "names": {f"P{i}": 3}, "last": f"2026-01-{i + 1:02d}"} for i in range(5)}
    store.write_text(json.dumps({"version": 1, "players": rows}))
    monkeypatch.setattr(profiles_mod, "MAX_SAVED", 4)
    prof = Profiles(store)
    _play(prof, 1, "George", "call")
    prof.update(table(), chips({"John": 1, "Mike": 2}), 2)
    kept = json.loads(store.read_text())["players"]
    assert len(kept) == 4 and "name:george" in kept and "name:p0" not in kept and "name:p1" not in kept


def test_an_unreadable_file_is_kept_aside_not_written_over(tmp_path):
    store = tmp_path / "players.json"
    store.write_text("{not json")
    prof = Profiles(store)
    assert prof.known() == 0 and (tmp_path / "players.unreadable.json").read_text() == "{not json"


@pytest.mark.parametrize("names", [False, True])
def test_names_stay_off_the_text_for_an_ai(names):
    from app.state.privacy import check_outgoing_text
    from app.state.text_format import render_text

    prof = Profiles()
    st = table(names=names)
    prof.update(st, chips({"John": 1, "Mike": 2}), 1)
    assert all(p.ident for p in st.opponents)
    text = render_text(st)
    assert "name:" not in text and "seat:" not in text and check_outgoing_text(text) == []


def test_remembering_turned_on_later_adds_to_the_file(tmp_path):
    store = tmp_path / "players.json"
    before = Profiles(store)
    for hand in range(1, 4):
        _play(before, hand, "George", "call")
    before.update(table(), chips({"John": 1, "Mike": 2}), 4)
    prof = Profiles()  # "Remember players" off this session
    for hand in range(1, 3):
        _play(prof, hand, "George", "raise")
    prof.keep_in(store)  # turned on: the file's 3 hands and these 2 are one player
    assert prof.stats_for(key(prof, "George")).hands == 5  # hand 2, still being played, counts too
    prof.update(table(), chips({"John": 1, "Mike": 2}), 3)
    assert json.loads(store.read_text())["players"]["name:george"]["hands"] == 5

"""tools/waiting.py: nothing that is parked may be forgotten once what it waited for has come true."""
import copy
import datetime
import json

import pytest

from tools import waiting

DAY = datetime.date(2026, 12, 25)
SMALL = {
    "events": {"base": {"what": "the new file passed", "happened": None}, "exam": {"what": "the exam works", "happened": "2026-12-24"}},
    "items": [
        {"name": "search", "worth": "big", "what": "think ahead", "figure": "+4.8", "where": "a page", "state": "waiting", "waits_for": ["base", "exam"]},
        {"name": "tidy", "worth": "small", "what": "tidy up", "figure": "none", "where": "a page", "state": "waiting", "waits_for": ["exam"]},
        {"name": "ladder", "worth": "middle", "what": "a side bet", "figure": "none", "where": "a page", "state": "waiting", "waits_for": [], "look_again": "2026-12-25"},
        {"name": "council", "worth": "big", "what": "read players", "figure": "+15", "where": "a page", "state": "running", "waits_for": ["exam"], "who": "a helper"},
    ],
}


def small():
    return copy.deepcopy(SMALL)


def test_the_list_in_the_repo_is_whole_and_nothing_ready_lies_idle():
    """Whoever marks an event has to say in the same change what becomes of everything that it frees."""
    data = waiting.load()
    assert waiting.faults(data) == []
    assert [item["name"] for item in waiting.ready(data)] == []


def test_an_item_rings_when_the_last_thing_it_waited_for_comes_true():
    data = small()
    assert [item["name"] for item in waiting.ready(data)] == ["tidy"]
    assert [item["name"] for item in waiting.happened(data, "base", DAY)] == ["search"]
    assert data["events"]["base"]["happened"] == "2026-12-25"
    assert [item["name"] for item in waiting.ready(data)] == ["search", "tidy"]       # the biggest first
    assert "READY, AND NOBODY IS ON IT\n- [big] search" in waiting.page(data, DAY, short=True)
    assert waiting.happened(data, "exam", DAY) == [] and data["events"]["exam"]["happened"] == "2026-12-24"


def test_somebody_on_it_or_a_later_day_is_quiet():
    data = small()
    assert [item["name"] for item in waiting.due(data, DAY)] == ["ladder"]
    assert waiting.due(data, DAY - datetime.timedelta(days=1)) == []
    data["items"] = [item for item in data["items"] if item["name"] in ("council", "search")]
    assert waiting.page(data, DAY, short=True) == ""
    assert "council" in waiting.page(data, DAY) and "Waits for: the new file passed" in waiting.page(data, DAY)


@pytest.mark.parametrize("change, fault", [
    ({"waits_for": [], "state": "waiting"}, "nothing will ever wake it"),
    ({"waits_for": ["nobody knows"]}, "isn't in the list"),
    ({"state": "running"}, "by whom"),
    ({"state": "later"}, "state later"),
    ({"figure": ""}, "no figure"),
])
def test_an_item_that_nothing_can_wake_is_a_fault(change, fault):
    data = small()
    data["items"][0].update(change)
    assert any(fault in text for text in waiting.faults(data))


def test_the_program_writes_the_day_down(tmp_path, monkeypatch, capsys):
    path = tmp_path / "waiting.json"
    path.write_text(json.dumps(small()), encoding="utf-8")
    monkeypatch.setattr(waiting, "LIST", str(path))
    monkeypatch.setattr(waiting.load, "__defaults__", (str(path),))
    assert waiting.main(["--short"]) == 1                                              # "tidy" is ready
    assert waiting.main(["happened", "base"]) == 0
    assert "search" in capsys.readouterr().out
    assert waiting.load()["events"]["base"]["happened"] == datetime.date.today().isoformat()
    with pytest.raises(SystemExit):
        waiting.main(["happened", "no such thing"])

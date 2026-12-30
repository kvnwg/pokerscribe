"""The kit of docs/research/runs/small_parts: who plays what, the bots' names, and the rule on made-up rows."""
import importlib.util
import json
import os
import random

import pytest

RUNS = os.path.join(os.path.dirname(__file__), "..", "..", "docs", "research", "runs")


@pytest.fixture
def small(tmp_path, monkeypatch):
    monkeypatch.setenv("W", str(tmp_path / "w"))
    monkeypatch.setenv("FORMS", "lent-rise-0.02+trim-rise-0.02")
    monkeypatch.delenv("PRACTICE", raising=False)
    spec = importlib.util.spec_from_file_location("small_parts", os.path.join(RUNS, "small_parts", "small.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def test_without_the_parts_it_is_the_exams_bot_to_the_letter(small):
    exam = small.EXAM
    for form, words in zip(small.forms(), (exam["words"], exam["words B"])):
        name = small.bot(small.forms()[form])
        assert name.startswith("both:council:") and f"&{exam['council']}&{words}|over:{exam['searchers']['D']['search']}@patched:" in name
        assert small.bot(small.forms()[form], guess=True) == name.replace("both:", "both:hands=posterior@river:", 1)
        assert small.bot(small.forms()[form], lost=True) == name.replace("&known=0.01@", "&known=0.01&unless=lost@")
        assert "&kinds=GR&" in small.bot(small.forms()[form], "learned")


@pytest.mark.parametrize("n", [1, 5, 9, 18])
def test_every_session_is_played_once_and_by_somebody_who_has_the_file(small, n):
    seen = {}
    for k, (work, _) in enumerate(small.shares(n), 1):
        for name, first, count in work:
            table = name.split(".")[-1]
            assert table not in small.HOSTS or k in {(h - 1) % n + 1 for h in small.HOSTS[table]}
            seen.setdefault(name, []).extend(range(first, first + count))
    assert {name: sorted(x) for name, x in seen.items()} == {name: list(range(p["sessions"])) for name, p in small.parts().items()}
    cards = [p["cards"] for p in small.parts().values() if p["form"] == "lent-rise-0.02"]
    assert len(set(cards)) == len(cards) and min(cards) >= 1321061 and max(cards) <= 1321090


def made_up(small, to, gain, loss=0.0, less=5.0, other=0):
    dice = random.Random(1)
    for name, p in small.parts().items():
        lines = []
        for n in range(p["sessions"]):
            x = dice.gauss(0, 0.3)
            if p["count"] == "river":
                row = {"number": n, "hands": 300, "failed": 0, "seconds": 1, "ways": ["council+guess", "council+posterior"], "rivers": [{"values": [0, 300 * (x + gain)], "open": 1, "asked": 2}]}
            else:
                worth = {"strong": [x - loss], "bot": [x + gain], "moves": [0.0], "sixty": [20 + x, 20 + x - less]}[p["count"]]
                row = {"number": n, "hands": p["hands"], "seconds": 1, "arms": [{"streets": [0, 0, 0, w * p["hands"]], "decisions": 9, "forks": other, "odd": 0} for w in worth]}
            lines.append(json.dumps(row))
        with open(os.path.join(to, f"{name}.0-{p['sessions']}.jsonl"), "w") as f:
            f.write("\n".join(lines) + "\n")


@pytest.mark.parametrize("gain, loss, less, says", [
    (0.24, 0.0, 5.0, ("THE GUESS GOES IN", "THE MEND GOES IN")),
    (0.0, 0.0, 0.0, ("THE GUESS STAYS OUT", "THE MEND STAYS OUT")),
    (0.24, 0.2, -5.0, ("THE GUESS STAYS OUT", "THE MEND STAYS OUT")),
])
def test_the_rule(small, tmp_path, capsys, gain, loss, less, says):
    made_up(small, tmp_path, gain, loss, less)
    small.read([str(tmp_path)])
    out = capsys.readouterr().out
    assert out.count(f"**{says[0]}.**") == 2 and out.count(f"**{says[1]}.**") == 1


def test_nothing_is_read_before_it_is_whole(small, tmp_path, capsys):
    made_up(small, tmp_path, 0.24)
    path = tmp_path / "strong.trim-rise-0.02.small.0-100.jsonl"
    path.write_text("\n".join(path.read_text().splitlines()[1:]) + "\n")
    with pytest.raises(SystemExit, match="Not whole, so nothing is read: strong.trim-rise-0.02.small lacks 1"):
        small.read([str(tmp_path)])
    assert "±" not in capsys.readouterr().out
    assert not small.whole([str(tmp_path)])

"""The readers of "both together" (docs/research/runs/search_next/both): their rules on made-up runs."""
import importlib.util
import json
import math
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[2] / "docs/research/runs/search_next"


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("/", "_"), HERE / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def printed(t, k, arms, illegal=0):
    """What `exam play` prints for these sessions, each a list of what the arms won."""
    pairs = [(a, b) for a in range(len(arms[0])) for b in range(a + 1, len(arms[0]))]
    sums = lambda a, b: [sum(x[a] - x[b] for x in arms), sum((x[a] - x[b]) ** 2 for x in arms)]
    return {"table": t, "base": "M1", "first": 100 * k, "sessions": len(arms), "illegal": [0] * (len(arms[0]) - 1) + [illegal],
            "seconds": 1.0, "minus": [{"a": a, "b": b, "sums": sums(a, b)} for a, b in pairs]}


def test_both_together_passes_only_if_neither_alone_is_better(tmp_path, capsys):
    read = load("both/read")
    tables = (*read.WEAK, "strangers")
    wobble = (-3.0, -1.0, 1.0, 3.0) * 25

    def played(extra, illegal=0):
        """The council wins 6 more than the file at a weak kind, the river 2 everywhere; `extra` more than their sum is what both win."""
        council = lambda t: 0.0 if t == "strangers" else 6.0
        return [printed(t, k, [[0.0, council(t) + 2 * w, 2.0 + w, council(t) + 2.0 + extra + 3.5 * w] for w in wobble], illegal)
                for t in tables for k in range(4)]
    rivers = read.match.pool([printed(t, 0, [[0.0, 2.0 + w / 4, 2.0] for w in wobble]) for t in tables], read.RIVER_ARMS)
    pooled = lambda *a: read.match.pool(played(*a), read.ARMS)
    m, s = read.together(pooled(1.5)["formula"])  # (both - council) - (river - file) = 1.5 + w / 2
    assert m == pytest.approx(1.5) and s == pytest.approx(math.sqrt(5.0) / 2 / math.sqrt(399))
    m, s = read.over_council(pooled(1.5), rivers, "formula")
    assert m == pytest.approx(3.5) and s == pytest.approx(math.hypot(math.sqrt(5.0) / 2 / math.sqrt(399), math.sqrt(5.0) / 4 / math.sqrt(99)))
    say = lambda *a: read.verdict(pooled(*a), rivers)
    assert say(0.0).startswith("both together it is") and say(-1.0).startswith("both together it is")  # 1 more than the council alone
    assert "against the council alone" in say(-3.0) and "the river alone" not in say(-3.0)
    assert "among strangers" in say(-2.0) and "against" not in say(-2.0)  # nothing more than the council alone, but no loss
    assert "against the river alone" in say(-7.0)
    assert say(0.0, 1).startswith("an illegal move")
    here, there = tmp_path / "here.jsonl", tmp_path / "there.jsonl"
    here.write_text("\n".join(json.dumps(x) for x in played(0.0)))
    there.write_text("\n".join(json.dumps(printed(t, 0, [[0.0, 2.0 + w / 4, 2.0] for w in wobble])) for t in (*tables, "stations")))
    read.main([str(here), "--river", str(there)])
    assert "both together it is" in capsys.readouterr().out


def test_both_on_the_outside_file_must_win_at_the_strong_tables_and_not_among_copies_alone(tmp_path, capsys):
    read = load("both/outside/read")
    wobble = (-3.0, -1.0, 1.0, 3.0) * 25
    council = lambda t: 0.0 if t in read.STRONG else 6.0
    path = tmp_path / "lines.jsonl"

    def saved(lines):
        path.write_text("\n".join(json.dumps(x) for x in lines))
        return [str(path)]

    def rivers(gain):
        """The river match's lines have two arms and no base."""
        lines = [printed(t, 0, [[0.0, gain(t) + w / 4] for w in wobble]) for t in read.TABLES]
        return [{k: v for k, v in x.items() if k != "base"} for x in lines]

    def played(extra, illegal=0):
        return [printed(t, k, [[0.0, council(t) + 2 * w, 2.0 + w, council(t) + 2.0 + extra(t) + 3.5 * w] for w in wobble], illegal)
                for t in read.TABLES for k in range(4)]

    def say(extra, gain=lambda t: 2.0, illegal=0):
        mine = read.pool(saved(played(extra, illegal)), read.both.ARMS)
        return read.verdict(mine, read.pool(saved(rivers(gain)), ("file", "river")))

    assert say(lambda t: 0.0).startswith("both together it is")
    # The river wins nothing among files that aren't copies: its win among copies carries the average, and isn't enough.
    among_copies = lambda t: {"ours": 0.0, "copies": 4.0}.get(t, 2.0)
    assert say(lambda t: 0.0, among_copies) == "not shown: it isn't ahead of the council among files that aren't copies"
    assert "clearly ahead" in say(lambda t: -1.9 if t in read.STRONG else 0.0)
    assert "learned, against the council alone" in say(lambda t: -3.0 if t == "learned" else 0.0)
    assert say(lambda t: 0.0, illegal=1).startswith("an illegal move")
    # Both minus the council is 3 + 1.5 w here and the river 2 + w, so the luck of the cards is all in the river's figure.
    mine, there = read.pool(saved(played(lambda t: 1.0)), read.both.ARMS), rivers(lambda t: {"ours": 1.0}.get(t, 3.0))
    other = read.pool(saved(there), ("file", "river"))
    luck, long = 5.0 / 399, 5.0 / 16 / 99  # the squared errors of w here, and of the river match
    share = 1.5 * luck / (luck + long)
    error = math.sqrt(1.5**2 * luck - share * 1.5 * luck)
    assert read.over_council(mine, other, "ours") == pytest.approx((3.0 - share, error, share))
    assert read.strong(mine, other) == pytest.approx((3.0, error / math.sqrt(2)))
    assert error < min(1.5 * math.sqrt(luck), math.hypot(0.5 * math.sqrt(luck), math.sqrt(long)))  # better than none of it and than all of it
    there = tmp_path / "there.jsonl"
    there.write_text("\n".join(json.dumps(x) for x in rivers(lambda t: 2.0)))
    with pytest.raises(SystemExit, match="amateur .400 of 600."):
        read.main([*saved(played(lambda t: 0.0)), "--river", str(there)])
    read.HERE, read.THERE = dict.fromkeys(read.TABLES, 400), dict.fromkeys(read.TABLES, 100)
    read.main([*saved(played(lambda t: 0.0)), "--river", str(there)])
    assert "both together it is" in capsys.readouterr().out
    with pytest.raises(SystemExit, match="ours .0 of 400."):
        read.main([*saved([x for x in played(lambda t: 0.0) if x["table"] != "ours"]), "--river", str(there)])

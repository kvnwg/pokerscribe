"""The one reading of the sealed people (tools/council/sealed.py): complete or nothing, and its bar."""
import json
import math

import pytest

from tools.council import sealed as S

V = {"today": "council:F&pays=0.06", "chosen": "council:F&pays=0.15&kinds=GTDRP", "plain": "F", "other": "council:F&pays=0.15"}


def write(folder, more=5.0, error=6.0, change=None, blocks=None):
    for first in range(0, S.TABLES, S.BLOCK) if blocks is None else blocks:
        rows = []
        for i, (key, name) in enumerate(S.names(V)):
            r = {"agent": name, "seed": S.SEED, "sessions": S.BLOCK, "hands": S.HANDS, "illegal": 0,
                 "bb_per_100": 30.0 + (more if key == "chosen" else 0), "error": 9.0}
            if i:
                r |= {"more_than_the_first": more if key == "chosen" else -10.0, "error_of_that": error}
            rows.append(r)
        if change:
            change(first, rows)
        (folder / f"sealed-{first:04}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))


def test_the_commands_cover_every_table_once_and_open_the_seal_with_the_reason():
    got = S.commands(V, "./folk", "out")
    assert len(got) * S.BLOCK == S.TABLES == 1000
    assert [int(c[c.index("--first") + 1]) for c in got] == list(range(0, 1000, 100))
    for c in got:
        assert c[c.index("--agent") + 1].split(",") == [V["today"], V["chosen"], V["plain"], V["other"]]
        assert c[c.index("--seed") + 1] == "1317861" and "PLAN.md" in c[c.index("--open-sealed") + 1]
    assert len({c[-1] for c in got}) == 10


def test_the_bar_is_two_and_a_half_errors(tmp_path):
    error = 6.0 / math.sqrt(10)
    for more, passes in ((2.51 * error, True), (2.49 * error, False), (-9.0, False)):
        write(tmp_path, more=more)
        r = S.read(V, tmp_path)
        assert r["passes"] is passes and r["chosen"]["over_today"] == pytest.approx((more, error))
        assert S.page(r).startswith("**It passes:**" if passes else "**It does not pass:**")


def test_nothing_is_read_before_every_table_is_there(tmp_path, capsys):
    write(tmp_path, blocks=range(0, 900, 100))
    with pytest.raises(S.NotYet, match="1 of 10 blocks"):
        S.read(V, tmp_path)
    (tmp_path / "sealed-0900.jsonl").write_text("")
    versions = tmp_path / "v.json"
    versions.write_text(json.dumps(V))
    assert S.main(["read", str(versions), str(tmp_path)]) == 1
    assert "+" not in capsys.readouterr().out, "no figure slips out"


@pytest.mark.parametrize("change", [
    lambda first, rows: rows[1].update(illegal=1),
    lambda first, rows: rows[0].update(seed=1_317_844),
    lambda first, rows: rows[2].update(sessions=99),
    lambda first, rows: rows.reverse(),
    lambda first, rows: rows.pop(),
])
def test_rows_of_another_run_are_refused(tmp_path, change):
    write(tmp_path, change=lambda first, rows: change(first, rows) if first == 300 else None)
    with pytest.raises(S.NotYet, match="sealed-0300"):
        S.read(V, tmp_path)


def test_every_version_has_a_name_of_its_own():
    with pytest.raises(S.NotYet, match="chosen"):
        S.names({"today": "a", "plain": "b"})
    with pytest.raises(S.NotYet, match="same name"):
        S.names({"today": "a", "chosen": "a", "plain": "b"})
    assert [k for k, _ in S.names({"today": "a", "chosen": "c", "plain": "b", "other": None})] == ["today", "chosen", "plain"]

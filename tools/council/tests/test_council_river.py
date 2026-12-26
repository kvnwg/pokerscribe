"""The reader of `docs/research/runs/council_river`, on rows made by hand."""
import gzip
import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parents[3] / "docs/research/runs/council_river"
spec = importlib.util.spec_from_file_location("council_river_read", HERE / "read.py")
R = importlib.util.module_from_spec(spec)
spec.loader.exec_module(R)

WAYS = ["file", "guess", "truth", "equal", "council", "council+guess", "council+truth", "truth-open", "council+equal", "equal-open"]


def session(number, truth, won, top, failed=0):
    """Two rivers in 300 hands; the gains in bb/100, all on the second."""
    chips = lambda x: x * 300  # 1 bb/100 over 300 hands is 3 bb, 300 chips
    values = dict.fromkeys(WAYS, 0.0) | {"truth": chips(truth), "equal-open": chips(won), "council+equal": chips(top)}
    river = lambda deal, v: {"deal": number * 300 + deal, "values": v, "asked": 4, "open": 2, "apart": [0.5, 0.25], "silent": 0}
    return {"number": number, "hands": 300, "failed": failed, "ways": WAYS, "rivers": [river(10, [0.0] * len(WAYS)), river(250, [values[w] for w in WAYS])]}


def write(folder, table, sessions, packed=False):
    text = "".join(json.dumps(s) + "\n" for s in sessions)
    if packed:
        with gzip.open(folder / f"{table}.jsonl.gz", "wt") as f:
            f.write(text)
    else:
        (folder / f"{table}.jsonl").write_text(text)


def play(folder, won=2.0, top=1.5, learned=None, failed=0):
    wobble = [-0.1, 0.1, -0.1, 0.1]
    for i, kind in enumerate(R.KINDS):
        gain = top if kind != "learned" or learned is None else learned
        write(folder, kind, [session(n, 3.0, won + w, gain + w, failed) for n, w in enumerate(wobble)], packed=i == 1)


def test_figures_are_big_blinds_per_hundred_hands(tmp_path):
    play(tmp_path)
    rows = R.rows(tmp_path, "amateur")
    assert R.worth(rows, "truth", "guess") == pytest.approx([3.0] * 4)
    assert R.mean(R.worth(rows, "equal-open", "guess")) == pytest.approx((2.0, 0.2 / 12 ** 0.5))
    late = R.worth(rows, "truth", "guess", lambda x, s: x["deal"] - s["number"] * s["hands"] < 100)
    assert late == pytest.approx([0.0] * 4)


@pytest.mark.parametrize("changed, says", [
    ({}, "**Passes.**"),
    ({"won": 0.9}, "**Does not pass.**"),                 # less than a third of 3
    ({"top": 0.05}, "**Does not pass.**"),                # nothing on top of the council
    ({"learned": -1.0}, "**Does not pass.**"),            # behind at one table
    ({"failed": 1}, "Nothing is concluded"),
])
def test_the_rule(tmp_path, capsys, changed, says):
    play(tmp_path, **changed)
    R.rule(tmp_path, "equal")
    assert says in capsys.readouterr().out


def test_a_missing_table_or_a_session_twice_stops_it(tmp_path):
    play(tmp_path)
    write(tmp_path, "formula", [session(1, 1, 1, 1)] * 2)
    with pytest.raises(SystemExit, match="twice"):
        R.rule(tmp_path, "equal")
    (tmp_path / "formula.jsonl").unlink()
    with pytest.raises(SystemExit, match="not all three"):
        R.rule(tmp_path, "equal")


def test_the_other_pages_print(tmp_path, capsys):
    play(tmp_path)
    write(tmp_path, "same", [session(n, 0.1 * n, 0, 0) for n in range(3)])
    R.mixes(tmp_path)
    R.when(tmp_path, "equal")
    out = capsys.readouterr().out
    assert out.count("| same |") == 2 + 3 and "| formula | 200 to 300 | 4 | 0.50 | +2.00" in out


def test_the_old_rows_beside_the_new(tmp_path, capsys):
    play(tmp_path)
    old = [session(n, 3.0, 0, 0) for n in range(5)]
    old[2]["rivers"][1]["values"][2] += 0.5
    write(tmp_path, "old", old, packed=True)
    R.check(tmp_path, tmp_path / "old.jsonl.gz")
    out = capsys.readouterr().out
    assert "8 rivers in both, 0 in one only" in out and "truth: the same (within 0.001 chips) at 7, the largest difference 0.5000 chips, the mean -0.0625" in out


def under(folder, **gains):
    """The three tables with forms of search under the council; `gains`: by form, more than the council alone at each table, in bb/100."""
    ways = ["file", "council", "guess", "known", "raises", *R.FORMS]
    for i, kind in enumerate(R.KINDS):
        sessions = []
        for n, wobble in enumerate([-0.1, 0.1, -0.1, 0.1]):
            values = [300 * (gains[w.replace("+", "_")][i] + wobble) if w.replace("+", "_") in gains else 0.0 for w in ways]
            river = lambda deal, v: {"deal": 300 * n + deal, "values": v, "asked": 4, "open": 2}
            sessions.append({"number": n, "hands": 300, "failed": 0, "ways": ways, "rivers": [river(1, [0.0] * len(ways)), river(2, values)]})
        write(folder, kind, sessions)


@pytest.mark.parametrize("gains, best", [
    ({}, None),
    ({"council_known": [1.0, 1.0, 1.0]}, "council+known"),
    ({"council_known": [3.0, -1.0, 1.0]}, None),                                                          # behind at one table
    ({"council_known": [1.0, 1.0, 1.0], "council_rest_known": [1.5, 1.5, 1.5]}, "council+rest+known"),
    ({"council_known": [1.0, 1.0, 1.0], "council_rest_guess": [1.0, 1.0, 1.0]}, "council+rest+guess"),    # as good and simpler
    ({"council_guess": [-1.0, -1.0, -1.0], "council_raises": [0.5, 0.5, 0.5]}, "council+raises"),
])
def test_the_form_of_search_under_the_council(tmp_path, capsys, gains, best):
    under(tmp_path, **gains)
    assert R.under(tmp_path) == best
    said = capsys.readouterr().out
    assert ("None is good enough" in said) == (best is None)


def test_one_table_alone_chooses_nothing(tmp_path, capsys):
    under(tmp_path, council_known=[1.0, 1.0, 1.0])
    for kind in ("formula", "learned"):
        (tmp_path / f"{kind}.jsonl").unlink()
    assert R.under(tmp_path) is None and "| `known` | +1.00 ± " in capsys.readouterr().out


def test_shares_of_a_table_are_one_table(tmp_path):
    play(tmp_path)
    whole = R.rows(tmp_path, "amateur")
    for n, one in enumerate(whole):
        with gzip.open(tmp_path / f"learned-{n}0.jsonl.gz", "wt") as f:
            f.write(json.dumps(one) + "\n")
    (tmp_path / "learned.jsonl").unlink()
    assert R.rows(tmp_path, "learned") == whole
    for changed, says in ({"seconds": 9.0}, None), ({"rivers": []}, "twice, and not the same"):
        with gzip.open(tmp_path / "learned-99.jsonl.gz", "wt") as f:       # another machine's share, one session on top of the others'
            f.write(json.dumps({**whole[2], **changed}) + "\n")
        if says is None:
            assert len(R.rows(tmp_path, "learned")) == len(whole)
        else:
            with pytest.raises(SystemExit, match=says):
                R.rows(tmp_path, "learned")


def test_the_helper_and_its_known_rows():
    subprocess.run(["bash", "-n", str(HERE / "helper.sh")], check=True)
    helper, page = (HERE / "helper.sh").read_text(), (HERE / "README.md").read_text()
    assert "FORMS='known:known=0.01,raises:known=0.01&only=raises'" in helper and "FORMS='known:known=0.01,raises:known=0.01&only=raises'" in page
    for kind in R.KINDS:
        one = json.loads((HERE / "known" / f"under-{kind}.jsonl").read_text())
        assert one["number"] == 990 and one["failed"] == 0 and one["ways"][5:] == list(R.FORMS)[:1] + ["council+rest+guess", "council+known", "council+rest+known", "council+raises", "council+rest+raises"]

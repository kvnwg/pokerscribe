"""The arithmetic of docs/research/runs/council/big_bets/: do real people call big bets as often as our models think? On hands that nobody played."""

import importlib.util
from pathlib import Path

import numpy as np
import pytest

FOLDER = Path(__file__).resolve().parents[3] / "docs" / "research" / "runs" / "council" / "big_bets"


def load(name):
    spec = importlib.util.spec_from_file_location(f"big_bets_{name}", FOLDER / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


pull, read = load("pull"), load("read")

HAND = """
variant = 'NT'
antes = [0, 0, 0, 0, 0, 0]
blinds_or_straddles = [0.50, 1, 0, 0, 0, 0]
starting_stacks = [100, 98.50, 200, 41.27, 100, 100]
actions = ['d dh p1 ????', 'p3 cbr 3', 'p4 f', 'p5 f', 'p6 f', 'p1 f', 'p2 cc', 'd db 2c7dJh', 'p2 cc', 'p3 cbr 13', 'p2 cc', 'd db 9s', 'p2 cc', 'p3 cc', 'd db 9h', 'p2 cc', 'p3 cc', 'p3 sm AsAd', 'p2 sm']
time = 01:00:05
day = 2
month = 7
hand = 7
table = 'A'
players = ['a', 'b', 'c', 'd', 'e', 'f']
winnings = [0, 0, 31.50, 0, 0, 0]
"""


def test_a_recorded_hand_becomes_one_line_without_names():
    why, line = pull.line_of(HAND, "PS 100 ")
    assert why == ""
    table, time, hand, people, stacks, small, shown, board, won, moves = line.split("|")
    assert (time, stacks, small) == (f"{86400 + 3605:08d}", "10000 9850 20000 4127 10000 10000", "50")
    assert (shown, board, won) == ("-- -- AsAd -- -- --", "2c7dJh9s9h", "0 0 3150 0 0 0")
    assert moves == "2:r:300 3:f 4:f 5:f 0:f 1:c 1:c 2:r:1300 1:c 1:c 2:c 1:c 2:c"
    assert len(set(people.split())) == 6 and all(len(x) == 16 for x in (table, hand, *people.split()))
    # The same name at another site is another table.
    assert pull.line_of(HAND, "FTP 100 ")[1].split("|")[0] != table


@pytest.mark.parametrize("old, new, why", [
    ("[0, 0, 0, 0, 0, 0]", "[1, 1, 1, 1, 1, 1]", "other blinds"),
    ("[0.50, 1, 0, 0, 0, 0]", "[0.50, 1, 0, 1, 0, 0]", "other blinds"),
    ("[0.50, 1, 0, 0, 0, 0]", "[0.50, 1, 0, 0, 0]", "not six players"),
    ("'NT'", "'FT'", "another game"),
    ("table = 'A'\n", "", "without names, table or time"),
    ("'d db 9s'", "'d db ??'", "not readable"),
])
def test_other_games_are_left_out(old, new, why):
    assert pull.line_of(HAND.replace(old, new), "PS 100 ") == (why, "")


def test_the_ipn_folders_stay_shut():
    name = "data/handhq/{}-2009-07-01_2009-07-23_{}NLH_OBFU/1/x.phhs"
    names = [name.format(*x) for x in (("PS", 100), ("IPN", 100), ("PS", 50), ("ONG", 1000), ("FTP", 2000))]
    assert pull.files_of(names) == [names[3], names[0]]


def cases(n, street=1, size=2.0, did=2, people=1000, seed=1):
    """`n` decisions against a bet, each at a table of its own."""
    rows, luck = np.zeros(n, read.FACED), np.random.default_rng(seed)
    rows["line"], rows["table"], rows["person"] = np.arange(n), np.arange(n), luck.integers(0, people, n)
    rows["street"], rows["size"], rows["did"], rows["live"] = street, size, did, 2
    return rows


def test_the_error_grows_when_cases_go_together():
    rows, yes = cases(1000), np.random.default_rng(2).integers(0, 2, 1000).astype(float)
    alone = read.share(yes, rows)[1]
    assert alone == pytest.approx(0.5 / 1000 ** 0.5, rel=0.1)
    # Ten times the same case is one case.
    again = np.repeat(rows, 10)
    assert read.share(np.repeat(yes, 10), again)[1] == pytest.approx(alone, rel=0.02)


def test_a_bet_of_the_pot_stays_in_its_class():
    assert list(np.digitize([0.6, 0.604, 1.0, 1.004, 1.5, 3.0, 6.0, 6.2], read.EDGES)) == [0, 0, 1, 1, 2, 3, 4, 5]


def test_how_loose_somebody_is_leaves_this_hand_out():
    people = np.array([(101, 20, 0), (101, 21, 0), (101, 40, 0), (59, 10, 0)], dtype=[("hands", int), ("entered", int), ("learned", int)])
    rows = cases(4)
    rows["person"], rows["entered"] = np.arange(4), [1, 1, 0, 1]
    assert list(read.looseness(rows, people)) == [0, 1, 2, 9]


def test_the_sample_is_fair_and_leaves_out_whom_the_people_were_learned_from():
    people = np.array([(100, 20, i % 2) for i in range(1000)], dtype=[("hands", int), ("entered", int), ("learned", int)])
    rows = np.concatenate([cases(5000, street=1), cases(300, street=2, size=7.0, seed=3), cases(100, street=0)])
    rows["line"] = np.arange(len(rows))
    pool = read.pool(rows, people)
    assert (pool["person"] % 2 == 0).all() and (pool["street"] > 0).all()
    sample = read.drawn(pool)
    for street in (1, 2):
        who = np.bincount(sample["person"][sample["street"] == street])
        assert who.max() == 2
    assert (sample["street"] == 1).sum() <= read.A_CELL and len(read.drawn(pool)) == len(sample)
    assert (read.drawn(pool[::-1])["line"] == np.sort(sample["line"])[::-1]).all() or set(read.drawn(pool[::-1])["line"]) == set(sample["line"])


def test_the_rule_reads_the_big_bets_only():
    """Seven streets of cases where the models are right but for the bets of more than 1.5 pots, where they expect 8 in 100 too many."""
    luck, parts = np.random.default_rng(5), []
    for street in (1, 2, 3):
        for size, n in ((0.5, 900), (0.9, 900), (1.2, 900), (2.0, 900), (4.0, 800), (8.0, 60)):
            parts.append(cases(n, street, size, seed=len(parts)))
    sample = np.concatenate(parts)
    sample["table"] = np.arange(len(sample))
    sample["did"] = np.where(luck.random(len(sample)) < 0.3, read.CALL, read.FOLD)
    seen = (sample["did"] != read.FOLD).astype(float)
    told = np.where(sample["size"] > 1.5, 0.38, 0.3)
    by_size = read.weights(sample, sample)
    gap, error, counts = read.rule(seen - told, by_size, sample)
    assert counts == [3, 4]  # 180 bets of more than six pots are too few
    assert gap == pytest.approx(-0.08, abs=3 * error) and error == pytest.approx(0.46 / (900 * 3 + 800 * 3) ** 0.5, rel=0.15)
    small = read.mean_of(seen - told, by_size[0], sample)
    assert abs(small[0]) < 3 * small[1]


def test_a_street_counts_by_its_share_of_all_cases():
    everybody = np.concatenate([cases(900, 1), cases(100, 3)])
    sample = np.concatenate([cases(50, 1), cases(50, 3)])
    w = read.weights(sample, everybody)[3]
    assert w[:50].sum() == pytest.approx(0.9) and w[50:].sum() == pytest.approx(0.1)


def test_the_gain_is_shared_out_by_the_size_of_our_bets(tmp_path):
    path = tmp_path / "rows.moves.csv"
    path.write_text("# 0 plain\narm,session,hand,street,live,pot,bet,ours_in,home,move,beats,file_chance,file_most,bb\n"
                    "1,0,1,1,2,1000,0,0,K,R4000,,,,3.0\n1,0,2,0,2,150,0,0,F,R300,,,,1.0\n1,41,3,2,2,1000,0,0,K,R1000,,,,2.0\n1,1,4,2,2,1000,0,0,K,C,,,,-1.0\n")
    won, count = read.gains([str(path)])
    total = {k: x.sum() * read.HANDS / 100 for k, x in won["1"].items()}
    assert total == pytest.approx({"all": 5, "over 1.5 pots": 4, "over 3 pots": 3, "over 1.5 pots, after the flop": 3, "over 3 pots, after the flop": 3})
    assert count["1", "all"] == 4


def test_a_gap_is_clear_only_if_it_is_big_and_sure_and_not_the_controls_too():
    assert read.clear(-0.06, 0.01) and not read.clear(-0.04, 0.001) and not read.clear(-0.06, 0.03)
    assert read.clear(-0.08, 0.01, off=-0.02) and not read.clear(-0.06, 0.01, off=-0.02)


def test_a_kind_is_asked_about_its_own_players(tmp_path):
    """The kind says 0.7 where the truth is 0.6."""
    rows = cases(600)
    rows["person"] = np.arange(600)  # The sample takes two cases of a person at most.
    rows.tofile(tmp_path / "faced.bin")
    (tmp_path / "people.csv").write_text("hands,entered,learned\n" + "300,60,0\n" * 1000)
    names = ["notes"] + [f"{k}{n}{m}" for n in ("", "0") for k in read.KINDS for m in "fcr"]
    (tmp_path / "asked.csv").write_text("line,move," + ",".join(names) + "\n" + "".join(f"{i},0,60" + ",0.3,0.6,0.1" * 10 + "\n" for i in range(600)))
    (tmp_path / "truth.csv").write_text("line,move,alone,still_in,all\n" + "".join(f"{i},0,0.5,0.6,0.6\n" for i in range(600)))
    (name, n, gap, error, *_), = read.off(tmp_path, tmp_path / "asked.csv", tmp_path / "truth.csv", "G", 1000)
    assert (name, n) == ("1.5 to 3", 600) and gap == pytest.approx(-0.1) and error == pytest.approx(0, abs=1e-9)


def test_both_halves_have_all_cases_and_no_person_twice():
    rows = cases(3000, people=500)
    mine = read.halves(rows)
    assert not set(rows["person"][mine]) & set(rows["person"][~mine]) and 0.4 < mine.mean() < 0.6


def forecasts(sample, start, seed=3):
    """{kind: by case and grid} of models that stay in with a chance near `start[kind]`, and the grid."""
    grid, luck = np.array([0.0, 0.5, 1, 2, 4, 8]), np.random.default_rng(seed)
    base = {k: np.clip(start[k] + luck.normal(0, 0.05, len(sample)), 0.01, 0.99) for k in read.FOUR}
    return {k: x[:, None] * np.exp(-0.6 * grid) for k, x in base.items()}, grid


def test_the_correction_is_learned_where_the_foretold_is_the_seen():
    sample = np.concatenate([cases(700, street, size, seed=10 * street + i) for street in (1, 2, 3) for i, size in enumerate((0.5, 0.9, 1.2, 2.0, 4.0, 8.0))])
    luck = np.random.default_rng(4)
    sample["did"] = np.where(luck.random(len(sample)) < 0.3, read.CALL, read.FOLD)
    curves, grid = forecasts(sample, {"G": 0.5, "T": 0.4, "D": 0.25, "R": 0.45})
    forms, lost = read.correction(curves, grid, sample, sample)
    seen = (sample["did"] != read.FOLD).astype(float)
    # D says too little already, and nobody is made to call more.
    assert forms["each"]["D"] == pytest.approx([0] * 6, abs=0.02) and all(x > 0.3 for x in forms["each"]["G"])
    for form in ("one", "each"):
        told = np.zeros(len(sample))
        for k, size in enumerate(np.unique(np.digitize(sample["size"], read.EDGES))):
            here = np.digitize(sample["size"], read.EDGES) == size
            told[here] = np.mean([read.bent(curves[x][here], grid, forms[form][x][size]) for x in read.FOUR], axis=0)
        assert (told - seen).mean() == pytest.approx(0 if form == "one" else -0.012, abs=0.004)
        assert lost[form].mean() < lost["no"].mean()


def test_words_are_what_a_trial_takes():
    assert read.words(dict.fromkeys("GTDR", [0, 0, 0.5, 1, 1.25, 2.0])) == "0:0:0.5:1:1.25:2"
    each = {k: [i] * 6 for i, k in enumerate("GTDR")}
    assert read.words(each) == "G0:0:0:0:0:0_T1:1:1:1:1:1_D2:2:2:2:2:2_R3:3:3:3:3:3"


def test_bits_are_fewer_for_who_is_right():
    seen = np.array([1.0, 0, 0, 0])
    assert read.bits(np.full(4, 0.25), seen).mean() < read.bits(np.full(4, 0.5), seen).mean() == 1
    assert read.bits(np.array([0.0, 0, 0, 0]), seen)[0] == pytest.approx(-np.log2(1e-6))


def test_the_chips_are_paired_by_session(tmp_path):
    head = "table,tables,seed,session,hands,arm,played,priced,illegal\n"
    rows = [f"folk,1,2,{i},300,{arm},0,{won},0\n" for i in range(3) for arm, won in (("plain", 0), ("salt=1", i), ("salt=1&shy=0:0:0:1:1:1", i + 3))]
    (tmp_path / "a.csv").write_text(head + "".join(rows))
    assert read.edges([tmp_path / "a.csv"], 3) == {0: 1.0, 1: 1.0, 2: 1.0}
    with pytest.raises(AssertionError):
        read.edges([tmp_path / "a.csv"], 4)
    with pytest.raises(AssertionError):
        read.edges([tmp_path / "a.csv"] * 2, 3)


def test_the_exams_seating_takes_its_own_rows(tmp_path, capsys):
    head = "table,tables,seed,session,hands,arm,played,priced,illegal\n"
    for name, more in (("chips-formula", 3), ("chips-amateur", 6), ("chips-learned", 9), ("chips-folk", 12), ("all-formula", 0), ("all-amateur", 0), ("all-learned", 0)):
        (tmp_path / f"{name}-000.csv").write_text(head + "".join(f"x,1,2,{i},300,{arm},0,{won},0\n" for i in range(120) for arm, won in (("salt=1", i), ("salt=1&shy=0:0:0:1:1:1", i + more))))
    read.show_beside(tmp_path)
    out = capsys.readouterr().out.splitlines()
    assert out[0].endswith("formula +1.00 ± 0.00, amateur +2.00 ± 0.00, learned +3.00 ± 0.00, folk +4.00 ± 0.00") and "+2.50" in out[1]
    assert "formula +0.00" in out[2] and "+1.00" in out[3]


def test_the_rule_in_chips():
    ahead, level, behind = np.array([1.0, 2, 3, 2]), np.array([-1.0, 1, 1, -1]), np.array([-3.0, -2, -1, -2])
    mean, error, what = read.verdict({"a": ahead, "b": ahead, "c": ahead})
    assert mean == 2 and error == pytest.approx(np.std(ahead, ddof=1) / 2 / 3**0.5) and what == "ON THE LIST"
    assert read.verdict({"a": level, "b": level, "c": level})[2] == "NOTHING SHOWN"
    assert read.verdict({"a": ahead + 9, "b": ahead + 9, "c": behind})[2] == "STOP, behind at c"


def test_huge_bets_by_street(tmp_path):
    rows = ["# 0 plain", "arm,session,hand,street,pot,move,bb", "1,40,0,1,100,R400,3", "1,40,1,1,100,R200,9", "2,41,2,3,100,R301,6", "2,41,3,0,100,R900,9", "1,42,4,1,100,C,9"]
    (tmp_path / "a.moves.csv").write_text("\n".join(rows) + "\n")
    won, count = read.by_street([tmp_path / "a.moves.csv"])
    assert dict(count) == {(1, "1"): 1, (3, "2"): 1}
    assert won[1, "1"][0] == 1 and won[1, "1"].sum() == 1 and won[3, "2"][1] == 2

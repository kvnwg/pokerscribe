"""A crowd remembered from earlier evenings (docs/research/runs/council/crowd/README.md): the learner, the tables, the script that plays and the one reading."""
import json
import os
import re
import runpy
import subprocess
import sys
import tarfile
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/crowd"
L = runpy.run_path(str(ROOT / "tools/council/crowd/learn.py"), run_name="learn")
R = runpy.run_path(str(HOME / "read.py"), run_name="read")
CROWDS = ("formula", "amateur", "learned", "folk", "gut")


def rows(n, stays, seed=1, biggest=1.0):
    """n answers on the flop to bets of up to `biggest` pots. The blank average foretells a fold with one half whatever the hand; these people stay in by `stays`(place of the hand)."""
    rng = np.random.default_rng(seed)
    x = np.zeros((n, L["EACH"]))
    cells = np.zeros((n, 25, 12))
    places = np.linspace(-.96, .96, 25)
    cells[..., 0], cells[..., 1], cells[..., 2], cells[..., 3] = 1 / 25, places, .5, .1
    cells[..., 4::2], cells[..., 5::2] = .5, .1
    held = rng.integers(0, 25, n)
    did = (rng.random(n) < [stays(places[h]) for h in held]).astype(int)
    shown = did * (rng.random(n) < .5) > 0
    x[:, 0], x[:, 1], x[:, 2], x[:, 3] = rng.integers(0, 10, n), np.arange(n), rng.integers(1, 6, n), did
    x[:, 4] = np.where(shown, held, -1)
    x[:, 5], x[:, 6], x[:, 7] = places[held] * shown, .5 * shown, .1 * shown
    x[:, 8:16] = np.where(shown[:, None], [.5, .1] * 4, 0)
    x[:, 16], x[:, 17], x[:, 19], x[:, 20], x[:, 21] = 1, rng.uniform(.3, biggest, n), 1, 2, 1
    x[:, 27:] = cells.reshape(n, -1)
    return x


@pytest.fixture
def learned(tmp_path):
    """the tables that the program makes of these rows, as whoever teaches calls it"""
    def of(x, evenings=10):
        np.asarray(x, "<f4").tofile(tmp_path / "rows")
        subprocess.run([sys.executable, str(ROOT / "tools/council/crowd/learn.py"), str(tmp_path / "rows"), str(tmp_path / "table"), str(evenings)], check=True, capture_output=True)
        return [np.array(x.split(), float) for x in (tmp_path / "table").read_text().splitlines()]
    return of


def says(table, z, kind, bet, p=.5):
    """how often this table stays in on the flop against one player who bets so much, with a hand of this place and kind, where the average says `p`"""
    w = L["words"](np.array([[1, min(bet, table[222]), 0, 1, 2, 1, 0, 0, 0, 0, 0]], float), np.array([z]), np.array([kind]), L["odds"](np.array([p])))[0]
    return .01 + .98 * L["soft"](L["odds"](p) + w @ table[:33])


def test_it_learns_who_stays_in(learned):
    table, = learned(rows(1000, lambda z: .8))
    assert table.shape == (224,) and np.isfinite(table).all()
    assert all(abs(says(table, z, 12, .6) - .8) < .1 for z in (-.5, 0, .5))
    steep, = learned(rows(2000, lambda z: .5 + .45 * z))
    assert says(steep, -.8, 3, .6) < .3 and says(steep, .8, 20, .6) > .75, "the cards that were turned up say which hands"


def test_people_like_the_average_teach_next_to_nothing(learned):
    table, = learned(rows(1000, lambda z: .5))
    assert all(abs(says(table, z, 12, .6) - .5) < .1 for z in (-.5, 0, .5))


def test_nothing_is_stretched_beyond_the_bets_that_were_answered(learned):
    x = rows(1000, lambda z: .8)
    x[:20, 17] = 9.0          # twenty answers to huge bets are too few
    table, = learned(x)
    assert .9 < table[222] < 1.01 and table[223] == 99
    assert says(table, 0, 12, 9.0) == says(table, 0, 12, table[222])


def test_each_ten_evenings_make_a_table(learned):
    x = rows(500, lambda z: .8)
    x[:, 0] = np.arange(500) % 25
    assert len(learned(x)) == 2, "what is left over is left out"
    assert [sorted(set(p[:, 0])) for p in L["pools"](x, 10)] == [list(range(10)), list(range(10, 20))]


def test_the_stored_tables_are_whole():
    """line K is machine K's, 18 for practice: numbers only, all different, and no bigger than a ridge lets them be"""
    for crowd in CROWDS:
        lines = (HOME / f"tables/{crowd}.txt").read_text().splitlines()
        t = np.array([x.split() for x in lines], float)
        assert t.shape == (18, 224) and np.isfinite(t).all() and len(set(lines)) == 18
        assert np.abs(t[:, :222]).max() < 8 and (t[:, 222:] >= .5).all() and (np.count_nonzero(t[:, :222], 1) > 30).all()


def test_the_pack_plays_tonights_candidate_to_the_letter():
    kit = (HOME / "play.sh").read_text()
    now = re.search(r'^NOW="([^"]*)"', kit, re.M)[1]
    file = re.search(r'^FILE="([^"]*)"', kit, re.M)[1]
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    name = next(x for x in page.splitlines() if x.startswith("council:"))
    sort = lambda words: sorted(words.split("&"))
    ours = file.replace("${PATCH:+&patch=$PATCH?from=1.6}", "&patch=MEND?from=1.6").replace("$CARDS", "DIR").replace("$FIVE", "FILE") + "&" + now
    want = name[len("council:"):].split("?", 1)
    got = ours.split("?", 1)
    assert got[0] == want[0] and sort(got[1].replace("&deals=2&margin=0.7", "")) == sort(want[1]), "the words of next, and deals=2 and margin=0.7"


def test_the_seeds_are_those_of_the_registry():
    use = next(x for x in json.loads((ROOT / "docs/research/seeds.json").read_text())["allocations"] if x["name"] == "crowd-evenings")
    assert use["seeds"] == [1323401, 1323440] and use["registered_in"] == "docs/research/runs/council/crowd/README.md"
    kit, teach = (HOME / "play.sh").read_text(), (HOME / "teach.sh").read_text()
    assert "PEOPLE=1316746 FOLK=1317854 CARD=1323401" in kit and "PEOPLE=1316698 FOLK=1317858 CARD=1323431" in kit
    assert "people=1316697; [ $crowd = folk ] && people=1317856" in teach and "card=1323421" in teach
    for seed in ("1,316,746", "1,317,854", "1,316,697", "1,317,856", "1,316,698", "1,317,858"):
        assert seed in use["use"] and seed in (HOME / "README.md").read_text(), seed


def pack(folder, k, lead, noise=2.0, tables=CROWDS, evenings=None, hands=300):
    """a pack's rows as the program writes them, in which each line wins `lead[line]` big blinds an evening more than the bot as it is, give or take"""
    folder.mkdir(parents=True, exist_ok=True)
    each = R["EVENINGS"] if evenings is None else evenings
    now = "kinds=GTDR&salt=1"
    for t, table in enumerate(tables):
        every = "+".join(f"{c}.txt" for c in CROWDS)
        others = "+".join(f"{c}.txt" for c in CROWDS if c != table)
        arms = ["plain", now, f"{now}&crowd={table}.txt", f"{now}&crowd={every}", f"{now}&crowd={others}"] + ([] if table in R["NO_BOOKS"] else [f"told=answers&by=mean&{now}"])
        head = "table,tables,seed,session,hands,arm,played,priced\n"
        text, moves = head, "# 0 plain\narm,session,hand,street,bb\n"
        for e in range((k - 1) * R["EVENINGS"], (k - 1) * R["EVENINGS"] + each):
            for a, arm in enumerate(arms):
                line = R["line_of"](arm, table)
                won = 0.0 if line is None else 10.0 + lead[line] + (noise * (1 if (e + t) % 2 else -1) if line else 0)
                text += f"{table},1,1,{e},{hands},{arm},0.0,{won:.3f}\n"
                if line is not None:
                    moves += "".join(f"{a},{e},{h},1,{won / 3:.4f}\n" for h in (5, hands // 2, hands - 1))
        (folder / f"{table}.csv").write_text(text)
        (folder / f"{table}.moves").write_text(moves)
    return folder


def all_packs(tmp_path, lead, **more):
    return [str(pack(tmp_path / f"{k}", k, lead, **more)) for k in range(1, R["PACKS"] + 1)]


def test_the_reading(tmp_path, capsys):
    """30 blinds in 300 hands are 10 bb/100"""
    R["main"](all_packs(tmp_path, [0, 36, 30, 1.5, 60]))
    said = capsys.readouterr().out
    assert "THE LIBRARY: GOES ON (+10.0" in said and "harmless (+0.5" in said and "mean of 3: +20.0" in said
    assert said.count("first 100 hands") == 4


def test_no_reading_before_every_pack_is_there(tmp_path):
    packs = all_packs(tmp_path, [0, 36, 30, 1.5, 60])
    with pytest.raises(SystemExit, match="NOT YET"):
        R["main"](packs[:-1])
    with pytest.raises(SystemExit, match="twice"):
        R["main"](packs + packs[:1])


def test_noise_says_no_figure(tmp_path, capsys):
    """of a tar too, as the machines push them"""
    folder = pack(tmp_path / "18", 18, [0, 36, 30, 1.5, 60])
    with tarfile.open(tmp_path / "18.tar.xz", "w:xz") as tar:
        tar.add(folder, ".")
    R["main"](["noise", str(tmp_path / "18.tar.xz")])
    said = capsys.readouterr().out
    assert "±" in said and not re.search(r"[+-]\d", said) and "LIBRARY:" not in said


def test_only_practice_may_be_short(tmp_path, capsys):
    short = pack(tmp_path / "18", 18, [0, 36, 30, 1.5, 60], evenings=3, hands=100)
    R["main"](["noise", str(short)])
    said = capsys.readouterr().out
    assert "evenings of 100 hands" in said and "formula 3" in said and "LIBRARY:" not in said
    with pytest.raises(SystemExit, match="isn't as planned"):
        R["main"]([str(short)])


def test_moves_that_dont_add_up_stop_the_reading(tmp_path):
    folder = pack(tmp_path / "18", 18, [0, 36, 30, 1.5, 60])
    text = (folder / "folk.moves").read_text()
    (folder / "folk.moves").write_text(text[:text.rstrip().rindex("\n") + 1])
    with pytest.raises(SystemExit, match="add up"):
        R["main"](["noise", str(folder)])


def test_the_rule():
    at = lambda *x: dict(zip(CROWDS, x))
    rule = R["verdict"]
    fine = at(*[(8, 2)] * 5)
    assert rule(fine, (8, 1.5), (0.5, 1)) == ("GOES ON", "harmless")
    assert rule(fine, (5.1, 2.1), (0, 1))[0] == "NEITHER", "2.5 errors over nothing are asked too"
    assert rule(fine, (4.9, 1), (0, 1))[0] == "NEITHER", "and five"
    assert rule(fine, (2, 1.4), (0, 1)) == ("DEAD", "NOT SHOWN to be harmless")
    assert rule({**fine, "folk": (-4, 1.9)}, (8, 1.5), (-1, .4)) == ("NEITHER: behind at folk", "harmless")
    # The first look asks for half an error more in both directions.
    assert rule(fine, (5.5, 2.1), (0, 1), 1)[0] == "NEITHER" and rule(fine, (5.5, 2.1), (0, 1))[0] == "GOES ON"
    assert rule(fine, (2, 1.4), (0, 1), 1)[0] == "NEITHER" and rule(fine, (1.4, 1.4), (0, 1), 1)[0] == "DEAD"


def test_the_second_look(tmp_path, capsys):
    """it wants the packs of both, and a pack's tables stay its own"""
    lead = [0, 36, 16.5, 1.5, 60]
    first = all_packs(tmp_path, lead, noise=200)
    R["main"](first)
    assert "THE LIBRARY: NEITHER: the second look is played (+5.5" in capsys.readouterr().out
    second = [str(pack(tmp_path / f"{k}", k, lead, noise=200)) for k in range(18, 35)]
    with pytest.raises(SystemExit, match="NOT YET"):
        R["main"](first + second[:-1])
    with pytest.raises(SystemExit, match="NOT YET"):
        R["main"](second)
    R["main"](first + second)
    said = capsys.readouterr().out
    assert f"formula {2 * R['PACKS'] * R['EVENINGS']}" in said and "THE LIBRARY: GOES ON (+5.5" in said
    got = R["gather"](first + second)
    packs = R["by_pack"](R["leads"](got, "folk", R["LIBRARY"], 0))
    assert sorted(packs) == list(range(R["PACKS"]))


def test_the_error_is_the_larger_of_the_two(tmp_path):
    """packs whose tables are good or bad by chance: the evenings of one pack hang together"""
    packs = [str(pack(tmp_path / f"{k}", k, [0, 30, 30 if k % 2 else 0, 0, 0], noise=.1)) for k in range(1, 18)]
    _, (mean, error) = R["figure"](R["gather"](packs), R["LIBRARY"])
    assert 4.5 < mean < 6 and error > 1


def test_the_job_finds_its_files_and_plays_every_line():
    job = (ROOT / "docs/research/runs/queue/jobs/crowd.sh").read_text()
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    for sha in re.findall(r"\b[0-9a-f]{64}\b", job)[:3]:
        assert sha in page or sha in (HOME / "README.md").read_text(), sha
    assert f"**{R['EVENINGS']} a pack, {R['PACKS'] * R['EVENINGS']} a table and line**" in (HOME / "README.md").read_text()
    check = re.search(r"^CHECK=([0-9a-f]{64})$", job, re.M)
    assert check and check[1] in (HOME / "README.md").read_text(), "the check number stands on the page"


def play(tmp_path, pack, **more):
    """play.sh with a stand-in for the engine that writes down what it is asked for: the exit code, and by table its words"""
    (tmp_path / "bin").mkdir(exist_ok=True)
    (tmp_path / "release/examples").mkdir(parents=True, exist_ok=True)
    (tmp_path / "bin/cargo").write_text("#!/bin/bash\n")
    (tmp_path / "release/examples/room").write_text(f"""#!/bin/bash
echo "$*" >> {tmp_path}/asked
while [ $# -gt 0 ]; do case $1 in --out|--moves) echo "crowd=$PWD/formula.txt" > "$2" ;; esac; shift; done
""")
    for x in ("bin/cargo", "release/examples/room"):
        (tmp_path / x).chmod(0o755)
    (tmp_path / "asked").write_text("")
    env = {"PATH": f"{tmp_path}/bin:{os.environ['PATH']}", "HOME": str(tmp_path), "CARGO_TARGET_DIR": str(tmp_path), "FIVE": "/f", "CARDS": "/c", "PATCH": "/p", "OUT": str(tmp_path / "out"), **more}
    done = subprocess.run(["bash", str(HOME / "play.sh"), pack], env=env, capture_output=True, text=True)
    asked = {}
    for line in (tmp_path / "asked").read_text().splitlines():
        words = line.split(" ")
        asked[words[words.index("--table") + 1]] = dict(zip(words[::2], words[1::2]))
    return done, asked


def test_a_pack_asks_for_its_own_evenings_and_no_others(tmp_path):
    each = R["EVENINGS"]
    done, asked = play(tmp_path, "3/17")
    assert done.returncode == 0, done.stdout + done.stderr
    assert tuple(asked) == CROWDS
    for i, table in enumerate(CROWDS):
        a = asked[table]
        assert (a["--seed"], a["--tables"]) == (str(1323401 + i), "1317854" if table == "folk" else "1316746")
        assert (a["--first"], a["--sessions"], a["--hands"], a["--price"]) == (str(2 * each), str(each), "300", "60")
        names = re.sub(r"/\S*?/(?=\w+\.txt)", "", a["--arms"])
        assert [R["line_of"](x, table) for x in names.split(",")] == [0, 1, 2, 3] + ([] if table in R["NO_BOOKS"] else [4])
        assert a["--file"] == "/f?tables=/c&read=never-all-in+near-all-in+tiny-first&map=1&patch=/p?from=1.6"
        assert (tmp_path / f"out/{table}.csv").read_text() == "crowd=formula.txt\n", "no folder of the machine in the rows"


def test_the_second_look_plays_the_evenings_after_the_first_with_the_same_tables(tmp_path):
    each = R["EVENINGS"]
    one, two = (play(tmp_path, "3/17", **more)[1] for more in ({}, {"SHIFT": "17"}))
    for table in CROWDS:
        assert two[table]["--first"] == str((2 + 17) * each) and two[table]["--sessions"] == str(each)
        same = ("--seed", "--tables", "--hands", "--price", "--file")
        assert [one[table][x] for x in same] == [two[table][x] for x in same]


def test_practice_has_people_and_cards_of_its_own(tmp_path):
    for practice in ("1", "hands"):
        done, asked = play(tmp_path, "18/17", PRACTICE=practice)
        assert done.returncode == 0, done.stdout + done.stderr
        assert {a["--tables"] for a in asked.values()} == {"1316698", "1317858"}
        assert sorted(int(a["--seed"]) for a in asked.values()) == list(range(1323431, 1323436))
    assert re.fullmatch("[0-9a-f]{64}", done.stdout.splitlines()[-1]), "the check number is the last line"


def test_there_is_no_eighteenth_counted_pack(tmp_path):
    for pack in ("18/17", "0/17"):
        done, asked = play(tmp_path, pack)
        assert done.returncode == 1 and not asked

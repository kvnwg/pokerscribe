"""The kit of docs/research/runs/council/rest/CARE.md: it plays our best bot's council to the letter, with the words that are asked, and its reader keeps to the rule."""
import re
import runpy
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/rest/care"
R = runpy.run_path(str(HOME / "read.py"), run_name="read")
KIT = (HOME / "play.sh").read_text()


def word(name):
    return re.search(rf'\b{name}="([^"]*)"', KIT)[1]


def test_the_kit_plays_our_best_bots_council_to_the_letter():
    ours = "&".join([word("FILE"), word("WORDS"), word("PLAN"), word("TOLD")])
    ours = ours.replace("${PATCH:+&patch=$PATCH?from=1.6}", "&patch=MEND?from=1.6").replace("$FIVE_CARDS", "DIR").replace("$FIVE", "FILE")
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text()
    assert next(x for x in page.splitlines() if x.startswith("council:")) == "council:" + ours


def test_the_columns_are_the_forms_of_the_reader():
    line = next(x for x in KIT.splitlines() if x.strip().startswith('"$BIN"'))
    said = re.findall(r'"=(\S+?)"', line)
    dares = ["", "$DARES", "", "$DARES&push=1", "$DARES&push=1:people", "$DARES&push=1:stays"]
    assert said == ["&".join(x for x in ("$WORDS", d, "$PLAN" * (i > 0), "$TOLD") if x) for i, d in enumerate(dares)]
    assert ' 1+ 0 "$f.part"' in line and word("DARES") == "deals=2&margin=0.7" and len(R["FORMS"]) == 6


def test_every_machine_gets_every_table_and_nobody_the_same_evening():
    a, b = KIT.index("blocks() {"), KIT.index("one() {")
    took = {}
    for m in range(1, 13):
        out = subprocess.run(["bash", "-c", f"N=12 M={m}\n{KIT[a:b]}\nblocks | mine"], capture_output=True, text=True, check=True).stdout.split()
        assert {x.split(":")[0] for x in out} == set(R["TABLES"]) and len(out) == 40
        for x in out:
            assert took.setdefault(x, m) == m
    have = {(x.split(":")[0], int(x.split(":")[3])) for x in took}
    assert len(took) == 480 and have == {(t, R["FIRST"] + n) for t in R["TABLES"] for n in range(80 * R["EACH"][t])}
    cards = {x.split(":")[2] for x in took}
    assert cards == {"1322562", "1322563", "1322564", "1322565"}


def evenings(rounds, people, made, noise=0.3):
    """Rows as the ruler writes them: one decision an evening, in which each council is worth so many bb/100 at `amateur` and the folk and at the other two, give or take; and one where the last three have left."""
    got = {}
    for t in R["TABLES"]:
        for r in range(rounds * R["EACH"][t]):
            swing = noise * (1 if r % 2 else -1)
            cells = [str(3 * x + (swing * i if i > 1 else 0)) for i, x in enumerate(people if t in R["PEOPLE"] else made)]
            row = lambda worth, here, table: ["7", "1", "0", "3", "0", *["f"] * 6, *worth, *["0.1"] * 6, *["10"] * 6, "9", *here, table]
            got[t, R["FIRST"] + r] = [row(cells, "111111", "1"), row(["0", "0", "0", "900", "900", "900"], "111000", "1")]
    return got


def test_a_council_counts_on_its_own_way_alone():
    rows = evenings(1, [0, 1, 0, 3, 3, 3], [0] * 6, noise=0)["folk", 7200]
    assert R["leads"](rows, 3) == 2 and R["leads"](rows, 3, own=False) == 302


def test_no_reading_before_32_whole_rounds_and_a_small_error():
    three = [0, 0, 0, 3, 3, 3]
    assert R["enough"](evenings(31, three, three))[0] is None
    got = evenings(32, three, three)
    assert R["enough"](got)[0] == 32
    del got["folk", R["FIRST"] + 63]
    assert R["enough"](got)[0] is None
    assert R["enough"](evenings(48, three, three, noise=9))[0] is None      # too wide, and the next step isn't whole
    assert R["enough"](evenings(80, three, three, noise=9))[0] == 80


def test_the_form_that_goes_on():
    best = lambda people, made: R["verdict"](evenings(48, [0, 0, 0, *people], [0, 0, 0, *made]), 48)[1]
    assert best([2, 2, 2], [0, 0, 0]) == 3                  # as good: the simplest
    assert best([2, 2, 4], [0, 0, 0]) == 5
    assert best([4, 2, 2], [-2, 0, 0]) == 4                 # what it costs at the other two shuts it out
    assert best([0.9, 0.5, 0.9], [3, 3, 3]) is None         # too little where it is meant to help

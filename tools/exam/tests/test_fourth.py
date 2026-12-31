"""The fourth exam's kit (docs/research/runs/exam/fourth/): the next council against today's, both on the same file, from its page to the answer."""
import importlib.util
import json
import os
import re
import subprocess
import sys

import pytest

from tools.exam import b0
from tools.exam import job as J
from tools.exam import make_config
from tools.exam import read as R
from tools.exam.tests import made_up as M

MC = make_config.as_of("fourth")         # big-tree was our best file that day, and these are that exam's pages
FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fourth")
TODAY, NEW = "big-tree-council", MC.NEW
STAND_IN = MC.todays_council()["options"].replace("pays=0.06", "pays=0.15") + "&agree=off&bluffs=off"
SHY = "shy=G0.49:1.1:1.75:2.86:3.74:7.89_T0:0.12:0.29:1.35:2.42:6.21"
WORDS = {"council": "yes", "options": STAND_IN, "frozen in": "abcdef0", "council's code": "0" * 16, "label": "Never adds a bluff.", "strikes": "fcpa6 wins +0.36 a hand.",
         "fakes weakness": "+1.0 ± 0.5", "how": "it limped for five hands", "own tests": "the sealed people +9.0 ± 2.0.", "owner on memory": "yes, 25 December",
         "sealed people first": "no", "word on them": ""}
YES = {"sealed people first": "yes", "word on them": "the manager, 25 December, 15:00 UTC: the version frozen in abcdef0"}


def load(name):
    spec = importlib.util.spec_from_file_location(f"exam_fourth_{name}", os.path.join(FOLDER, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def write(kit, **change):
    with open(MC.NEW_COUNCIL, "w", encoding="utf-8") as f:
        json.dump({**WORDS, "council's code": kit.code(), **change}, f)


NOBODY = {"sits": "no", **dict.fromkeys(("name", "file", "bytes", "sha256", "run", "owner on memory"), "")}


@pytest.fixture
def kit(monkeypatch, tmp_path):
    m = load("prepare")
    monkeypatch.setattr(MC, "NEW_COUNCIL", str(tmp_path / "settings.json"))
    monkeypatch.setattr(MC, "ENGINE_WORDS", str(tmp_path / "agent.rs"))
    (tmp_path / "agent.rs").write_text('/// Words.\nconst WEIGHED: [&str; 7] = ["agree", "bluffs", "folds", "calls", "weak", "debts", "shy"];\n')
    write(m)
    # Whoever sits there on the day of a launch: these tests are about the council, so the page of the new file says "no" here.
    (tmp_path / "new_file.json").write_text(json.dumps(NOBODY))
    monkeypatch.setattr(MC, "NEW_FILE", str(tmp_path / "new_file.json"))
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    return m


def test_the_config(kit):
    cfg = kit.config()
    J.check_config(cfg)
    assert (cfg["best"], cfg["fixed"], cfg["pool"]) == (TODAY, "r-plus", ["big-tree", "stranger", "second", "bot"])
    assert cfg["strangers"] == ["stranger", "second", "bot"] and R.full_strangers(cfg) == ["second", "bot"] and cfg["both_seatings"] and cfg["same cards"]
    assert cfg["seeds"] == {"test": [1316722, 1316723], "attack": 1316724}
    # Today's best is the frozen council, option for option, on the same file as the new one.
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        assert cfg["agents"][TODAY] == "council:{big-tree}&map=1&" + json.load(f)["options"]
    assert cfg["agents"][NEW] == "council:{big-tree}&map=1&" + STAND_IN and cfg["agents"]["big-tree"] == "blueprint:{big-tree}&map=1"
    rows = {n: R.row_config(cfg, n) for n in cfg["rows"]}
    assert [n for n, r in rows.items() if r["version"]] == [NEW]
    r = rows[NEW]
    assert (r["best"], r["fixed"], r["through"], r["base"], r["kind"]) == (TODAY, "r-plus", "big-tree", "big-tree", "file") and r["attack"] is True and r["br6"] == MC.NOT_A_FILE
    assert rows["big-tree"]["measures"] and rows["big-tree"]["best"] == "r-plus"
    # The exam's checks on itself are all there, as in every exam.
    third = MC.version("newer", "newer.bps", 5, "cd" * 32, 1316722, reader=True)
    checks = ("likeliest", "cut", "thinker", "big-pot", "twin")
    assert all(cfg["rows"][n] == third["rows"][n] for n in checks) and set(cfg["rows"]) == {NEW, "big-tree", *checks}
    for k in ("attack", "br6", "known", "trained", "processed", "faulty", "cards", "at_once", "b0", "old_tables", "fetched"):
        assert cfg[k] == third[k], k


def test_both_councils_sit_every_table_of_the_new_one_on_the_same_cards(kit):
    cfg = kit.config()
    mine = {(x["test"], x["part"], x["table"]): x for x in J.plays(cfg) if x["group"] == "council"}
    plain = {(x["test"], x["part"], x["table"]): x for x in J.plays(cfg) if x["group"] == "file"}
    assert len(mine) == 2 * (4 + 3 + 4) and set(mine) == set(plain)
    for k, x in mine.items():
        assert x["arms"] == [NEW, "big-tree", TODAY, "r-plus"] and J.at_the_end(cfg, x)
        assert plain[k]["arms"] == ["big-tree", "r-plus"] and plain[k]["stream"] == x["stream"] and plain[k]["sessions"] > x["sessions"] and not J.at_the_end(cfg, plain[k])
    # The attackers meet the new council, the bad files and the fixed one, and nobody else. BR6 only checks the exam itself.
    assert J.attacked(cfg) == {NEW: "r-plus", "likeliest": "r-plus", "cut": "r-plus"} and set(J.answered(cfg)) == {"r-plus", "likeliest", "cut"}
    assert J.own_trees(cfg, {R.PREFIX + "sources.json": {"trees": {**dict.fromkeys(cfg["files"], "lean"), "big-tree": "mwi"}}}) == {}


def test_b0_sits_where_the_new_council_does(kit):
    cfg = kit.config()
    tables = b0.tables(cfg)
    assert {(x["group"], x["table"], x["test"]) for x in tables} == {("council", t, k) for t in R.WEAK for k in (1, 2)}
    assert all(x["sessions"] >= cfg["b0"]["sessions"] for x in tables) and "council" in cfg["keep"]


@pytest.mark.parametrize("change, words", [
    ({"council": "no"}, "council isn't yes"), *(({k: " "}, f"{k} still empty") for k in WORDS if k not in ("council", "sealed people first", "word on them")), ({"more": "x"}, "it has council, options"),
    ({"options": STAND_IN + "&limit=50"}, "limit=50 isn't allowed here"), ({"options": STAND_IN + "&bluffs=off"}, "one named twice"),
    ({"options": STAND_IN.replace("gate=on", "gate=off")}, "gate=off isn't allowed"), ({"options": STAND_IN.replace("&pays=0.15", "")}, "pays not named"),
    ({"options": STAND_IN.replace("&notes=on", "")}, "notes not named"), ({"options": MC.todays_council()["options"]}, "that is today's council itself"),
    ({"options": "&".join(reversed(MC.todays_council()["options"].split("&"))) + "&agree=on"}, "that is today's council itself"),
    ({"frozen in": "today"}, "frozen in is the commit"), ({"council's code": "xyz"}, "prepare.py code prints"), ({"fakes weakness": "small"}, "fakes weakness is a figure"),
    ({"fakes weakness": "+3.2 ± 1.0"}, "its upper bound is 5.2, and it has to be under 5"),
    ({"sealed people first": "maybe"}, "is yes or no"), ({"sealed people first": "yes"}, "no sealed seed without the manager's word"),
    ({**YES, "frozen in": "1234567"}, "it names the frozen commit (1234567)")])
def test_no_config_while_something_is_missing_or_wrong(change, words):
    with pytest.raises(SystemExit) as e:
        MC.new_council_settings({**WORDS, **change})
    assert words in str(e.value)


def test_the_page_may_name_what_the_next_council_can_be():
    for more in ("&agree=off&bluffs=off&folds=off", "&agree=off&calls=off", "&agree=off&bluffs=off&weak=0.5", "&bluffs=off", "&debts=on", "&agree=off&bluffs=agree&debts=on&" + SHY, "&shy=0:0:0.5:1:2:4", "&agree=off&draws=real", "&agree=off&doubles=small"):
        assert MC.new_council_settings({**WORDS, "options": STAND_IN.partition("&agree")[0] + more})
    for more in ("&shy=1:2:3", "&shy=G1:2:3:4:5:6_", "&shy=G1:2:3:4:5:-6", "&debts=yes", "&draws=on", "&doubles=large", "&doubles=rows", "&doubles=small:1"):
        with pytest.raises(SystemExit, match="isn't allowed here"):
            MC.new_council_settings({**WORDS, "options": STAND_IN + more})
    for more in ("&margin=2", "&pool=on", "&within=0.5", "&deals=28", "&pull=1:2:3", "&moves=off", "&counts=now", "&counts=now&own=0.75",
                 "&plans=file", "&plans=file-before", "&raises=average", "&bold=0.19:1:agreed"):       # words of the measuring programs, which no exam may hold
        with pytest.raises(SystemExit, match="isn't allowed here"):
            MC.new_council_settings({**WORDS, "options": STAND_IN + more})
    assert MC.new_council_settings({**WORDS, "options": STAND_IN.replace("kinds=GTDR", "kinds=GTDRW"), "fakes weakness": "-0.4 ± 0.9"})


def test_the_engine_here_knows_every_word_that_the_page_may_name():
    """The list above is a copy in these tests. This is the engine of this very checkout."""
    assert set(MC.engine_words()) == set(MC.NEW_COUNCIL_MORE) - {"kinds"} | MC.NOT_IN_AN_EXAM and not MC.NOT_IN_AN_EXAM & set(MC.NEW_COUNCIL_MORE) and "P" in MC.engine_kinds()


def test_no_config_for_words_that_this_engine_doesnt_know(kit, tmp_path):
    assert kit.config() and MC.engine_words() == ["agree", "bluffs", "folds", "calls", "weak", "debts", "shy"]
    (tmp_path / "agent.rs").write_text('const WEIGHED: [&str; 1] = ["agree"];\n')
    with pytest.raises(SystemExit, match="doesn't know bluffs in an agent's name"):
        kit.config()
    (tmp_path / "agent.rs").write_text("// an engine from before them\n")
    with pytest.raises(SystemExit, match="doesn't know agree, bluffs in an agent's name"):
        kit.config()


def test_a_value_that_the_engine_doesnt_know_is_found_before_the_launch(kit, tmp_path):
    """Extra bluffs only if every kind agrees: the page may ask for it, and the config waits until the engine's own text has it. Nothing else changes than the page."""
    write(kit, options=STAND_IN.replace("bluffs=off", "bluffs=agree"))
    with pytest.raises(SystemExit, match="doesn't know bluffs=agree in an agent's name"):
        kit.config()
    with open(tmp_path / "agent.rs", "a") as f:
        f.write("/// `agree=on|off`, `bluffs=on|off|agree`, `folds=on|off`\n")
    assert kit.config()["agents"][NEW].endswith("&agree=off&bluffs=agree")
    write(kit, options=STAND_IN.replace("agree=off", "agree=agree"))
    with pytest.raises(SystemExit, match="agree=agree isn't allowed here"):
        kit.config()


def test_no_config_for_a_kind_of_model_that_this_engine_doesnt_have(kit):
    assert MC.engine_kinds()[:4] == ["G", "T", "D", "R"] and "Z" not in MC.engine_kinds()
    write(kit, options=STAND_IN.replace("kinds=GTDR", "kinds=GTDRZ"))
    with pytest.raises(SystemExit, match="doesn't know kind Z in an agent's name"):
        kit.config()


def test_the_repositorys_own_page_says_no_or_is_whole():
    with open(os.path.join(FOLDER, "settings.json"), encoding="utf-8") as f:
        page = json.load(f)
    assert set(page) == set(WORDS)
    if page["council"] == "yes":
        MC.new_council_settings(page)
    else:
        with pytest.raises(SystemExit, match="council isn't yes"):
            MC.new_council_settings(page)


def test_the_card_says_what_this_exam_cant_see(kit):
    words = R.row_config(kit.config(), NEW)["beside"]
    said = " ".join(words)
    for w in ("is a sentence about big-tree, not about the council.** fcpa6 and wide-T are strangers to it", "The owner on this: yes, 25 December", "fcpa6 wins +0.36 a hand.",
              "the best trick won +1.0 ± 0.5 bb/100", "it limped for five hands", "plans ahead", "No real people sat here", "the sealed people +9.0 ± 2.0.", "Never adds a bluff.",
              "never sat at one table", "straight from the sessions that both councils played", "in two steps"):
        assert w in said, w
    assert "\u2014" not in said and "None" not in said


# --- how it is read, on made-up results --------------------------------------------------------------------

def exam(gains, *, plain=0.0, se=0.35, attack=0.0, sessions=None, drop=(), **more):
    """A made-up exam of two councils on the plain file ``new``. ``gains``: the new council's over today's, by table; ``plain``: the plain file's over today's council, one
    number or by table. The plain file itself is 1.0 better than the fixed one."""
    cfg = M.config(**{"same cards": True})
    cfg.update(best="today", old_tables=False)
    cfg["agents"]["today"] = MC.council_on("blueprint:{new}&map=1", "kinds=GTDR&notes=on")
    cfg["agents"][NEW] = MC.council_on("blueprint:{new}&map=1", "kinds=GTDR&notes=on&agree=off")
    cfg["rows"]["new"] = {**cfg["rows"]["new"], "group": "file", "best": "rplus", "measures": True, "attack": MC.MEASURES, "br6": MC.MEASURES}
    cfg["rows"][NEW] = {"agent": NEW, "group": "council", "attack": True, "br6": MC.NOT_A_FILE, "through": "new", "sessions": sessions or dict(MC.TWO_COUNCILS)}
    cfg["keep"] = ["council"]
    cfg["pool"] = ["rplus", "cousin", "stranger", "outsider"]
    J.check_config(cfg)
    got = M.good_exam(cfg, {"all": 1.0}, **more)
    M.played(cfg, NEW, {**gains, ("fixed", "all"): 2.0}, se, got, under=plain if isinstance(plain, dict) else {"all": plain})
    for setting in R.LIMITS:
        M.attacked(cfg, setting, NEW, attack, 40.0, got)
    return cfg, M.without(got, *drop)


def test_over_today_in_one_step_and_over_the_fixed_file_in_two():
    cfg, got = exam({"weak": 4.0, "strong": 0.0})
    m = R.measured(cfg, got, NEW)
    line, many = got[R.play_name("council", 1, "formula")], got[R.play_name("file", 1, "formula")]
    cell = m["tables"]["formula"]["tests"][1]
    assert line["names"] == [NEW, "new", "today", "rplus"] and many["names"] == ["new", "rplus"] and "today" not in many["names"]
    assert cell["best"] == R.minus(line, NEW, "today") and cell["best"].mean == pytest.approx(4.0)
    assert cell["fixed"] == R.through(line, many, NEW, "new", "rplus")
    assert cell["fixed"].mean == pytest.approx(R.minus(line, NEW, "new").mean + 1.0)
    assert not m["missing"] and len(m["turned"]) == 4
    # Without the plain file's own table there is no answer over the fixed file, so the table counts as not played.
    cfg, got = exam({"weak": 4.0}, drop=[R.play_name("file", 1, "formula")])
    assert R.measured(cfg, got, NEW)["missing"] == ["formula, test 1"]


def test_the_plain_file_gets_no_verdict_and_its_card_names_the_fixed_file():
    cfg, got = exam({"weak": 4.0})
    read = R.reading(cfg, got)
    assert read["rows"]["new"]["verdict"] == "only measures" and read["rows"][NEW]["verdict"] == "adopt"
    page = R.page(read)
    assert f"| {NEW} | adopt |" in page and "bb/100 over today's best (today)" in page and "bb/100 over the fixed file (rplus)" in page
    assert R.ledger(read).splitlines()[1].endswith(",today") and len(R.ledger(read).splitlines()) == 2


def test_who_may_have_another_best():
    cfg, _ = exam({"all": 0.0})

    def refused(change, words):
        c = json.loads(json.dumps(cfg))
        change(c)
        with pytest.raises(J.Refused) as e:
            J.check_config(c)
        assert words in str(e.value)

    refused(lambda c: c["rows"][NEW].update(best="new"), "a version is measured against today's best")            # the plain file is the easier one
    refused(lambda c: c["rows"][NEW].update(base="today"), "through:")                                            # it isn't at the plain file's tables
    refused(lambda c: c["rows"]["new"].update(fixed="cousin"), "through:")
    refused(lambda c: c["rows"]["new"].pop("measures"), "a version is measured against today's best")


ADOPTED = "**new-council is adopted.**"


@pytest.mark.parametrize("gains, more, words, never", [
    ({"weak": 4.0, "strong": 0.0}, {}, (ADOPTED, "It clearly beats today at the weak tables, twice on fresh cards", "becomes new with the next council, once the owner has said yes", "`TODAYS_COUNCIL`",
                                        "Nobody may call it stronger among strong ones"), ("Our best bot stays",)),
    ({"weak": 4.0, "strong": 2.0}, {}, (ADOPTED, "among strong files and at the weak tables"), ("Nobody may call it",)),
    # To be far ahead of the plain file isn't enough: level with today's council it is no better.
    ({"all": 0.0}, {"plain": {"weak": -12.8}}, ("isn't shown to be better.** It breaks no limit", "Our best bot stays today"), (ADOPTED,)),
    # One of the two tests isn't clear.
    ({"weak": (4.0, 0.5)}, {}, ("isn't shown to be better.**", "Our best bot stays today"), (ADOPTED,)),
    # The same with errors as large as two councils have there: the exam's word is "not yet", and by the plan it is a no.
    ({"weak": (4.0, 0.5)}, {"se": 0.6}, ("isn't shown to be better, though everything was played", "weak tables not settled", "By the plan that is a no. Our best bot stays today"), (ADOPTED,)),
    ({"weak": 4.0}, {"se": 0.6}, (ADOPTED,), ()),
    # It loses to today's council at one kind, however much it wins on average.
    ({"weak": 8.0, "amateur": -6.0}, {}, ("is refused.** It breaks a limit: amateur against today's best", "stays today"), (ADOPTED,)),
    ({"weak": 4.0, "strong": -2.0}, {}, ("is refused.**", "strong files against today's best"), (ADOPTED,)),
    ({"weak": 4.0, "stranger": -4.0, "outsider": -4.0, "rplus": 4.0, "cousin": 4.0}, {}, ("is refused.**", "strangers alone against today's best"), (ADOPTED,)),
    ({"weak": 4.0, "turned": -3.0}, {}, ("is refused.**", "among five of it"), (ADOPTED,)),
    # Level with today's council among strong files, but both far behind the plain file there: the fixed file sees it.
    ({"weak": 4.0}, {"plain": {"weak": 0.0, "strong": 4.0}}, ("is refused.**", "strong files against the fixed file"), (ADOPTED,)),
    ({"weak": 4.0}, {"attack": 30.0}, ("is refused.**", "attacker fcpa6"), (ADOPTED,)),
    ({"weak": 4.0}, {"pot": 1.0}, ("No answer: the exam itself can't be trusted",), (ADOPTED, "stays today")),
    ({"weak": 4.0}, {"drop": [R.turned_name("council", 2, "cousin")]}, ("No answer yet: not yet",), (ADOPTED, "though everything was played")),
])
def test_what_each_answer_means(kit, gains, more, words, never):
    said = " ".join(kit.outcome(*exam(gains, **more)))
    for w in words:
        assert w in said, said
    for w in never:
        assert w not in said, said


def test_what_each_council_adds(kit):
    said = kit.outcome(*exam({"weak": 4.0, "strong": 0.0}, plain=-12.0))[-1]
    lines = {x.split(" | ")[0].strip("| "): [c.strip(" |") for c in x.split(" | ")[1:]] for x in said.splitlines() if x.startswith("| ")}
    weak = lines["The three weak kinds"]
    assert [x.split(" ")[0] for x in weak] == ["+16.00", "+12.00", "+4.00"] and lines["Strong files"][2].startswith("+0.00") and "No verdict comes from this table" in said
    assert "not all played yet" in kit.outcome(*exam({"weak": 4.0}, drop=[R.play_name("council", 1, "learned")]))[-1]


# --- the second switch: a new plain file of ours ------------------------------------------------------------------

FILE = {"sits": "yes", "name": "longer", "file": "longer.bps", "bytes": "5", "sha256": "cd" * 32, "run": "longer-1", "owner on memory": "yes, for the file too"}
TOP = "longer-council"


PAGE = MC.NEW_FILE        # the one in this checkout, whatever stands on it


def test_the_page_of_the_new_file_as_it_stands_here_is_whole():
    """On "no" it is empty. On "yes" it makes a config that the machine takes, alone and with today's council, in three steps."""
    with open(PAGE, encoding="utf-8") as f:
        page = json.load(f)
    if page["sits"] == "no":
        assert page == NOBODY and MC.new_file_settings(page) is None
        return
    assert set(page) - {"cards"} == set(FILE)
    cfg = MC.two_councils(file=page)
    J.check_config(cfg)
    row = cfg["rows"][f"{page['name']}-council"]
    assert cfg["files"][page["name"]]["file"] == page["file"] and row["three_steps"] == "big-tree" and row["seats"] == ["big-tree"]


def test_the_new_file_is_off_and_changes_nothing(kit):
    cfg = kit.config()
    assert MC.new_file_settings() is None and set(cfg["agents"]) >= {NEW, TODAY} and J.BEST_FILE not in cfg and cfg == json.loads(json.dumps(MC.two_councils(made_up=json.load(open(MC.NEW_COUNCIL)))))


@pytest.mark.parametrize("both", [False, True])
def test_the_new_file_sits_alone_against_the_plain_file_and_with_todays_council_against_todays_bot(both):
    cfg = MC.two_councils(made_up=WORDS if both else None, file=FILE)
    J.check_config(cfg)
    rows = {n: R.row_config(cfg, n) for n in cfg["rows"]}
    assert [n for n, r in rows.items() if r["version"]] == ([NEW] if both else []) + ["longer", TOP]
    a, b = rows["longer"], rows[TOP]
    assert (a["best"], a["fixed"], a["through"], a["sessions"], a["attack"]) == ("big-tree", "r-plus", None, MC.FULL, True) and a["plain"]
    assert (b["best"], b["fixed"], b["through"], b["base"], b["br6"]) == (TODAY, "r-plus", "longer", "longer", MC.NOT_A_FILE)
    # Both bots with a council have the same one, so only the file lies between them.
    assert cfg["agents"][TOP] == cfg["agents"][TODAY].replace("{big-tree}", "{longer}") and MC.todays_council()["options"] in cfg["agents"][TOP]
    groups = {n: g["arms"] for n, g in J.groups(cfg).items() if n in ("file", "council")}
    assert groups == ({"file": ["big-tree", "longer", "r-plus"], "council": [NEW, TOP, "big-tree", TODAY, "r-plus", "longer"]} if both else
                      {"file": ["longer", "big-tree", "r-plus"], "council": [TOP, "longer", TODAY, "r-plus", "big-tree"]})
    # Against today's best it is read in three steps, through both plain files, and nobody else is.
    assert {n: (r["three_steps"], r["seats"]) for n, r in rows.items() if r["three_steps"] or r["seats"]} == {TOP: ("big-tree", ["big-tree"])}
    assert a["sessions"]["weak"] == 18000 and b["sessions"] == (MC.THREE_COUNCILS if both else MC.TWO_COUNCILS)
    said = " ".join(b["beside"])
    assert "**This card can't say that longer is a better file.**" in said and "yes, for the file too" in said and "None" not in said
    assert "read in three steps" in said and "plus what longer alone wins over big-tree alone, minus what the council adds to big-tree" in said
    # wide-T is measured against the fixed file. The card says so if the two read tiny bets differently, and only then.
    reads = [cfg["files"][n]["read"] for n in ("longer", "r-plus")]
    assert ("**Passing wide-T says little here.**" in " ".join(a["beside"])) == (reads[0] != reads[1])
    assert "about 57 less" in MC.other_reading("longer", "big-tree")


@pytest.mark.parametrize("both", [False, True])
def test_our_best_file_and_the_new_one_read_tiny_bets_as_our_best_bot_does(both):
    cfg = MC.two_councils(made_up=WORDS if both else None, file=FILE)
    reads = {n: f["read"] for n, f in cfg["files"].items()}
    assert reads.pop("big-tree") == reads.pop("longer") == MC.READ_NOW == MC.READ + "+tiny-first" and set(reads.values()) == {MC.READ} and set(reads) == {"r-plus", "r4", "second"}
    assert {t["read"] for t in cfg["trained"].values()} == {MC.READ}
    # The page of our best bot says the same, and the exams before that day keep their reading.
    with open(os.path.join(J.ROOT, "docs", "research", "runs", "council", "FROZEN_TINY_FIRST.md"), encoding="utf-8") as f:
        assert f"&read={MC.READ_NOW}&map=1&" in f.read()
    assert MC.our_files()["big-tree"]["read"] == MC.READ


def test_no_other_version_is_measured_against_the_plain_file():
    def refused(change, words):
        cfg = json.loads(json.dumps(MC.two_councils(made_up=WORDS, file=FILE)))
        change(cfg)
        with pytest.raises(J.Refused, match=words):
            J.check_config(cfg)

    measured = "a version is measured against today's best"
    refused(lambda c: c["rows"][TOP].update(best="big-tree"), measured)        # the council would win for the file
    refused(lambda c: c["rows"][NEW].update(best="big-tree"), measured)
    refused(lambda c: c["rows"]["longer"].update(best="r4"), measured)
    refused(lambda c: c.pop(J.BEST_FILE), measured)
    refused(lambda c: c.update({J.BEST_FILE: "r4"}), "the plain file under today's best")
    refused(lambda c: c.update({J.BEST_FILE: "nobody"}), "the plain file under today's best")
    refused(lambda c: c["rows"][TOP].update(base="big-tree"), "through:")


@pytest.mark.parametrize("change, words", [
    *(({k: " "}, f"{k} still empty") for k in FILE if k != "sits"), ({"sits": "maybe"}, "sits is yes or no"), ({"name": "big-tree"}, "not a file we have"), ({"bytes": "5e3"}, "the whole sha256"),
    ({"sha256": "cd"}, "the whole sha256"), ({"more": "x"}, "it has sits, name")])
def test_no_config_while_the_files_page_isnt_whole(change, words):
    with pytest.raises(SystemExit) as e:
        MC.two_councils(made_up=WORDS, file={**FILE, **change})
    assert words in str(e.value)


def whole(levels, *, both=True, se=0.3, attacks={}):
    """A sound exam with the real config. ``levels``: how much an agent truly wins, by part or for ``all``."""
    cfg = json.loads(json.dumps(MC.two_councils(made_up=WORDS if both else None, file=FILE)))
    levels = {"thinker": {"strong": -3.0}, "big-pot": {"all": -24.0}, "likeliest": {}, **levels}
    got = {}
    for x in J.plays(cfg):
        side = -1 if x["part"] == "turned" else 1
        at = [side * (levels.get(a, {}).get(x["part"], levels.get(a, {}).get("all", 0.0))) for a in x["arms"]]
        same = [cfg["agents"][a] for a in x["arms"]]
        got[J.result_name(x)] = {
            "names": x["arms"], "sessions": x["sessions"], "hands": 300, "seed": cfg["seeds"]["test"][x["test"] - 1], "stream": x["stream"], "illegal": [0] * len(at),
            "arms": [M.sums(v, 0.4, x["sessions"]) for v in at],
            "minus": [{"a": i, "b": k, "sums": M.sums(at[i] - at[k], 0.0 if same[i] == same[k] else se, x["sessions"])} for i in range(len(at)) for k in range(i + 1, len(at))],
            **({"kept": M.kept(at, se, x["sessions"])} if x["group"] in cfg["keep"] else {})}
    for a in J.attacked(cfg):
        for s in R.LIMITS:
            M.attacked(cfg, s, a, attacks.get(a, 0.0), 40.0, got)
    for who in J.answered(cfg):
        got[R.br6_name(who)] = {"value": 260.0 if who in ("likeliest", "cut") else 5.0, "se": 0.4}
    got["exam-sources.json"] = {"trees": {**dict.fromkeys(cfg["files"], "lean"), "big-tree": "mwi", "longer": "mwi"}}
    k = cfg["known"]
    got[R.attack_name(k["setting"], k["agent"], 0, True)], got[R.attack_name(k["setting"], k["fixed"], 0, True)] = {"deals": [1.27, -1.27]}, {"deals": [0.0, 0.0]}
    return cfg, got


BETTER, FROM_BOT, BOT = "**longer is a better file than big-tree.**", "**With today's council longer clearly beats our best bot", f"Our best bot stays {TODAY}"
V0 = {"weak": 12.8}


@pytest.mark.parametrize("levels, more, words, never", [
    # The file is no better, and with a council it is far ahead of the plain big-tree at the weak tables. Nothing here may call that a win of the file.
    ({TODAY: V0, TOP: V0}, {}, ("**longer isn't shown to be a better file than big-tree:**", "With today's council it is not shown to beat our best bot", BOT), (BETTER, FROM_BOT)),
    ({TODAY: V0, TOP: {"weak": 14.8, "strong": 1.5}, "longer": {"weak": 2.0, "strong": 1.5}}, {}, (BETTER, "at the weak tables, twice", FROM_BOT, "once BR6 was read in the file's own tree"), (BOT,)),
    ({TODAY: V0, TOP: V0, "longer": {"weak": 2.0}}, {}, (BETTER, "is not shown to beat our best bot", BOT), (FROM_BOT,)),
    ({TODAY: V0, TOP: {"weak": 15.8}}, {}, ("isn't shown to be a better file", FROM_BOT, "Nobody may say that longer is the better file."), (BETTER, BOT)),
    ({TODAY: V0, TOP: {"weak": 15.8}, "longer": {"strong": -2.0}}, {}, ("**longer is refused.** Alone it breaks a limit: strong files against today's best file", "**So it stays out.**", BOT), (BETTER, FROM_BOT)),
    ({TODAY: V0, TOP: {"weak": 15.8}, "longer": {"weak": 2.0}}, {"attacks": {"longer": 30.0}}, ("**longer is refused.**", "attacker fcpa6", "**So it stays out.**"), (BETTER, FROM_BOT)),
    ({TODAY: V0, TOP: {"weak": 15.8}, "longer": {"weak": 2.0}, NEW: {"weak": 17.0}}, {}, (ADOPTED, BETTER, FROM_BOT, "**Both beat today's best bot.", "with the next council never played"), ()),
])
def test_only_its_own_row_says_that_the_file_is_better(levels, more, words, never):
    kit = load("prepare")
    for both in (True, False):
        if NEW in levels and not both:
            continue
        lines = kit.outcome(*whole(levels, both=both, **more))
        councils = next((i + 1 for i, x in enumerate(lines) if x.startswith("**What each council adds")), 0)     # the next council's own part comes first
        said = " ".join(lines if NEW in levels else lines[councils:])
        assert (councils > 0) == both and (ADOPTED in " ".join(lines)) == (NEW in levels) and "\u2014" not in said
        for w in words:
            assert w in said, said
        for w in never:
            assert w not in said, said


def test_the_new_files_launch_steps(kit, tmp_path, monkeypatch):
    monkeypatch.setattr(MC, "NEW_FILE", str(tmp_path / "new_file.json"))
    (tmp_path / "new_file.json").write_text(json.dumps(FILE))
    with open(MC.NEW_COUNCIL, "w", encoding="utf-8") as f:                    # the next council's page may say no then
        json.dump(dict.fromkeys(WORDS, "") | {"council": "no"}, f)
    assert kit.settings(str(tmp_path)) == "ready"
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    assert NEW not in cfg["rows"] and got["REUSE_ARTIFACTS"].endswith(",longer-1:longer.bps") and "None" not in cfg["about"]
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    monkeypatch.setattr(kit.subprocess, "run", lambda cmd, **_: kit.subprocess.CompletedProcess(cmd, 0, "abc1234\n" if cmd[1] == "log" else "", ""))
    assert kit.sources(str(tmp_path)) == "sources match: commit abc1234. The new file longer (longer.bps) sits too, alone and with today's council."


# The council's own reader (council/next_version/council_1/read.py), as far as the kit asks it.
READER = """import types
TODAY, CALLED = "V0", {"formula": "formula", "folk": "real people"}
sums = types.SimpleNamespace(fig=lambda v: (sum(v) / len(v), 1.5), safe=lambda rows: max(m + 1.96 * e for m, e, _ in rows) < 5)
show = lambda x, n=1: f"{x[0]:+.{n}f} ± {x[1]:.{n}f}"
page = lambda folder: "# council-1\\n\\n" + open(folder + "/said").read() + "\\n\\n| more |"
prices = lambda folder: {n: {"words": w, "price": p, "attackers": {"fcpa6": {"loses": [0.4, 0.05]}, "trap6": {"loses": [0.3, 0.04]}}} for n, w, p in FORMS}
tricks = lambda folder, form, name: [(1.6, 0.1, "limped 5 hands"), (1.0, 0.9, "called 3 hands"), (-2.0, 0.2, "limped 20 hands")] + [(9.0, 1.0, "it is out")] * (name == "out")
def exam_kinds(folder, names):      # a form that is out has no rows
    assert names == [n for n, *_ in FORMS if n != "out"]
    return ({n: {"formula": [9.0, 7.0], "amateur": [2.0, 3.0]} for n in names[1:]}, 0)
fresh = lambda folder, names: ({} if "out" not in names else None, 0)
by_table = lambda at, a, b, what: {"formula": (16.0, 4.0), "folk": (12.0, 2.0)}
"""


@pytest.mark.parametrize("job, who, price, new, label", [("council-1", "V1", "0.15", "&agree=off&bluffs=off", "never adds a bluff"), ("council-1", "V1b", "0.2", "&agree=off&bluffs=agree", "only if all four agree"), ("council-2", "V1b", "0.2", "&agree=off&bluffs=agree", "only if all four agree"),
                                                    ("council-2", "V2", "0.11", "&agree=off&calls=off", "Today's council with agree=off&calls=off."),
                                                    ("council-2", "V2", "0.17", "&agree=off&bluffs=agree&debts=on", "all four agree on it. The account of what"),
                                                    ("council-2", "V2", "0.19", "&agree=off&bluffs=agree&kinds=GTDRP&credit=5&" + SHY, "only if all five agree on it. The account starts with 5 big blinds instead of 7.5. The fifth kind are")])
def test_the_page_is_filled_from_the_councils_own_job(kit, tmp_path, monkeypatch, job, who, price, new, label):
    words = "&".join(f"{k}={v}" for k, v in dict(x.split("=", 1) for x in (MC.todays_council()["options"] + new).split("&")).items()).replace("pays=0.06", f"pays={price}")
    (tmp_path / job).mkdir()
    (tmp_path / job / "read.py").write_text(READER + f"FORMS = [('V0', '', 0.06), ('out', 'x', 0.5), ({who!r}, {words!r}, {price})]\n")
    (tmp_path / "after-price--price.json").write_text(json.dumps({n: {"plans": []} if job == "council-2" else {} for n in ("V0", "V1b", who)}))      # the results themselves say whose they are
    monkeypatch.setattr(kit, "JOBS", {job: str(tmp_path / job)})
    (tmp_path / "agent.rs").write_text('/// `bluffs=on|agree|off`\nconst WEIGHED: [&str; 7] = ["agree", "bluffs", "folds", "calls", "weak", "debts", "shy"];\n')
    blank = {**dict.fromkeys(WORDS, ""), "council": "no", "sealed people first": "no", "council's code": kit.code(), "owner on memory": "yes, 25 December"}

    def page(x=None):
        if x is not None:
            with open(MC.NEW_COUNCIL, "w", encoding="utf-8") as f:
                json.dump(x, f)
        with open(MC.NEW_COUNCIL, encoding="utf-8") as f:
            return json.load(f)

    page(blank)
    for said in ("**STOP: today's council stays, and the sealed people stay shut.** It is out.", "**No answer yet.** Missing: Fresh weak tables."):
        (tmp_path / "said").write_text(said)
        assert kit.fill(str(tmp_path)) == said + " Nothing is written." and page() == blank
    (tmp_path / "said").write_text(f"**GO ON: {who} (`{words}`) passes the price.** The exam would see it, with a chance of 0.88.")
    said = kit.fill(str(tmp_path))
    assert said.startswith(f"{who} is on the page: {words}\n") and "Still empty: nothing" in said and "already holds a council" in kit.fill(str(tmp_path))
    x = page()
    assert x["options"] == words and label in x["label"] and x["fakes weakness"] == "+1.00 ± 0.90" and x["how"] == "called 3 hands"        # the one that could be worth the most
    assert x["strikes"].endswith(f"fcpa6 +0.400 ± 0.050, trap6 +0.300 ± 0.040. An open hand costs a faker {5 * float(price):.2f}.")
    assert x["own tests"].startswith(f"{job}, on the real file") and "formula +8.0 ± 1.5, amateur +2.5 ± 1.5" in x["own tests"] and "real people +12.0 ± 2.0" in x["own tests"]
    # The page is whole: the kit makes its config from it, with the council's very words.
    assert kit.config()["agents"][NEW] == "council:{big-tree}&map=1&" + words
    assert (x["council's code"], x["owner on memory"], x["sealed people first"], x["word on them"]) == (kit.code(), "yes, 25 December", "no", "")
    # The manager's word on the sealed people is typed, never made up, and it names the commit.
    for word in ("", "yes, go"):
        with pytest.raises(SystemExit, match="no sealed seed without the manager's word"):
            kit.people(word)
        assert page() == x
    word = f"the manager, 25 December, 15:25 UTC: the version frozen in {x['frozen in']}"
    assert kit.people(word).endswith(word) and page() == {**x, "sealed people first": "yes", "word on them": word} and kit.config()[MC.P.SECTION]["word"] == word


# --- the launch's small steps --------------------------------------------------------------------------------

def test_the_settings_and_the_files(kit, tmp_path, monkeypatch):
    assert kit.settings(str(tmp_path)) == "ready" and "already exists" in kit.settings(str(tmp_path))
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    assert (got["PROJECT"], got["RUN_NAME"]) == ("p", "exam-fourth-1") and got["BUDGET_USD"] == "4.50" and got["TRAINER_PYTHON_MODULE"] == "tools.exam.job" and got["TRAINER_CONFIG"] == str(tmp_path / kit.CONFIG)
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    changed, size = [], {f["file"]: f["bytes"] for f in cfg["files"].values()}

    def run(cmd, **_):
        if cmd[0] == "git":
            out = "abc1234" if cmd[1] == "log" else "\n".join(f"?? {x}" for x in changed if any(x.startswith(p) for p in cmd[4:]))
        else:
            out = f"  {size.get(cmd[4].rsplit('/', 1)[1], 7)}  2026-12-25T00:00:00Z  {cmd[4]}"
        return kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.subprocess, "run", run)
    assert kit.files(str(tmp_path)).endswith("all 6 files are there") and "secret" not in kit.files(str(tmp_path))
    size["strategy-1024000000.bps"] = 5
    assert kit.files(str(tmp_path)).endswith("1 WRONG: stop")
    assert kit.sources(str(tmp_path)).startswith("sources match: commit abc1234. The next council, frozen in abcdef0, sits against today's: kinds=GTDR")
    changed.append("engine/crates/council/src/agent.rs")
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"
    changed[:] = [os.path.relpath(MC.NEW_COUNCIL, kit.ROOT)]
    assert kit.sources(str(tmp_path)) == "settings.json ISN'T COMMITTED: stop"
    changed.clear()
    monkeypatch.setattr(kit, "code", lambda: "f" * 16)
    assert "THE COUNCIL'S CODE IS ANOTHER ONE" in kit.sources(str(tmp_path))
    write(kit, options=STAND_IN.replace("0.15", "0.16"))        # the page has changed since the config was made
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def test_the_sealed_people_first(kit, tmp_path, monkeypatch):
    """Off, the config and the settings are the exam's own. On, the exam in the config is the same one, and the machine starts the small step before it."""
    plain = kit.config()
    assert MC.P.SECTION not in plain and "tools/exam/people_first.py" not in plain["python"]
    write(kit, **YES)
    cfg = kit.config()
    J.check_config(cfg)
    x = cfg.pop(MC.P.SECTION)
    assert x == {"versions": {"today": TODAY, "chosen": NEW, "plain": "big-tree"}, "word": YES["word on them"], "frozen in": "abcdef0"}
    more = {k: v for k, v in cfg["python"].items() if k not in plain["python"]}
    assert set(more) == {"tools/exam/people_first.py", "tools/council/sealed.py"} and all(os.path.isfile(os.path.join(J.ROOT, p)) and J.SHA.match(s) for p, s in more.items())
    said = cfg["rows"][NEW]["beside"].pop(6)
    assert "sealed people were played on the same machine before" in said and {**cfg, "python": plain["python"]} == plain
    assert kit.settings(str(tmp_path)) == "ready"
    env = tmp_path / kit.SETTINGS
    assert env.read_text().count("TRAINER_PYTHON_MODULE=tools.exam.people_first\n") == 1 and "tools.exam.job" not in env.read_text()
    assert env.read_text().count("BUDGET_USD=5.00\n") == env.read_text().count("BUDGET_USD=") == 1
    monkeypatch.setattr(kit.subprocess, "run", lambda cmd, **_: kit.subprocess.CompletedProcess(cmd, 0, "abc1234\n" if cmd[1] == "log" else "\n", ""))
    assert kit.sources(str(tmp_path)).endswith("THE SEALED PEOPLE ARE OPENED FIRST, once and for good, by this word: " + YES["word on them"])
    # The exam's job alone would start without the people, so such a pair of files is stopped before it costs anything.
    env.write_text(env.read_text().replace("tools.exam.people_first", "tools.exam.job"))
    assert "starts another program than this config asks for: stop" in kit.sources(str(tmp_path))
    # A no there would stop a new file's exam too.
    with pytest.raises(SystemExit, match="One of the two has to be off"):
        MC.two_councils(made_up={**WORDS, **YES}, file=FILE)


def test_the_answer_when_the_sealed_people_come_first(kit):
    cfg, got = exam({"weak": 4.0})
    cfg[MC.P.SECTION] = {}
    said = kit.whole_page(cfg, {})
    assert "The sealed people aren't read yet" in said and f"stays {cfg['best']}" in said and "# The exam: " not in said
    no = {MC.P.ANSWER: {"passes": False, "page": "**It does not pass:** x"}}
    said = kit.whole_page(cfg, no)
    assert said.startswith("# The sealed people, before the exam") and MC.P.NO in said and "refused" in said and "still unused" in said and "adopted" not in said
    said = kit.whole_page(cfg, {**got, MC.P.ANSWER: {"passes": True, "page": "**It passes:** x"}})
    assert said.startswith("# The sealed people, before the exam") and ADOPTED in said and "# The exam: " in said


def test_the_cloud_settings_are_whole(kit):
    from tools.cloud import settings as cloud
    s = cloud.load(os.path.join(FOLDER, kit.EXAMPLE), environ={}, require_file=True)
    assert (s.RUN_NAME, s.MACHINE_TYPE, s.PROVISIONING) == ("exam-fourth-1", "c4a-highcpu-64", "SPOT") and float(s.BUDGET_USD) <= 5


def small_files(tmp_path):
    for n in ("one", "half", "mid", "two", "wide", "mwi", "mwi2"):
        (tmp_path / f"{n}.bps").write_text(n)
    for k in ("k10", "k200", "own"):
        (tmp_path / k).mkdir()
        for a in J.ABS:
            (tmp_path / k / a).write_text(k + a)
    (tmp_path / "known.json").write_text(json.dumps({"setting": "fcpa6", "agent": "mid", "fixed": "one", "deals": 4000, "seed": 1316657, "mean": "+0.00", "se": "1.00", "source": "x"}))
    return str(tmp_path)


def test_the_small_whole_run_has_the_exams_shape(tmp_path):
    """The small run's config, from made-up files: the same rows, arms and reading as the real one, only smaller."""
    small_files(tmp_path)
    dry = load("dry_run")
    cfg, real = dry.config(str(tmp_path)), MC.two_councils(made_up=WORDS)
    J.check_config(cfg)
    assert cfg[MC.P.SECTION]["practice"]["seed"] == 1317850 and MC.P.section(cfg)       # the step before the exam, at open tables
    assert (cfg["best"], cfg["fixed"]) == (TODAY, "one") and set(cfg["seeds"]["test"]) == {1316654, 1316655} and set(cfg["rows"]) == set(real["rows"])
    arms = [{n: [a.replace("r-plus", "one") for a in g["arms"]] for n, g in J.groups(c).items() if n != "thinker"} for c in (cfg, real)]
    assert arms[0] == arms[1] and {n: J.attacked(cfg).get(n) for n in J.attacked(real)} == dict.fromkeys(J.attacked(real), "one")
    a, b = (R.row_config(c, NEW) for c in (cfg, real))
    assert all(a[k] == b[k] for k in ("through", "base", "best", "group", "br6", "attack")) and cfg["last"] == real["last"]
    # The same with the second switch on.
    cfg, real = dry.config(str(tmp_path), "", "mwi2.bps"), MC.two_councils(made_up=WORDS, file={**FILE, "name": "newer"})
    J.check_config(cfg)
    assert set(cfg["rows"]) == set(real["rows"]) and cfg[J.BEST_FILE] == "big-tree" and cfg["files"]["newer"]["file"] == "mwi2.bps"
    arms = [{n: [a.replace("r-plus", "one") for a in g["arms"]] for n, g in J.groups(c).items() if n != "thinker"} for c in (cfg, real)]
    assert arms[0] == arms[1] and set(J.attacked(cfg)) == set(J.attacked(real))


def test_the_small_whole_run_with_a_new_file_and_no_next_council(tmp_path):
    """The exam whose page of the next council says no: only the new file, alone and with today's council, and nobody opens people first."""
    dry, out = load("dry_run"), str(tmp_path / "out.json")
    folder, real = small_files(tmp_path), MC.two_councils(file={**FILE, "name": "newer"})
    cfg = dry.config(folder, "", "mwi2.bps", council=False)
    J.check_config(cfg)
    assert set(cfg["rows"]) == set(real["rows"]) and not {NEW, "big-tree"} & set(cfg["rows"]) and NEW not in cfg["agents"]
    assert MC.P.SECTION not in cfg and dry.prepare.module(cfg) == dry.prepare.module(real) == "tools.exam.job"
    assert (cfg["best"], cfg[J.BEST_FILE], cfg["fixed"]) == (TODAY, "big-tree", "one") and all(cfg[k] == real[k] for k in ("last", "keep", "same cards", J.BEST_FILE))
    arms = [{n: [a.replace("r-plus", "one") for a in g["arms"]] for n, g in J.groups(c).items() if n != "thinker"} for c in (cfg, real)]
    assert arms[0] == arms[1] and set(J.attacked(cfg)) == set(J.attacked(real))
    for n in ("newer", "newer-council"):
        a, b = (R.row_config(c, n) for c in (cfg, real))
        assert all(a[k] == b[k] for k in ("through", "base", "best", "group", "br6", "attack", "plain", "version", "three_steps", "seats"))
    assert {n: a for n, a in cfg["agents"].items() if "council" in n} == {n: a for n, a in real["agents"].items() if "council" in n}
    # The same from the command line.
    subprocess.run([sys.executable, dry.__file__, "file", folder, out, "mwi2.bps"], check=True, cwd=J.ROOT)
    with open(out, encoding="utf-8") as f:
        assert json.load(f) == json.loads(json.dumps(cfg))
    assert dry.prepare.new_file(cfg) == "newer"
    with pytest.raises(SystemExit, match="a new file has to sit"):
        dry.config(folder, council=False)
    # With card tables of its own.
    subprocess.run([sys.executable, dry.__file__, "file", folder, out, "mwi2.bps:own"], check=True, cwd=J.ROOT)
    with open(out, encoding="utf-8") as f:
        own = json.load(f)
    J.check_config(own)
    assert own["files"]["newer"] == {**cfg["files"]["newer"], "cards": "own"} and own["cards"] == {**cfg["cards"], "own": {"dir": os.path.join(folder, "own"), "files": {
        a: MC.sha256_of(os.path.join(folder, "own", a)) for a in J.ABS}}} and own["files"]["big-tree"] == cfg["files"]["big-tree"]
    assert own["strangers"] == ["big-tree", *cfg["strangers"]] and {k: v for k, v in own.items() if k not in ("files", "cards", "strangers")} == {
        k: v for k, v in json.loads(json.dumps(cfg)).items() if k not in ("files", "cards", "strangers")}


def test_every_seat_of_a_file_with_card_tables_of_its_own_plays_with_them(tmp_path):
    """A new file may have 1,000 / 550 / 200 card groups (docs/research/runs/next_tree/one_tree/LAUNCH.md, part F). Every command of the exam is looked at: alone, under the council, among five
    others and alone among five of it, and against the attackers. The new file always comes with its own tables, and every other file with those it was trained with, in the same command too."""
    cfg, plain = (json.loads(json.dumps(MC.two_councils(file={**FILE, **x}))) for x in ({"cards": "k200-flopturn"}, {}))
    J.check_config(cfg)
    assert {k: v for k, v in cfg.items() if k not in ("files", "cards", "strangers")} == {k: v for k, v in plain.items() if k not in ("files", "cards", "strangers")}       # no size, no limit, no seat
    assert cfg["files"] == {**plain["files"], "longer": {**plain["files"]["longer"], "cards": "k200-flopturn"}} and set(cfg["cards"]) == {*plain["cards"], "k200-flopturn"}
    at = {n: x["dir"].rsplit("/", 1)[1] for n, x in cfg["cards"].items()}
    assert at["k200-flopturn"] == "k200-flopturn"
    job, seen = J.Job(cfg, str(tmp_path), text="", bins=str(tmp_path)), {}
    played = {J.result_name(x): job.table(x, 1) for x in J.plays(cfg)}

    def asked(todo, **_):
        played.update(todo)
        raise J.Failed("only the commands are looked at")
    job.run_all = asked
    with pytest.raises(J.Failed, match="only the commands"):
        job.attack({R.attack_name(s, a, 0): (s, a, x["fixed"], 0, 34, 1) for s in cfg["attack"] for a, x in J.attacked_rows(cfg).items()})
    for name, cmd in played.items():
        for path, cards in re.findall(r"([^:,|]*\.bps)\?tables=([^&,|]*)", " ".join(map(str, cmd))):
            seen.setdefault(path.rsplit("/", 1)[1], {}).setdefault(cards.rsplit("/", 1)[1], set()).add(name)
    ours = {f["file"]: at[f["cards"]] for f in cfg["files"].values()}
    assert {f: set(x) for f, x in seen.items() if f in ours} == {f: {c} for f, c in ours.items() if f in seen} and {"longer.bps", cfg["files"]["big-tree"]["file"], cfg["files"]["r-plus"]["file"]} <= set(seen)
    # The new file really stands in all of these.
    mine, tables = seen["longer.bps"]["k200-flopturn"], tuple(f"exam-{part}-{g}-" for part in ("play", "turned") for g in ("council", "file"))
    assert {n for n in mine if n.startswith(tables)} == {n for n in played if n.startswith(tables)} and all(any(n.startswith(t) for n in mine) for t in tables)
    assert {n.removesuffix(".json") for n in mine if "attack" in n} == {R.attack_name(s, a, 0).removesuffix(".json") for s in cfg["attack"] for a in ("longer", TOP)}


def test_the_chances_page_plays_the_real_exam():
    m = load("chances")
    rng = m.random.Random(1)
    c = m.chances(8.0, 0.0, 60, rng)
    assert c["adopt"] > 0.6 and c["wins"] == 1
    assert m.chances(8.0, -3.0, 40, rng)["adopt"] == 0 and m.chances(0.0, 0.0, 60, rng)["adopt"] < 0.1
    # An attacker or a kind of weak player where it loses stops it, whatever the mean.
    assert m.chances({"formula": 30, "amateur": -6, "learned": 4}, 0.0, 40, rng)["adopt"] == 0
    # The launch's own rule: figures by kind with their errors, and more sessions at one kind.
    lab = {"formula": (8.8, 2.1), "amateur": (-2.1, 2.1), "learned": (11.6, 2.1)}
    exact, unsure = m.by_kind(lab, 150, rng)
    assert exact < 0.1 < unsure < 0.5 and m.by_kind({k: (6.0, 0.5) for k in lab}, 60, rng)[1] > 0.8
    assert m.kinds_of(["formula=+8.8±2.1", "amateur=-2.1±2.1", "learned=+11.6±2.1"]) == lab
    with pytest.raises(SystemExit, match="each of the three weak kinds once"):
        m.kinds_of(["formula=+8.8±2.1"])
    # A council that plays further away from today's: a loss among strong files with its error, and wider spreads. They count, and only while they are asked for.
    six, was = {k: (6.0, 1.0) for k in lab}, dict(m.APART)
    kinds, strong, apart = m.further([*(f"{k}=+6±1" for k in lab), "strong=-0.1±0.05", "strong-apart=14", "weak-apart=55"])
    assert m.kinds_of(kinds) == six and strong == (-0.1, 0.05) and apart == {"strong": 14, "weak": 55} and m.further(["strong=-0.2"])[1] == (-0.2, 0)
    with m.spread(apart):
        assert m.APART["strong"] == 14 and m.APART["turned"] == 18 and {m.APART[k] for k in lab} == {55}
        wide = m.by_kind(six, 300, rng, {}, strong)[1]
    assert m.APART == was and m.by_kind(six, 300, rng)[1] > 0.9 and 0.1 < wide < 0.6 and m.by_kind(six, 200, rng, {}, (-0.6, 0.1))[1] < 0.2
    level = {"formula": 8.8, "amateur": 0.0, "learned": 11.6}
    assert m.chances(level, 0.0, 200, rng, {**m.sizes(), "amateur": 5400})["adopt"] > m.chances(level, 0.0, 200, rng)["adopt"] and m.more_at_one_kind(3600) == pytest.approx(9.75)
    # The sizes that the page prices are the ones the exam plays, and it stays under three hours and its cap.
    assert m.sizes() == MC.two_councils(made_up=WORDS)["rows"][NEW]["sessions"]
    whole = sum(m.minutes(m.sizes()).values())
    with open(os.path.join(FOLDER, "cloud-exam-fourth.env.example"), encoding="utf-8") as f:
        cap = float(next(x for x in f if x.startswith("BUDGET_USD=")).split("=")[1])
    assert whole < 180 and (whole + 15) / 60 * m.PRICE < cap <= 5
    # With the second switch on it does too, with and without the next council.
    assert MC.two_councils(made_up=WORDS, file=FILE)["rows"][TOP]["sessions"] == MC.THREE_COUNCILS
    for n, councils in ((m.sizes(), 2), (MC.THREE_COUNCILS, 3)):
        whole = sum(m.minutes(n, councils=councils).values()) + sum(m.NEW_FILE.values())
        assert whole < 180 and (whole + 15) / 60 * m.PRICE < cap
        # The new file alone also if the bucket is as slow as it ever was. With the next council beside it 13 minutes of room are left then (PLAN.md).
        assert (whole + m.FETCH + (15 if councils == 2 else 13)) / 60 * m.PRICE < cap

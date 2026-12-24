"""The outside bot's file as a version (docs/research/runs/exam/outside/): who is a stranger to it, its settings, its config, its kit."""
import importlib.util
import json
import math
import os
import random

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M
from tools.exam.tests.test_job import GOOD, Lab

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "outside")
OPTIONS = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat"
PAGE = {"options": OPTIONS, "frozen in": "abc1234", "label": "made up", "fakes weakness": "+10.0 ± 0.5", "how": "made up"}
RIVER = {"options": "streets=river&iters=400/300/1000", "frozen in": "def5678", "label": "made up", "speed": "made up", "attackers": "made up"}
MADE_UP = {"versions": {"b": "yes", "b-council": PAGE, "r4-river": RIVER},
           "no stored answer": MC.OWN_RULE, "owner on the file": "yes, 24 December", "owner on memory": "yes, 24 December", "owner on two steps": ""}


def without(*names, **more):
    """The settings with some versions switched off, and everything that only they need left blank."""
    x = json.loads(json.dumps({**MADE_UP, **more}))
    for n in names:
        x["versions"][n] = MC.OUT
    if "b-council" in names:
        x["owner on memory"] = ""
        if "b" in names:
            x["no stored answer"] = x["owner on the file"] = ""
    return x


def program(name):
    spec = importlib.util.spec_from_file_location(f"exam_outside_{name}", os.path.join(FOLDER, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def refused(x):
    with pytest.raises(SystemExit) as e:
        MC.outside(made_up=x)
    return str(e.value)


def changed(where, name, value):
    x = json.loads(json.dumps(MADE_UP))
    x[where][name] = value
    return x


def test_no_config_while_a_setting_is_empty(tmp_path, monkeypatch):
    assert "may be our base it can't sit" in refused({**MADE_UP, "owner on the file": " "})
    assert "no stored answer is still empty" in refused({**MADE_UP, "no stored answer": " "})
    assert "one option as name=value" in refused({**MADE_UP, "no stored answer": "ask r4"})
    assert "owner on memory" in refused({**MADE_UP, "owner on memory": ""})
    for n in ("b", "b-council", "r4-river"):
        assert f"versions, {n} is still empty" in refused(changed("versions", n, ""))
    for n, page in (("b-council", PAGE), ("r4-river", RIVER)):
        assert "isn't a page in this folder" in refused(changed("versions", n, "nowhere.json")) and "isn't a page in this folder" in refused(changed("versions", n, "../exam/PLAN.md"))
        for one in page:
            assert f"{n}'s frozen page: {one} still empty" in refused(changed("versions", n, {**page, one: ""}))
        assert f"{n}'s frozen page has options, " in refused(changed("versions", n, {**page, "more": "x"}))
    assert "at least one" in refused(without("b", "b-council", "r4-river")) and "b is yes or no" in refused(changed("versions", "b", "maybe"))
    monkeypatch.setattr(MC, "GUEST", str(tmp_path / "settings.json"))
    (tmp_path / "settings.json").write_text("{}")
    with pytest.raises(SystemExit, match="it has versions, no stored answer"):
        MC.main(["outside", str(tmp_path / "out.json")])
    assert not (tmp_path / "out.json").exists()


def test_a_version_is_swapped_by_one_line():
    for n, page, new, name in (("b-council", PAGE, OPTIONS + "&pays=0.06&credit=7.5", "council:plcp:{b}&map=1&"), ("r4-river", RIVER, "streets=river", "search6:{r4}&map=1&")):
        cfg = MC.outside(made_up=changed("versions", n, {**page, "options": new}))
        assert cfg["agents"][n] == name + new
        J.check_config(json.loads(json.dumps(cfg)))
        for bad in ("&limit=250", "&clock-ms=100"):
            assert bad[1:] in refused(changed("versions", n, {**page, "options": new + bad}))
    # Another street would need leaf tables, and more time than the plan has.
    assert "streets=river" in refused(changed("versions", "r4-river", {**RIVER, "options": "iters=1/1/1"}))


def test_the_two_searches_that_the_river_match_can_send():
    two = "streets=river&iters=400/300/1000&min=32&multi=off&blind=0.2"          # docs/research/runs/search_next/river/FOR_THE_EXAM.md, on its way to main
    big = "streets=river&iters=400/300/1000&min=32&blind=0.2&multi=average&miters=6976/33984/32768&mmin=4096&mkeys=bucket"
    for options, ok in ((two, True), (big, True), (big + "&mfocus=on", False), (two.replace("0.2", "grow:0.1:2"), False), (big.replace("average", "final"), False),
                        (two.replace("=river", "=turn+river"), False)):
        x = changed("versions", "r4-river", {**RIVER, "options": options})
        if ok:
            assert MC.outside(made_up=x)["agents"]["r4-river"] == "search6:{r4}&map=1&" + options
        else:
            assert "r4-river: " in refused(x)


def test_the_frozen_pages_are_files_beside_the_settings(tmp_path, monkeypatch):
    monkeypatch.setattr(MC, "GUEST", str(tmp_path / "settings.json"))
    (tmp_path / "with-memory.json").write_text(json.dumps(PAGE))
    (tmp_path / "river.json").write_text(json.dumps(RIVER))
    (tmp_path / "settings.json").write_text(json.dumps({**MADE_UP, "versions": {"b": "yes", "b-council": "with-memory.json", "r4-river": "river.json"}}))
    assert MC.outside() == MC.outside(made_up=MADE_UP)


@pytest.mark.parametrize("out", [("b",), ("b-council",), ("r4-river",), ("b", "b-council"), ("b", "r4-river"), ("b-council", "r4-river")])
def test_one_version_left_out_changes_nothing_for_the_others(out):
    whole, less = (json.loads(json.dumps(MC.outside(made_up=x))) for x in (MADE_UP, without(*out)))
    J.check_config(less)
    left = [n for n in ("b", "b-council", "r4-river") if n not in out]
    assert [n for n in less["rows"] if R.row_config(less, n)["version"]] == left and not set(out) & set(less["agents"])
    for n in less["rows"]:
        a, b = R.row_config(less, n), R.row_config(whole, n)
        if not a["version"]:        # the exam's own bad versions keep their tables: only which of them are called strangers can differ
            a, b = ({k: v for k, v in x.items() if k != "strangers"} for x in (a, b))
        assert a == b
    seats = [{(x["group"], x["test"], x["part"], x["table"]): (x["stream"], x["sessions"], x["arms"]) for x in J.plays(c)} for c in (less, whole)]
    assert seats[0] == {k: v for k, v in seats[1].items() if k in seats[0]} and {k[0] for k in seats[1]} - {k[0] for k in seats[0]} == {
        {"b": "b", "b-council": "council", "r4-river": "river"}[n] for n in out}
    for n in left:
        assert len(R.full_strangers(less, R.row_config(less, n)["strangers"])) == 2        # so each can be adopted


def test_the_pages_that_wait_for_their_freeze_hold_versions_that_may_sit():
    """The council that pays first is the first choice, the frozen one the second: one line in settings.json. Both have every option by name."""
    with open(os.path.join(FOLDER, "settings.json"), encoding="utf-8") as f:
        assert json.load(f)["versions"]["b-council"] in ("council-pays-first.json", "council-with-memory.json", MC.OUT)
    pages = {}
    for n, file in (("b-council", "council-pays-first.json"), ("b-council", "council-with-memory.json"), ("r4-river", "river.json")):
        with open(os.path.join(FOLDER, file), encoding="utf-8") as f:
            page = json.load(f)
        pages[file] = page["options"]
        blank = {"frozen in": "abc1234", "fakes weakness": "+1.0 ± 0.3"}
        assert MC.outside(made_up=changed("versions", n, {k: v or blank.get(k, "made up") for k, v in page.items()}))["agents"][n].endswith(page["options"])
    assert pages["council-pays-first.json"] == pages["council-with-memory.json"] + "&pays=0.06&credit=7.5"


def test_the_repositorys_own_settings_are_whole_or_refused():
    try:
        cfg = MC.outside()
    except SystemExit as e:
        assert "still empty" in str(e)
    else:
        J.check_config(cfg)


def test_the_config():
    cfg = json.loads(json.dumps(MC.outside(made_up=MADE_UP)))
    J.check_config(cfg)
    assert cfg["seeds"] == {"test": [1316719, 1316720], "attack": 1316721} and (cfg["best"], cfg["fixed"]) == ("r4", "r-plus")
    assert (cfg["agents"]["b"], cfg["agents"]["b-council"]) == ("plcp:{b}", "council:plcp:{b}&map=1&" + OPTIONS)
    assert cfg["agents"]["r4-river"] == "search6:{r4}&map=1&" + RIVER["options"] and cfg["agents"]["bot"] == "plcp:{b}"
    # The outside bot's program doesn't run, and its file never sits among copies of itself.
    assert "outside" not in cfg and R.OUTSIDE not in cfg["agents"].values() and cfg["pool"] == ["r4", "stranger", "second", "bot"]
    for n in ("b", "b-council"):
        r = R.row_config(cfg, n)
        assert r["strangers"] == r["pool"] == r["turned"] == ["r4", "stranger", "second"] and r["version"] and r["kind"] == "file" and r["attack"] is True
        assert "somebody else" in r["beside"][0] and len(r["beside"]) == (1 if n == "b" else 4) and R.full_strangers(cfg, r["strangers"]) == ["r4", "second"]
        assert n not in J.answered(cfg) and J.attacked(cfg)[n] == "r-plus"
    # For R4 with search R4 is no stranger, and the outside bot's file is one.
    r = R.row_config(cfg, "r4-river")
    assert r["kind"] == "searcher" and r["pool"] == r["turned"] == cfg["pool"] and r["strangers"] == ["stranger", "second", "bot"] and r["attack"] is True
    assert R.full_strangers(cfg, r["strangers"]) == ["second", "bot"] and "can't run on search" in r["br6"]
    # The exam's checks on itself stay on R+.
    assert R.row_config(cfg, "twin")["strangers"] == ["stranger", "second", "bot"]
    assert {r["bad"] for r in cfg["rows"].values() if r.get("bad")} == set(R.MUST_CATCH) and J.answered(cfg) == ["r-plus", "likeliest", "cut"]
    # Each at its own size, all on the same cards at the same tables, and the two that think keep every session.
    seats = {}
    for x in J.plays(cfg):
        seats.setdefault((x["test"], x["part"], x["table"]), set()).add(x["stream"])
    assert all(len(v) == 1 for v in seats.values()) and len({(k[0], *v) for k, v in seats.items()}) == len(seats)
    arms = {x["group"]: x["arms"] for x in J.plays(cfg)}
    assert [arms[g] for g in ("b", "council", "river")] == [[n, "r4", "r-plus"] for n in ("b", "b-council", "r4-river")]
    assert [R.row_config(cfg, n)["sessions"]["strong"] for n in ("b", "b-council", "r4-river")] == [30000, 4000, 3000] and cfg["keep"] == ["council", "river"]


def test_a_better_answer_where_nothing_is_stored_is_part_of_the_version():
    cfg = MC.outside(made_up={**MADE_UP, "no stored answer": "else={r4}"})
    J.check_config(cfg)
    assert cfg["agents"]["bot"] == "plcp:{b}"           # the stranger stays the bot as it is
    assert cfg["agents"]["b"] == "plcp:{b}&else={r4}" and cfg["agents"]["b-council"].startswith("council:plcp:{b}&else={r4}&map=1&")
    assert R.cards_of(cfg, "b") == R.cards_of(cfg, "b-council") == R.OUTSIDE         # still its own cards, whoever helps out


def test_a_stranger_is_measured_against_the_version(tmp_path):
    cfg = MC.outside(made_up=without("r4-river"))
    with pytest.raises(J.Refused, match="r4 sorts cards differently from b, so it is one"):
        J.check_config({**cfg, "strangers": ["stranger", "second"]})
    # For a file on R+'s cards the same list is wrong the other way round, and the outside bot is no stranger to its own file.
    ours = MC.version("new", "n.bps", 1, "a" * 64, 1316713)
    with pytest.raises(J.Refused, match="r4 sorts cards as new does"):
        J.check_config({**ours, "strangers": ["r4", *ours["strangers"]]})
    both = json.loads(json.dumps(cfg))
    both["agents"]["outside"], both["outside"] = R.OUTSIDE, dict(MC.OUTSIDE)
    both["pool"], both["strangers"] = both["pool"] + ["outside"], both["strangers"] + ["outside"]
    with pytest.raises(J.Refused, match="outside sorts cards as b does"):
        J.check_config(both)


class Fetch:
    """Stands in for tools/outside_bot/bot.py's Bot: only its two downloads may be asked for."""
    calls: list = []

    def __init__(self, folder, run, *, cargo, secret, env):
        self.folder = folder

    def fetch_weights(self):
        Fetch.calls.append(self.folder)


def test_the_job_fetches_the_file_and_starts_nothing_of_theirs(tmp_path):
    lab = Lab(tmp_path)
    c = lab.cfg
    c["fetched"], c["agents"]["new"], c["rows"]["new"]["br6"] = ["b"], "plcp:{b}", MC.MEETS_FILE
    del c["files"]["new"]
    c["strangers"] = list(c["pool"])
    c["cargo"] = {"path": "cargo", "env": {}}
    text, Fetch.calls = json.dumps(c), []
    job = J.Job(json.loads(text), str(lab.dir), text=text, bins=str(lab.bins), tick=0.01, bot=Fetch)
    assert job.run() == 0
    at = os.path.join(str(lab.dir), "work", "outside-file")
    assert Fetch.calls == [at]
    name = f"plcp:{at}/weights/B-local-2e10.plcp?tables={at}/cards/buckets-200"
    assert job.agent("new") == name
    assert lab.calls("exam play --seed") and all(name in x for x in lab.calls("exam play") if "--table strong:" in x and "versions" in x)
    # `search lbr6` can't open the outside bot's file ("`outside-lbr6` reads it"): the small whole run stopped there.
    assert any(f"--against {name} " in x for x in lab.calls("outside-lbr6 ")) and not any(f"--against {name} " in x for x in lab.calls("search lbr6")) and not any("respond" in x and "plcp" in x for x in lab.calls())
    card = (lab.dir / "exam-scorecard.md").read_text()
    assert "attacker BR6, not asked: it is another program's file" in card and "rplus (stranger)" in card


def answered(file, council, river=None):
    """The whole exam with made-up results. A version without any is switched off."""
    sits = {n: x for n, x in (("b", file), ("b-council", council), ("r4-river", river)) if x is not None}
    cfg = json.loads(json.dumps(MC.outside(made_up=without(*({"b", "b-council", "r4-river"} - set(sits))))))
    cfg["attack"] = {"fcpa6": 1000, "wide-t": 1000}
    got: dict = {R.PREFIX + "sources.json": {"trees": {n: "lean" for n in cfg["files"]}}}
    for n, x in (*sits.items(), ("thinker", {"r-plus": 33.0, "stranger": -6.0}), ("big-pot", {"small": -24.0}), ("twin", {})):
        M.played(cfg, n, x, got=got, se=2.5 if n == "big-pot" else 0.001 if n == "twin" else 0.2)
    for name, line in got.items():      # the second name reads exactly 0
        if "-twin-" in name:
            line["minus"] = [{**m, "sums": [0.0, 0.0]} for m in line["minus"]]
        elif any(f"-{g}-" in name for g in cfg["keep"]):       # its sessions one by one, on cards that everybody shares
            n, r4 = line["sessions"], line["arms"][line["names"].index("r4")][0]
            line["kept"] = [[(a[0] - r4) / n + 9 * (-1) ** i for i in range(n)] for a in line["arms"]]
    for n, x in (*sits.items(), ("likeliest", {"fcpa6": 30.0}), ("cut", {})):
        for t in R.LIMITS:
            M.attacked(cfg, t, R.row_config(cfg, n)["agent"], x.get(t, 0.0), 20.0, got)
    for n, v in (("r-plus", 0.0), ("likeliest", 259.0), ("cut", 20.0)):
        got[R.br6_name(n)] = {"value": v, "se": 0.5}
    k = cfg["known"]
    k.update(mean="+0.00", se="0.00")
    for who in (k["agent"], k["fixed"]):
        got[R.attack_name(k["setting"], who, 0, True)] = {"deals": [0.0] * 100}
    return cfg, got


WINS, LOSES, TOP = {"strong": 1.4}, {"strong": 1.4, "learned": -2.5}, {"strong": 0.9, "weak": 12.0}
RIVER_WINS, NOTHING = {"strong": 3.6}, {"strong": 0.0}


@pytest.mark.parametrize("sits, words", [
    ((LOSES, {**TOP, "fcpa6": 25.0}, NOTHING), "R4 stays today's best."),
    ((WINS, {"strong": -2.0}, NOTHING), "The bot is B alone, and new files are compared with it."),
    ((LOSES, TOP, NOTHING), "never B alone, because that one didn't pass. New files go on being compared with R4."),
    ((WINS, TOP, NOTHING), "The bot is B with the council. New files are compared with B alone"),
    ((LOSES, {"strong": -2.0}, RIVER_WINS), "The bot is R4 with search on the river. We don't need the outside file."),
    ((WINS, {"strong": -2.0}, RIVER_WINS), "B alone or R4 with search on the river. Two bots beat R4."),
    ((LOSES, TOP, RIVER_WINS), "B with the council (never B alone) or R4 with search on the river. Two bots beat R4."),
    ((WINS, TOP, RIVER_WINS), "B with the council or R4 with search on the river. Two bots beat R4."),
    ((WINS, None, None), "The bot is B alone"),
    ((None, None, RIVER_WINS), "The bot is R4 with search on the river."),
])
def test_the_answer(sits, words):
    """One line for each way the versions can pass, and no line about one that doesn't sit."""
    cfg, got = answered(*sits)
    read = R.reading(cfg, got)
    assert read["faults"] == []
    said = " ".join(program("prepare").outcome(cfg, got))
    assert words in said and said.count("Two bots beat R4") == ("Two bots" in words)
    names = ("B, the outside bot's file, alone:", "B with the council on top:", "R4 with search on the river: ")
    assert [n in said for n in names] == [x is not None for x in sits]
    assert ("No bot of somebody else sits here" in said) == (sits[0] is not None or sits[1] is not None)
    assert ("yes, 24 December" in said) == (sits[1] is not None) and ("decision times" in said) == (sits[2] is not None)
    page = R.page(read)
    assert ("r4 (stranger)" in page) == (sits[0] is not None or sits[1] is not None) and ("bot (stranger)" in page) == (sits[2] is not None)
    if sits[1] is not None or sits[2] is not None:
        assert "What this exam can't see:" in page


def test_the_two_that_think_are_compared_on_the_same_cards():
    kit = program("prepare")
    cfg, got = answered(WINS, {"strong": 0.9, "weak": 12.0}, {"strong": 3.6, "weak": 1.0})
    assert kit.side_by_side(cfg, got) == ["**Side by side, on the same cards** (reported, it decides nothing): B with the council on top minus "
                                          "R4 with search on the river: strong files -2.70 ± 0.00, weak tables +11.00 ± 0.00 bb/100."]
    del got[R.play_name("river", 2, "r4")]
    assert kit.side_by_side(cfg, got) == [] == kit.side_by_side(*answered(WINS, TOP, None))


def test_the_river_search_is_held_to_a_plain_files_limits():
    """Two and a half behind at one weak kind, or one behind among strong files: allowed to a searcher by the exam's rule, and not to this one."""
    for more, fails in (({}, False), ({"learned": -2.5}, True), ({"weak": 9.0, "strong": -1.0}, True)):
        cfg, got = answered(WINS, TOP, {**RIVER_WINS, **more})
        row = R.reading(cfg, got)["rows"]["r4-river"]
        assert row["verdict"] == ("don't adopt" if fails else "adopt") and "a plain file's limits" in " ".join(row["config"]["beside"])
        del cfg["rows"]["r4-river"]["strict"]
        assert R.reading(cfg, got)["rows"]["r4-river"]["verdict"] == "adopt"          # the exam's rule for searchers is what it was
    with pytest.raises(J.Refused, match="strict is true"):
        J.check_config({**cfg, "rows": {**cfg["rows"], "r4-river": {**cfg["rows"]["r4-river"], "strict": False}}})


# --- a look on paper before the river search is played ---------------------------------------------------

def spots(gain, n=400):
    """Every 13th hand has such a spot. ``gain``: bb/100."""
    return [{"deal": 13 * k + 12, "file": [13 * gain + 40 + (20 if k % 2 else -20)], "searcher": [40.0]} for k in range(n)]


def test_what_a_search_repairs_on_paper():
    x = R.on_paper(spots(3.6))
    assert (x["spots"], x["hands"], round(x["gain"], 6)) == (400, 5200, 3.6)
    # The same as counting every hand, those without a spot as 0 (docs/research/runs/search_next/streets/paper.py has the same sum).
    each = [s["file"][0] - s["searcher"][0] for s in spots(3.6)] + [0.0] * 4800
    mean = sum(each) / 5200
    assert x["se"] == pytest.approx(math.sqrt(sum((v - mean) ** 2 for v in each) / 5199 / 5200))


def test_with_too_little_to_repair_the_river_search_isnt_played():
    assert MC.RIVER_LOOK["least"] == 1.0
    cfg, got = answered(WINS, TOP, RIVER_WINS)
    kit, before = program("prepare"), R.reading(cfg, got)
    look = R.look_name("r4-river")
    for gain, plays in ((0.99, False), (1.0, True), (3.6, True)):
        now = {**got, look: {**R.on_paper(spots(3.6)), "gain": gain}}
        x, text = R.reading(cfg, now), R.page(R.reading(cfg, now))
        less, left = R.sits(cfg, now)
        # Whoever else sits it isn't touched: the same figures, tables, cards and attackers.
        assert all(x["rows"][n]["judged"] == before["rows"][n]["judged"] for n in ("b", "b-council")) and x["faults"] == []
        assert [p for p in J.plays(cfg) if p["group"] != "river"] == [p for p in J.plays(less) if p["group"] != "river"]
        said = " ".join(kit.outcome(cfg, now))
        if plays:
            assert (less, left) == (cfg, {}) and x["rows"]["r4-river"]["verdict"] == "adopt" and "on paper its search repairs" in text
        else:
            assert "r4-river" in left and "r4-river" not in x["rows"] and "r4-river" not in J.attacked(less) and "river" not in J.groups(less)
            assert "**r4-river wasn't played:** on paper it repairs only +0.99" in text and "| r4-river | not played |" in text
            assert "**R4 with search on the river: not played.** On paper it repairs only +0.99" in said and "The bot is B with the council. New files" in said


def test_a_look_is_for_a_version_that_searches():
    cfg = json.loads(json.dumps(MC.outside(made_up=MADE_UP)))
    J.check_config(cfg)
    for n, x in (("b", MC.RIVER_LOOK), ("thinker", MC.RIVER_LOOK), ("r4-river", {**MC.RIVER_LOOK, "least": 0}), ("r4-river", {"least": 1.0})):
        with pytest.raises(J.Refused, match="look: "):
            J.check_config({**cfg, "rows": {**cfg["rows"], n: {**cfg["rows"][n], "look": x}}})


def test_the_job_looks_first(tmp_path):
    """The whole job with stand-ins: with too little on paper nothing of that version is played, and everybody else has an answer."""
    for gain in (0.4, 3.6):
        (tmp_path / str(gain)).mkdir()
        lab = Lab(tmp_path / str(gain), {**GOOD, "agents": {**GOOD["agents"], "search6-rplus": {"paper": gain}}})
        lab.cfg["agents"]["river"] = "search6:{rplus}&map=1&streets=river"
        lab.cfg["rows"]["river"] = {"agent": "river", "br6": "it can't run on search", "attack": True, "strict": True, "look": MC.RIVER_LOOK,
                                    "sessions": {"strong": 500, "weak": 500, "turned": 500, "old": 100}}
        code, said = lab.run()
        assert code == 0, said
        x, calls = json.loads((lab.dir / "exam-reading.json").read_text()), (lab.bins / "calls.log").read_text().splitlines()
        assert sum(c.startswith("search quality") for c in calls) == 1
        played = [c for c in calls if c.startswith(("exam play", "search lbr6")) and "streets=river" in c]
        assert bool(played) == ("river" in x["rows"]) == (gain > 1) and ("river" in x["not played"]) == (gain < 1)
        assert x["rows"]["new"]["verdict"] == R.READY         # this small exam has no full-size strangers


# --- the council's row in two steps ----------------------------------------------------------------------

WORD = {**MADE_UP, "owner on two steps": "yes, in two steps"}


def test_two_steps_only_with_the_owners_word():
    one, two = (json.loads(json.dumps(MC.outside(made_up=x))) for x in (MADE_UP, WORD))
    J.check_config(two)
    a, b = R.row_config(one, "b-council"), R.row_config(two, "b-council")
    assert (a["through"], a["sessions"]["strong"], b["through"], b["sessions"]) == (None, 4000, "b", MC.TWO_STEPS)
    assert "two steps" not in " ".join(a["beside"]) and b["beside"][-1].endswith("The owner on this: yes, in two steps")
    assert {n: R.row_config(two, n) for n in two["rows"] if n != "b-council"} == {n: R.row_config(one, n) for n in one["rows"] if n != "b-council"}
    # The file underneath sits beside the council on the council's own cards, which are the first of its many.
    assert J.groups(two)["council"]["arms"] == ["b-council", "b", "r4", "r-plus"]
    for out in ("b", "b-council"):
        assert "takes both b and b-council" in refused(without(out, **{"owner on two steps": "yes"}))


def test_two_steps_need_the_same_cards_and_as_many_sessions():
    cfg = json.loads(json.dumps(MC.outside(made_up=WORD)))
    for wrong in ({"same cards": None}, {"rows": {**cfg["rows"], "b": {**cfg["rows"]["b"], "sessions": {**MC.GUEST_SESSIONS, "turned": 200}}}},
                  {"rows": {**cfg["rows"], "b-council": {**cfg["rows"]["b-council"], "through": "nobody"}}},
                  {"rows": {**cfg["rows"], "b-council": {**cfg["rows"]["b-council"], "through": "twin"}}}):
        with pytest.raises((J.Refused, KeyError)):
            J.check_config({**cfg, **wrong})
    got = M.played(cfg, "b-council", {}, got=M.played(cfg, "b", {}))
    assert R.measured(cfg, got, "b-council")["missing"] == []
    # Another test's cards, or none yet: that table isn't there.
    name = R.play_name("b", 2, "learned")
    for bad in ({**got[name], "seed": cfg["seeds"]["test"][0]}, {**got[name], "stream": 99}, None):
        m = R.measured(cfg, {k: v for k, v in {**got, name: bad}.items() if v}, "b-council")
        assert m["missing"] == ["learned, test 2"] and list(m["tables"]["learned"]["tests"]) == [1]


def dealt(rng, few, many, adds, lead, *, spread=58.0, own=10.0, shared=0.0):
    """Two lines of one table: the council and its file on ``few`` sessions, the file on ``many``, the first ones the same. ``shared``: how much of
    the file's own luck against R4 goes into what the council adds."""
    file = [rng.gauss(lead, spread) for _ in range(many)]
    more = [adds + rng.gauss(0, own) + shared * (x - lead) for x in file[:few]]

    def line(names, arms):
        n = len(arms[0])
        both = [[x - y for x, y in zip(arms[i], arms[k])] for i in range(len(arms)) for k in range(i + 1, len(arms))]
        at = [(i, k) for i in range(len(arms)) for k in range(i + 1, len(arms))]
        return {"names": names, "sessions": n, "minus": [{"a": i, "b": k, "sums": [sum(d), sum(v * v for v in d)]} for (i, k), d in zip(at, both)]}

    return line(["c", "b", "r4"], [[x + y for x, y in zip(file, more)], file[:few], [0.0] * few]), line(["b", "r4"], [file, [0.0] * many])


@pytest.mark.parametrize("shared", [0.0, 0.5, -0.5])
def test_both_ways_give_the_same_average_and_the_promised_error(shared):
    """The same made-up truth, 400 exams: read straight from the council's few sessions, and in two steps."""
    rng, one, two = random.Random(4), [], []
    for _ in range(400):
        few, many = dealt(rng, 60, 1200, 3.0, 1.4, shared=shared)
        one.append(R.minus(few, "c", "r4"))
        two.append(R.through(few, many, "c", "b", "r4"))
    for figs in (one, two):
        mean = sum(f.mean for f in figs) / 400
        real = math.sqrt(sum((f.mean - mean) ** 2 for f in figs) / 399)
        said = math.sqrt(sum(f.se ** 2 for f in figs) / 400)
        assert abs(mean - 4.4) < 3 * real / 20 and 0.9 < said / real < 1.1
    # It pays where what the council adds has little to do with the file's own luck. Where the two cancel out, the straight way is as good.
    assert sum(f.se for f in two) < (0.4 if shared == 0 else 1.05 if shared < 0 else 0.7) * sum(f.se for f in one)
    # With all its sessions in both steps it is the plain figure itself.
    few, many = dealt(rng, 50, 50, 3.0, 1.4, shared=shared)
    a, b = R.minus(few, "c", "r4"), R.through(few, many, "c", "b", "r4")
    assert (a.mean, a.se) == (pytest.approx(b.mean), pytest.approx(b.se))


def test_a_council_that_adds_nothing_never_passes_where_its_file_fails():
    """It has the file's lead among strong files, and the file's loss at one limit: at every limit in turn, and with a council that adds nothing."""
    for more, fails in (({"learned": -2.5}, "learned against"), ({"formula": -2.5}, "formula against"), ({"turned": -1.5}, "among five of it"),
                        ({"strong": -1.5, "weak": 9.0}, "strong files against"), ({}, None)):
        cfg = json.loads(json.dumps(MC.outside(made_up=WORD)))
        got = M.played(cfg, "b", {**WINS, **more}, se=0.2)
        M.played(cfg, "b-council", {**WINS, **more}, se=0.2, got=got)
        for x in J.plays(cfg):
            if x["group"] == "council":     # every session of the two is the same one
                line = got[J.result_name(x)]
                line["minus"] = [{**m, "sums": [0.0, 0.0]} if {line["names"][m["a"]], line["names"][m["b"]]} == {"b", "b-council"} else
                                 {**m, "sums": M.sums(0.0, 1.5, line["sessions"])} for m in line["minus"]]
        file, council = (R.judge(R.row_config(cfg, n), R.measured(cfg, got, n)) for n in ("b", "b-council"))
        states = [[(c["text"], c["state"]) for c in j["conditions"] if c["check"] in ("weak", "strong", "strangers", "turned")] for j in (file, council)]
        assert states[0] == states[1] and file["won"] == council["won"]
        assert (fails is None) == all(s == "holds" for _, s in states[1]) and (fails is None or council["verdict"] == "don't adopt")
        assert fails is None or any(fails in t and s == "fails" for t, s in states[1])


def test_the_councils_strong_tables_are_the_jobs_last(tmp_path):
    cfg = json.loads(json.dumps(MC.outside(made_up=MADE_UP)))
    assert {(x["group"], x["part"]) for x in J.plays(cfg) if J.at_the_end(cfg, x)} == {("council", "strong")}
    with pytest.raises(J.Refused, match="last: a group and a part"):
        J.check_config({**cfg, "last": [["nobody", "strong"]]})
    lab = Lab(tmp_path)
    lab.cfg["last"] = [["versions", "strong"]]
    assert lab.run()[0] == 0
    calls = lab.calls()
    strong = [i for i, x in enumerate(calls) if "exam play --seed" in x and "--table strong:" in x and "new" in x]
    others = [i for i, x in enumerate(calls) if "lbr6" in x or "respond" in x or "exam play" in x and i not in strong]
    assert strong and min(strong) > max(others)


def test_the_fixed_file_counts_too():
    """Behind today's best by less than the limit, but further behind R+: refused."""
    cfg, got = answered({"strong": 1.4, "learned": -1.4, ("fixed", "learned"): -2.5}, TOP)
    row = R.reading(cfg, got)["rows"]["b"]
    assert row["verdict"] == "don't adopt" and [c["text"] for c in row["judged"]["conditions"] if c["state"] == "fails"] == ["learned against the fixed file"]


def test_the_chances_page_plays_the_real_exam():
    m = program("chances")
    rng = m.random.Random(1)
    good = {**m.B, "learned": 0.5, "formula": 0.5, "amateur": 0.5}
    assert m.chances("b", m.truth(good), 40, rng)["adopt"] > 0.8
    assert m.chances("b", m.truth(good, fcpa6=25.0), 40, rng)["fails fcpa6"] > 0.9
    assert m.chances("b", m.truth({**good, "learned": -4.0}), 40, rng)["fails weak"] > 0.9
    # Of 4,000 exams 0.76 and 0.97 pass (the plan's page); of 40, now and then a few less.
    assert m.chances("b-council", m.truth(m.with_council(m.B)), 40, rng)["adopt"] > 0.5
    assert m.chances("b-council", m.truth(m.with_council(m.B)), 40, rng, two=True)["adopt"] > 0.85
    assert m.chances("r4-river", m.river(3.0), 40, rng)["adopt"] > 0.5 and m.chances("r4-river", m.river(0.0), 40, rng)["adopt"] < 0.1


def test_the_settings_and_the_config_file(tmp_path, monkeypatch):
    kit = program("prepare")
    (tmp_path / kit.K.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    (tmp_path / "with-memory.json").write_text(json.dumps(PAGE))
    (tmp_path / "river.json").write_text(json.dumps(RIVER))
    typed = {**MADE_UP, "versions": {"b": "yes", "b-council": "with-memory.json", "r4-river": "river.json"}}
    (tmp_path / "settings.json").write_text(json.dumps(typed))
    monkeypatch.setattr(MC, "GUEST", str(tmp_path / "settings.json"))
    assert kit.settings(str(tmp_path)) == "ready" and "already exists" in kit.settings(str(tmp_path))
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    assert (got["PROJECT"], got["RUN_NAME"], got["BUDGET_USD"], got["TRAINER_CONFIG"]) == ("p", "exam-outside-1", "5.00", str(tmp_path / kit.CONFIG))
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    there = {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == there         # its own file isn't ours
    moved: list = []

    def run(cmd, **_):
        out = "abc1234" if cmd[1] == "log" else "\n".join(x for x in moved if any(x.startswith(c) for c in cmd[5:])) if cmd[1] == "diff" else ""
        return kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.subprocess, "run", run)
    assert kit.sources(str(tmp_path)) == ("sources match: commit abc1234, settings.json is in it, the council is the one frozen in abc1234, "
                                          "the river search is the one frozen in def5678, its row is read in one step: the owner's word on two isn't there")
    for file, name in (("council/src/rule.rs", "COUNCIL"), ("search/src/lib.rs", "RIVER SEARCH"), ("blueprint/src/lib.rs", "COUNCIL")):
        moved[:] = ["engine/crates/" + file]
        assert kit.sources(str(tmp_path)).startswith(f"THE CODE OF THE {name} CHANGED after ")
    moved[:] = ["engine/crates/gut/src/lib.rs"]         # neither of them plays through it
    assert kit.sources(str(tmp_path)).startswith("sources match")
    (tmp_path / "settings.json").write_text(json.dumps({**typed, "no stored answer": "else={r4}"}))
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def test_the_small_whole_run(tmp_path):
    """The dry run's config is a whole exam with the outside bot's real file, on tuning seeds."""
    for f in ("one", "half", "mid", "two", "wide"):
        (tmp_path / f"{f}.bps").write_text(f)
    for k in ("k10", "k200"):
        (tmp_path / k).mkdir()
        for f in J.ABS:
            (tmp_path / k / f).write_text(k + f)
    (tmp_path / "known.json").write_text(json.dumps({**MC.KNOWN, "agent": "two", "fixed": "one"}))
    cfg = program("dry_run").config(str(tmp_path))
    J.check_config(cfg)
    assert all(R.RANGES["tuning"][0] <= x <= R.RANGES["tuning"][1] for x in (*cfg["seeds"]["test"], cfg["seeds"]["attack"]))
    assert [n for n in cfg["rows"] if R.row_config(cfg, n)["version"]] == ["b", "b-council", "r4-river"] and cfg["fetched"] == ["b"]
    assert {r["bad"] for r in cfg["rows"].values() if r.get("bad")} == set(R.MUST_CATCH)

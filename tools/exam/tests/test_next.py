"""The next exam's kit (docs/research/runs/exam/next/): one new file against today's best, alone and with the council on top, from its training's record to
the answer."""
import importlib.util
import json
import math
import os

import pytest

from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests import made_up as M

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "next")
FILE = {"file": "big-tree-8136000000.bps", "bytes": 16500000000, "sha256": "ab" * 32, "iterations": 8136000000}
WORDS = {"council": "yes", "council's code": "0" * 16, "free tests": "", "owner on memory": "yes, 24 December", "owner on two steps": "yes, 24 December"}
DONE = {"complete": True, "outcome": {"end": "trained", "exam": FILE["file"]}, "training": {"files": [{**FILE, "file": "early.bps"}, FILE]}}


TODAY = MC.BEST


@pytest.fixture(autouse=True)
def that_days_best(monkeypatch):
    """The third exam was made and read while R4 was today's best (25 December 2026, in the morning)."""
    monkeypatch.setattr(MC, "BEST", "r4")


@pytest.fixture
def kit(monkeypatch, tmp_path):
    spec = importlib.util.spec_from_file_location("exam_next_prepare", os.path.join(FOLDER, "prepare.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    monkeypatch.setattr(MC, "NEXT", str(tmp_path / "file.json"))
    monkeypatch.setattr(MC, "NEXT_COUNCIL", str(tmp_path / "settings.json"))
    switch(m, "no")
    (tmp_path / "cloud-s1b-bp2-a0.env").write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    return m


def switch(kit, to, **more):
    with open(MC.NEXT_COUNCIL, "w", encoding="utf-8") as f:
        json.dump({**WORDS, "council": to, "council's code": kit.code(), **more}, f)


def record(folder, **change):
    (folder / "s1b-bp2-summary.json").write_text(json.dumps({**DONE, **change}))
    return str(folder)


def test_the_new_file_comes_from_the_trainings_own_record(kit, tmp_path):
    with pytest.raises(SystemExit, match="file DIR"):
        kit.config()
    for change in ({"complete": False}, {"outcome": {"end": "too slow"}}, {"outcome": None, "training": None},
                   {"outcome": {"end": "trained", "exam": "early.bps"}}):
        assert kit.file(record(tmp_path, **change)).endswith("stop") and not os.path.exists(MC.NEXT)
    assert "NO WHOLE FILE" in kit.file(record(tmp_path, training={"files": [{**FILE, "sha256": "ab"}]}))
    assert kit.file(record(tmp_path)).startswith("wrote ")
    assert kit.new_file() == {"name": "big-tree", "file": FILE["file"], "bytes": FILE["bytes"], "sha256": FILE["sha256"], "run": "big-tree-1"}
    assert "already exists" in kit.file(record(tmp_path))


def test_each_kits_file_comes_from_its_own_run(kit, tmp_path):
    from tools.cloud import settings as cloud
    for kind, folder in (("big-tree", "big_tree/cloud-big-tree.env.example"), ("hands-file", "trainer_hands/full_size/cloud-hands-file-2.env.example")):
        kit.file(record(tmp_path, kind=kind))
        example = cloud.load(os.path.join(FOLDER, "..", "..", folder), environ={}, require_file=True)
        assert kit.new_file()["run"] == example.RUN_NAME == kit.TRAININGS[kind]
        os.remove(MC.NEXT)


def test_the_config(kit, tmp_path):
    kit.file(record(tmp_path))
    cfg = kit.config()
    J.check_config(cfg)
    assert (cfg["best"], cfg["fixed"], cfg["pool"]) == ("r4", "r-plus", ["r4", "stranger", "second", "bot"])
    assert cfg["files"]["big-tree"]["sha256"] == FILE["sha256"] and R.full_strangers(cfg) == ["second", "bot"] and cfg["both_seatings"] and not cfg["old_tables"]
    # The outside bot is its own file, played by our reader: nothing of its program is started, and its table is as long as the others.
    assert cfg["agents"]["bot"] == "plcp:{b}" and cfg["fetched"] == ["b"] and J.parts(cfg) == [] and R.OUTSIDE not in cfg["agents"].values()
    assert {x["sessions"] for x in J.plays(cfg) if x["group"] == "versions" and x["part"] == "strong"} == {15000}
    assert cfg["attack"] == {"fcpa6": 100000, "wide-t": 22000} and "big-tree-council" not in cfg["rows"]
    # Never played: the first real exam had 1,316,710 to 1,316,712, and 704 to 709 are kept for the trial.
    assert cfg["seeds"] == {"test": [1316713, 1316714], "attack": 1316715}
    trees = {R.PREFIX + "sources.json": {"trees": {**dict.fromkeys(cfg["files"], "lean"), "big-tree": "mwi"}}}
    assert J.own_trees(cfg, trees) == {"big-tree": "r-plus"}


def test_the_settings_and_the_files(kit, tmp_path, monkeypatch):
    kit.file(record(tmp_path))
    assert kit.settings(str(tmp_path)) == "ready" and "already exists" in kit.settings(str(tmp_path))
    got = dict(x.split("=", 1) for x in (tmp_path / kit.SETTINGS).read_text().splitlines() if "=" in x and x[0] != "#")
    assert (got["PROJECT"], got["RUN_NAME"], got["BUDGET_USD"]) == ("p", "exam-next-1", "4.00") and got["TRAINER_CONFIG"] == str(tmp_path / kit.CONFIG)
    cfg = json.loads((tmp_path / kit.CONFIG).read_text())
    there = {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")}
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == there
    assert f"big-tree-1:{FILE['file']}" in got["REUSE_ARTIFACTS"]
    changed, size = [], {f["file"]: f["bytes"] for f in cfg["files"].values()}

    def run(cmd, **_):
        if cmd[0] == "git":
            out = "abc1234" if cmd[1] == "log" else "\n".join(f"?? {x}" for x in changed if any(x.startswith(p) for p in cmd[4:]))
        else:
            assert cmd[:4] == ["gcloud", "storage", "ls", "-l"] and cmd[4].startswith("gs://secret-bucket/runs/")
            out = f"  {size.get(cmd[4].rsplit('/', 1)[1], 7)}  2026-12-24T00:00:00Z  {cmd[4]}"
        return kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.subprocess, "run", run)
    monkeypatch.setattr(MC, "BEST", "r4")
    said = kit.files(str(tmp_path))
    assert said.endswith("all 6 files are there") and "secret" not in said
    size[FILE["file"]] = 5
    assert kit.files(str(tmp_path)).endswith("1 WRONG: stop")
    assert kit.sources(str(tmp_path)) == "sources match: commit abc1234, and the new file's file.json is in it. The council's switch is on no: the file sits alone"
    changed.append("tools/exam/job.py")
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"
    changed.clear()
    monkeypatch.setattr(MC, "BEST", "r-plus")       # another checkout would make another config
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def test_the_plain_file_sees_the_same_cards_whether_the_council_sits_or_not(kit, tmp_path):
    kit.file(record(tmp_path))
    alone = kit.config()
    switch(kit, "yes")
    both = kit.config()
    J.check_config(both)
    seen = [[json.dumps([J.result_name(x), x["stream"], x["sessions"], x["arms"], J.at_the_end(c, x)]) for x in J.plays(c) if x["group"] != "council"] for c in (alone, both)]
    assert seen[0] == seen[1] and len(J.plays(both)) == len(seen[0]) + 2 * (4 + 3 + 4)
    # Nothing else of its exam changes either: only the council's row, its agent, when its tables are played, and what is kept of them.
    new = {"rows", "agents", "about", "keep", "last"}
    assert {k: v for k, v in alone.items() if k not in new} == {k: v for k, v in both.items() if k not in new}
    assert {n: r for n, r in both["rows"].items() if n != "big-tree-council"} == alone["rows"] and set(both["agents"]) - set(alone["agents"]) == {"big-tree-council"}
    assert J.attacked(both) == {**J.attacked(alone), "big-tree-council": "r-plus"} and J.answered(both) == J.answered(alone)
    # The council meets the first of the same cards at every table, and all of its tables come after what the file's own answer needs.
    mine = {(x["test"], x["part"], x["table"]): x for x in J.plays(both) if x["group"] == "versions"}
    top = [x for x in J.plays(both) if x["group"] == "council"]
    assert len(top) == len(mine) and all(J.at_the_end(both, x) and mine[x["test"], x["part"], x["table"]]["stream"] == x["stream"] for x in top)
    assert all(x["sessions"] < mine[x["test"], x["part"], x["table"]]["sessions"] and x["arms"] == ["big-tree-council", "big-tree", "r4", "r-plus"] for x in top)


def test_the_council_that_sits_is_the_frozen_one(kit, tmp_path):
    kit.file(record(tmp_path))
    switch(kit, "yes", **{"free tests": "the trick +1.0 ± 0.8, the five strangers +0.1 ± 0.3."})
    cfg = kit.config()
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as f:
        page = json.load(f)
    assert cfg["agents"]["big-tree-council"] == "council:{big-tree}&map=1&" + page["options"]
    r = R.row_config(cfg, "big-tree-council")
    assert (r["through"], r["base"], r["kind"], r["br6"], r["strangers"]) == ("big-tree", "big-tree", "file", MC.NOT_A_FILE, ["stranger", "second", "bot"])
    words = " ".join(r["beside"])
    assert "What they say is about big-tree and not about the council.** The owner on this: yes, 24 December" in words and page["label"] in words
    assert "the trick +1.0" in words and "read in two steps" in words and "limps" not in words
    # The repository's own settings are whole: one word turns the council on.
    monkey = json.loads(open(os.path.join(FOLDER, "settings.json"), encoding="utf-8").read())
    assert MC.next_settings({**monkey, "council": "yes", "council's code": "0" * 16})["options"] == page["options"]


@pytest.mark.parametrize("change, words", [
    ({"council": "maybe"}, "council is yes or no"), ({"council": ""}, "council is yes or no"), ({"owner on memory": " "}, "owner on memory still empty"),
    ({"owner on two steps": ""}, "owner on two steps still empty"), ({"council's code": ""}, "council's code still empty"), ({"more": "x"}, "it has council, ")])
def test_no_config_while_a_word_is_missing(change, words):
    with pytest.raises(SystemExit) as e:
        MC.next_settings({**WORDS, **change})
    assert words in str(e.value)
    if "council" not in change and "more" not in change:        # with the switch on no nobody needs them
        assert MC.next_settings({**WORDS, **change, "council": "no"}) is None


def test_the_mark_sees_the_code_and_not_a_macs_hidden_files(kit, tmp_path, monkeypatch):
    monkeypatch.setattr(kit, "ROOT", str(tmp_path))
    monkeypatch.setattr(kit, "council_folders", lambda: ["src"])
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "lib.rs").write_text("fn a() {}")
    mark = kit.code()
    (tmp_path / "src" / ".DS_Store").write_text("x")
    assert kit.code() == mark
    (tmp_path / "src" / "lib.rs").write_text("fn a() { }")
    assert kit.code() != mark


def test_another_code_of_the_council_stops_the_launch(kit, tmp_path, monkeypatch):
    kit.file(record(tmp_path))
    changed = []
    monkeypatch.setattr(kit.subprocess, "run", lambda cmd, **_: kit.subprocess.CompletedProcess(
        cmd, 0, "abc1234" if cmd[1] == "log" else "\n".join(x for x in changed if any(x == p for p in cmd[4:])), ""))
    folders = kit.council_folders()
    for c in ("council", "blueprint", "lbr6", "arena", "cfr"):
        assert f"engine/crates/{c}/src" in folders
    assert "engine/crates/search/src" not in folders and "engine/crates/council/data" in folders
    switch(kit, "yes")
    assert kit.settings(str(tmp_path)) == "ready"
    assert kit.sources(str(tmp_path)).endswith("The file sits alone and with the council on top")
    changed.append(os.path.relpath(MC.NEXT_COUNCIL, kit.ROOT))
    assert kit.sources(str(tmp_path)) == "settings.json ISN'T COMMITTED: stop"
    changed.clear()
    monkeypatch.setattr(kit, "code", lambda: "f" * 16)
    assert "THE COUNCIL'S CODE IS ANOTHER ONE" in kit.sources(str(tmp_path)) and kit.sources(str(tmp_path)).endswith("stop")
    switch(kit, "no")           # nobody asks about that code then, but the config is another one
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def answer(kit, gains, own=None, **more):
    """The kit's answer on made-up results. ``own``: BR6 on the new file, which then plays another tree."""
    cfg = M.config()
    got = M.good_exam(cfg, gains, **more)
    if own is not None:
        got["exam-sources.json"]["trees"]["new"] = "bigger"
        got[R.br6_name("new")] = own
    return " ".join(kit.outcome(cfg, got))


def pair(kit, plain, council, *, attack=0.0, drop=(), council_se=0.1, **more):
    """The kit's answer on made-up results of a file, ``new``, and of the same file with the council on top, by what each gains over today's best."""
    cfg = M.config(**{"same cards": True})
    pool = ["cousin", "stranger", "outsider"]
    cfg.update(pool=["rplus", *pool], old_tables=False)
    cfg["agents"]["new-council"] = MC.council_on("blueprint:{new}&map=1", "kinds=GTDR&notes=on")
    cfg["rows"]["new-council"] = {"agent": "new-council", "group": "council", "attack": True, "br6": MC.NOT_A_FILE, "through": "new",
                                  "sessions": {"strong": 1000, "weak": 1000, "turned": 200}}
    J.check_config(cfg)
    got = M.good_exam(cfg, plain, **more)
    M.played(cfg, "new-council", council, council_se, got, under=plain)
    for setting in R.LIMITS:
        M.attacked(cfg, setting, "new-council", attack, 40.0, got)
    return kit.outcome(cfg, M.without(got, *drop))


def test_the_answer(kit):
    said = answer(kit, {"weak": 2.0, "strong": 0.1})
    assert said.startswith("**new is adopted.** It clearly beats best at the weak tables, and fails nothing. For our own files today's best becomes new, no longer best")
    assert '`BEST = "new"`' in said and "council" not in said
    assert "**new isn't shown to be better.**" in answer(kit, {"all": 0.0}) and "best stays today's best" in answer(kit, {"all": 0.0})
    assert "**new is refused.**" in answer(kit, {"all": 2.0}, fcpa6=30.0)
    assert "can't be trusted" in answer(kit, {"all": 2.0}, pot=1.0)
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 2.0})
    assert kit.outcome(cfg, M.without(got, R.play_name("versions", 2, "formula")))[0].startswith("No answer yet: not yet")
    # Better than the fixed file, but not than today's best: not adopted.
    assert "**new isn't shown to be better.**" in answer(kit, {"all": 0.0, ("fixed", "all"): 3.0})


GOOD, LEVEL, TOP = {"weak": 2.0, "strong": 0.0}, {"all": 0.0}, {"weak": 12.0, "strong": 0.0}


@pytest.mark.parametrize("plain, council, more, words, never", [
    (GOOD, TOP, {}, ("**new is adopted.**", "**new with the council on top is adopted.**", '`BEST = "new"`', "Our best own bot is new with the council on top.", "Which bot is fielded, this one or the outside bot's file with the council, is the owner's word"),
     ("stays today's best",)),
    # The council passes, the file alone doesn't: the measure for our own files stays, and the owner hears both.
    (LEVEL, TOP, {}, ("**new isn't shown to be better.**", "**new with the council on top is adopted.**", "best stays today's best for our own files", "Our best own bot is new with the council on top, though new alone is not shown to be better. The owner hears both"),
     ("BEST =",)),
    ({"weak": 2.0, "learned": -9.0}, TOP, {}, ("**new is refused.** It breaks a limit: learned against", "new with the council on top, though new alone is refused. The owner hears both"), ("BEST =",)),
    # A limit about the file itself refuses both, whatever the council's own row reads.
    (GOOD, TOP, {"fcpa6": 30.0}, ("**new is refused.**", "**new with the council on top is refused too.** The limit that new breaks (fcpa6) is about the file itself", "Our best own bot stays best."), ("adopted", "BEST =")),
    ({"weak": 2.0, "strong": -2.0}, TOP, {}, ("refused too.** The limit that new breaks (strangers, strong)",), ("adopted",)),
    ({"weak": 2.0, "strong": 0.0, "turned": -3.0}, TOP, {}, ("refused too.** The limit that new breaks (turned)",), ("adopted",)),
    # The file passes, the council doesn't.
    (GOOD, {"weak": 12.0, "strong": -4.0}, {}, ("**new is adopted.**", "**new with the council on top is refused.** It breaks a limit: strong files", "Our best own bot is new alone."), ()),
    (GOOD, LEVEL, {}, ("isn't shown to be better", "Our best own bot is new alone."), ()),
    (LEVEL, LEVEL, {}, ("best stays today's best for our own files", "Our best own bot stays best."), ("adopted",)),
    # Both pass, and the council adds nothing that can be seen: the simpler one.
    (GOOD, GOOD, {}, ("**new with the council on top is adopted.**", "Our best own bot is new alone. With the council it passes too, but the council adds only"), ()),
])
def test_what_each_pair_of_verdicts_means(kit, plain, council, more, words, never):
    said = " ".join(pair(kit, plain, council, **more))
    for w in words:
        assert w in said, said
    for w in never:
        assert w not in said, said
    assert "owner's word" in said


def test_the_council_that_isnt_done_leaves_the_files_answer(kit):
    said = pair(kit, GOOD, TOP, drop=[R.turned_name("council", 2, "cousin")])
    assert said[0].startswith("**new is adopted.**") and "**new with the council on top has no answer yet:** not yet. The answer about new alone stands without it." in said
    assert "What the council adds to new" in said[-1] and "+12.00" not in said[-1] and "+10.00" in said[-1]
    # Everything is played, and it still can't be told whether it loses too much: that is said, and nothing is waited for.
    said = " ".join(pair(kit, GOOD, {"weak": 12.0, "strong": -0.6}, council_se=0.6))
    assert "**new with the council on top isn't settled**, though everything was played: strong files against today's best: not enough yet" in said and "Our best own bot" not in said
    # The other way round nobody has an answer: the council is read through the file.
    said, = pair(kit, GOOD, TOP, drop=[R.play_name("versions", 1, "formula")])
    assert said.startswith("No answer yet: not yet. Still open: ") and "adopted" not in said
    # Nor if the file has played everything and still can't be told: the page doesn't wait for something that won't come.
    said, = pair(kit, {"weak": 4.0, "strong": -0.6}, TOP, se=0.8)
    assert said.startswith("**No answer: new isn't settled**, though everything was played: strong files against today's best: not enough yet") and said.endswith("best stays today's best.")


def test_the_two_bots_side_by_side(kit, tmp_path):
    """The outside bot's file with the council, from the second exam as it is in the repository, beside made-up results of this one."""
    kit.file(record(tmp_path))
    assert kit.two_bots(kit.config(), {}) == []
    switch(kit, "yes")
    cfg = kit.config()
    assert "not before all tables are there" in kit.two_bots(cfg, {})[0]
    got = M.played(cfg, "big-tree", {"all": 1.0}, 0.2)
    M.played(cfg, "big-tree-council", {"strong": 0.5, "bot": -1.0, "weak": 12.0}, 0.3, got, under={"all": 1.0})
    said = kit.two_bots(cfg, got)
    lines = {x.split(" | ")[0].strip("| *"): x.split(" | ") for x in said[0].splitlines() if x.startswith("| ")}
    then_cfg, then_got = kit.second_exam()
    tables = R.measured(then_cfg, then_got, "b-council")["tables"]
    # The published figures of that exam: +0.85 ± 0.15 among strong files, +9.57 ± 0.32 at the weak tables, +6.66 ± 0.51 at the learned players.
    strong, weak = lines["The 3 strong files that sat in both exams"], lines["The weak tables, all three"]
    assert strong[2] == "+0.85 ± 0.15" and weak[2] == "+9.57 ± 0.32" and lines["`learned`"][2] == "+6.66 ± 0.51" and set(tables) == {"r4", "stranger", "second", *R.WEAK}
    assert strong[1].startswith("+0.50 ") and weak[1].startswith("+12.00 ") and weak[3].startswith("+2.43 ")
    mine, that, both = (float(x.split("±")[1].strip(" |")) for x in weak[1:4])
    assert both == pytest.approx(math.hypot(mine, that), abs=0.011)
    assert lines["The outside bot"][1].startswith("-1.00 ") and "Can't sit against itself" in lines["The outside bot"][2] and "No verdict comes from this table" in said[0]


def test_br6_in_the_new_tree_can_hold_the_switch(kit):
    for own, words in (({"value": 9.9, "se": 0.5}, "+4.90 more: not over 5, so it can be switched"),
                       ({"value": 10.1, "se": 0.5}, "+5.10 more: over 5. The owner sees that first"),
                       ({"why": "it needs about 114 GB of memory and 90 GB are free"}, "wasn't read, because it needs about 114 GB"),
                       ({"tries": 1}, "it isn't done yet")):
        said = answer(kit, {"all": 2.0}, own)
        held = own.get("value") != 9.9
        assert words in said and "**new is adopted.**" in said and ("**Not switched yet.**" in said) == held == ("**Until the owner has said yes to that figure, best stays today's best.** After it: " in said)


def test_one_more_attacker_is_said_beside_the_answer(kit, tmp_path):
    kit.file(record(tmp_path))
    cfg = kit.config()
    assert cfg[J.MORE] == {"setting": "off6", "against": ["big-tree", "r4"], "deals": 100000, "seed": 1317254}
    assert kit.one_more(cfg, {}) == ["Reported only: off6 wasn't read, because it isn't done yet."]
    wins = {pot: {"big-tree": [40.0 + i, 0.5], "r4": [38.0, 0.5], "more": {"r4": [2.0 + i, 0.6]}} for i, pot in enumerate(J.POTS)}
    said = kit.one_more(cfg, {"exam-more-off6.json": {**cfg[J.MORE], "wins": wins}})[0]
    assert "wins +40.00 ± 0.50 from big-tree and +38.00 ± 0.50 from r4" in said and "+4.00 ± 0.60 (limped pots of three or more)" in said and said.endswith("It decides nothing.")
    assert "because it failed" in kit.one_more(cfg, {"exam-more-off6.json": {"why": "it failed (x)"}})[0]
    assert kit.one_more({}, {}) == []


def test_the_chances_page_plays_the_real_exam():
    spec = importlib.util.spec_from_file_location("exam_next_chances", os.path.join(FOLDER, "chances.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    rng = m.random.Random(1)
    best, (middle, *_) = m.CASES["2. The best of it"], m.CASES["1. The middle of what is expected"]
    c = m.chances(best, 60, rng)
    assert c["plain yes"] > 0.9 and c["council yes"] > 0.8 and c["plain wins weak"] > 0.9
    # An attacker's word is about the file, so it stops both. A council that loses among strong files stops only itself.
    c = m.chances(({**middle, "fcpa6": 20.0}, 1.0, 0.0), 40, rng)
    assert c["plain fails fcpa6"] > 0.9 and c["council yes"] == 0
    c = m.chances((best[0], 1.0, -2.0), 40, rng)
    assert c["plain yes"] > 0.9 and c["council yes"] == 0 and c["council no"] == 1


def test_the_exam_after_it_is_against_the_bigger_trees_file(monkeypatch):
    """The owner's switch of 25 December 2026 (RESULTS.md): a new file meets `big-tree` in its seat and at its own table. R+ stays the fixed file, and R4 is
    there for the known reading alone."""
    assert TODAY == "big-tree"
    monkeypatch.setattr(MC, "BEST", TODAY)
    cfg = MC.version("newer", "newer.bps", 16501669795, "cd" * 32, 1316722, reader=True)
    J.check_config(cfg)
    assert (cfg["best"], cfg["fixed"], cfg["pool"]) == ("big-tree", "r-plus", ["big-tree", "stranger", "second", "bot"])
    assert cfg["files"]["big-tree"]["sha256"] == "d2c49afacccda34b3ae6cf01220e5281f91aefc70e32f725885a843911489ddd" and "r4" in cfg["files"] and cfg["known"]["agent"] == "r4"
    assert not [x for x in J.plays(cfg) if x["group"] == "versions" and "r4" in json.dumps(x)]
    # Both big files play in their own betting tree, and BR6 is read there, beside R+'s own.
    trees = {R.PREFIX + "sources.json": {"trees": {**dict.fromkeys(cfg["files"], "lean"), "big-tree": "mwi", "newer": "mwi"}}}
    assert J.own_trees(cfg, trees) == {"newer": "r-plus"}

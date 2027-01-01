"""The next exam's kit (docs/research/runs/exam/kit/): whole exams on three pretended machines with a bare repository on this disk (kit_lab.py), and what each part of it has to do by itself. The looks and the sizes are
tested in test_looks.py, tonight's kit in test_pieces.py."""
import copy
import importlib.util
import json
import os
import random
import re
import sys
import tarfile

import pytest

from tools.exam.tests import kit_lab
from tools.exam.tests.kit_lab import KIT, ROOT, Lab

QUIET = {"fcpa6": 0.01, "wide-t": 0.01}         # attackers who are held for certain, however few hands they get here
LEADS = {"strong": 0.75, "formula": 9.0, "amateur": 9.0, "learned": 9.0}


def program(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


X = program("next_exam_kit", f"{KIT}/kit.py")
C = program("next_exam_collector", f"{KIT}/collector.py")
O = program("kit_pieces_alone", "docs/research/runs/exam/pieces/pieces.py")


def test_the_kit_has_a_name_of_its_own():
    """Older exams have a kit.py too, and their tests in the same run ask for it by that name: they once got this one."""
    assert C.X is X and sys.modules.get("kit") is not X and sys.modules.get("collector") is not C
    for file in ("kit.py", "collector.py", "rehearsal.py"):
        with open(os.path.join(ROOT, KIT, file), encoding="utf-8") as f:
            assert not re.search(r"^\s*(import|from) (kit|collector)\b|modules\[\"(kit|collector)\"\]", f.read(), re.M), file


@pytest.fixture
def lab(tmp_path, tmp_path_factory):
    made = []

    def make(*a, **k):
        made.append(Lab(tmp_path, tmp_path_factory.mktemp("closed"), *a, **k))
        return made[-1]
    yield make
    for x in made:
        x.end()


def win(lead, **more):
    """What the made-up engine answers: the candidate truly wins this much everywhere."""
    return {"leads": {**dict.fromkeys(("small", "second", "bot", "think", "formula", "amateur", "learned", "mixed"), lead), **more.pop("leads", {})}, "noise": {**QUIET, **more.pop("noise", {})}, **more}


# A candidate that truly has half of its lead at the weak tables and less than that at the strong ones: no limit refuses it, and the strong tables go on to the last look.
SLOW = win(0.22, leads={"formula": 4.5, "amateur": 4.5, "learned": 4.5}, sleep=0.3)


def rounds(lab):
    """The collector's headlines, oldest first, from whichever branch they are on. On a busy computer the next number may think that the collector is gone: then both say the same, and it stands here once."""
    return list(dict.fromkeys(x.split("A TRY: ")[1] for x in sum((lab.heads(j)[::-1] for j in range(1, lab.n + 1)), []) if re.search("A TRY: (ROUND|LOOK|THE COLL)", x)))


def whole(lab, verdict, j=1):
    page = lab.last(j)
    assert page.returncode == 0, page.stderr[-2000:]
    assert f"# The exam of the lab's candidate: {verdict}" in page.stdout, page.stdout[:3000]
    return page.stdout


# --- the two bots, the rule and the sizes ---------------------------------------------------------------------

A = "deals=2 margin=0.7 lean=0.5 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=turn+river lean-when=shut"


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    for name in ("PRACTICE", "KIT_STAGE", "KIT_DRY", "SMALL", "SETTINGS", "KIT_W", "BRANCHES", "BRANCH", "MACHINE", "COMMIT", "REMOTE", "WHERE", "BIN", "T"):
        monkeypatch.setenv(name, "")          # so that it is gone again afterwards, also where the kit itself has set it: other tests come after these
        monkeypatch.delenv(name)
    monkeypatch.setenv("W", str(tmp_path / "w"))
    os.makedirs(tmp_path / "w")


def json_at(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def said():
    """The kit's own settings, filled in as they would have been for tonight's candidate."""
    out = json_at(f"{KIT}/settings.json")
    out.update(exam="tonights", leads={"strong": 1.0, "formula": 21.0, "amateur": 4.0, "learned": 11.0}, tried=None, speed={})
    out["candidate"] = {"name": "the pieces", "strong": "next", "weak": "B", "words": A}
    return out


def on(said, **change):
    return X.chosen(copy.deepcopy({**said, **change}))


def who(said, words, **more):
    return {**said["candidate"], "words": words, **more}


@pytest.mark.parametrize("line", [A, "adviser=near adviser-and=elder adviser-when=shut", "deals=2 margin=0.7"])
def test_what_the_engine_gets_is_tonights_kits_word_for_word(said, line):
    raw = json_at("docs/research/runs/exam/pieces/settings.json")
    old, new = O.chosen({**raw, "pieces": line}), on(said, candidate=who(said, line))
    assert X.case_of(new) == O.case_of(old) and list(X.parts(new)) == [*O.parts(old), X.SHOWN]
    for name, p in O.parts(old).items():
        assert X.parts(new)[name] == (p if name != "fcpa6" else {**p, "sessions": 5000})         # the manager, 1 January 2027: 100,000 hands
        assert X.P.command(new, p, 0, 4, raw["judging"], "P", 4) == O.command(old, p, 0, 4, raw["judging"], "P", 4)
        assert sorted(X.needs(new, p)) == sorted(O.needs(old, p))


def test_a_base_with_words_of_its_own(said):
    """The next exam may play against tonight's winner: then his words stand in both bots."""
    base = {**said["base"], "name": "tonight's", "words": A}
    cfg = on(said, base=base, candidate=who(said, A.replace("lean=0.5", "lean=0.6")))
    b = X.bots(cfg)
    assert b["rival"] != b["both"] and b["rival"].replace("lean=0.5", "lean=0.6") == b["both"]
    assert X.advisers(cfg) == ["near", "elder", "other", "coarse"] and X.case_of(cfg) == "b"
    assert [x for x in X.still_open(cfg) if "attackers" in x]           # what an attacker won from the old base says nothing about this one
    assert not [x for x in X.still_open(on(said, base=base, candidate=who(said, "deals=3"), **{"attackers of": base})) if "attackers" in x]
    assert "what the candidate has that the base hasn't" in X.still_open(on(said, base=base, candidate=who(said, A)))


def test_a_bot_that_somebody_types_whole(said):
    """A name of another make: its own entry in "bots", with a file in the council's place that only it opens."""
    typed = said["bots"]["next"]["name"].replace("council:{FILE}&", "council:{FILE}&margin=0.9&").replace("|over:{FILE}", "|over:{FILE_near}")
    assert typed.count("FILE_near") == 1 or "|over:{FILE" not in said["bots"]["next"]["name"]
    typed = typed if "FILE_near" in typed else typed + "&lean=0.5&lean-on={FILE_near}"
    cfg = on(said, bots={**said["bots"], "mine": {"name": typed}}, candidate={"name": "mine", "strong": "mine", "weak": "mine", "words": ""})
    at = X.K.place_of(cfg, "near")[0]
    assert X.advisers(cfg) == ["near"] and at in X.bots(cfg)["both"] and at not in X.bots(cfg)["rival"] and X.case_of(cfg) == "both"
    assert all(at in " ".join(X.P.command(cfg, p, 0, 1, cfg["judging"], "", 4)) for p in X.parts(cfg).values() if "near" in X.needs(cfg, p))
    with pytest.raises(SystemExit, match="no such file"):
        X.bots(on(said, bots={**said["bots"], "mine": {"name": typed.replace("FILE_near", "FILE_nobody")}}, candidate={"name": "mine", "strong": "mine", "weak": "mine", "words": ""}))


NEXT = "lock=both deals=2 margin=0.7 lean=0.75 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=flop+turn+river lean-when=shut lean-known=0 lean-blank=today lean-lost=out lean-least=0.05 lean-share=0.5:flop lean-ends=hand:flop lean-ends=hand:turn adviser=near adviser-and=elder adviser-and=other adviser-and=coarse adviser-form=mean adviser-when=shut adviser-many=only book=page"
PAGE = {"page": {"at": "~/bots/five/page.book", "sha256": "0" * 64, "how": "comes through the manager"}}


def test_the_words_of_the_next_form(said, tmp_path, monkeypatch):
    """What the manager named on 1 January 2027. The book is what our own chair plays before the flop: nobody else at the table gets it, nor whoever attacks or prices."""
    cfg = on(said, files={**said["files"], **PAGE}, candidate=who(said, NEXT))
    b, p, at = X.bots(cfg), X.parts(cfg), X.K.place_of(cfg, "page")[0]
    council, thinking = b["both"].split("|over:")
    assert "&lock=both" in council and council.startswith("both:hands=") and all(f"&{x}&" in f"{thinking.split('@')[0]}&" for x in ("lean=0.75", "lean-known=0", "lean-blank=today", "lean-lost=out", "lean-least=0.05", "lean-share=0.5:flop", "lean-ends=hand:flop", "lean-ends=hand:turn", "lean-streets=flop+turn+river", "adviser-form=mean", "adviser-when=shut", "adviser-many=only", f"book={at}"))
    assert b["both"].count(at) == 1 and at.endswith("/bots/five/page.book") and b["bare"].count(at) == 1          # a file, without cards
    assert X.case_of(cfg) == "both" and X.books(cfg) == ["page"] and X.advisers(cfg) == ["near", "elder", "other", "coarse"]
    for x in p.values():
        said_ = X.P.command(cfg, x, 0, 1, cfg["judging"], "", 4)
        arms = said_.index("--arms") + 1
        assert at not in " ".join(said_[:arms] + said_[arms + 1:]) and ("page" in X.needs(cfg, x)) == (at in said_[arms])
    assert "page" in X.needs(cfg, p["fcpa6"]) and "page" in X.needs(cfg, p["formula-1"]) and "page" not in X.needs(cfg, p["check-bad"])
    alone = on(said, files={**said["files"], **PAGE}, candidate=who(said, "book=page"))
    assert X.case_of(alone) == "b" and X.bots(alone)["both"].replace(f"&book={at}", "") == X.bots(alone)["rival"]
    # Three words may come once for each round that they name, also beside one for all rounds, and nothing else gets a colon by that.
    rare = X.bots(on(said, files={**said["files"], **PAGE}, candidate=who(said, NEXT.replace("lean-least=0.05", "lean-least=0.05 lean-least=0.1:turn"))))["both"]
    assert rare == b["both"].replace("&lean-least=0.05", "&lean-least=0.05&lean-least=0.1:turn") != b["both"]
    each = X.bots(on(said, files={**said["files"], **PAGE}, candidate=who(said, NEXT.replace("lean-ends=hand:flop lean-ends=hand:turn", "lean-ends=on"))))["both"]
    assert each == b["both"].replace("&lean-ends=hand:flop&lean-ends=hand:turn", "&lean-ends=on")
    for wrong, why in (("lean-ends=files:flop lean-ends=on:flop", "names the flop twice"), ("lean-share=0.5:flop+turn lean-share=0.9:turn", "names the turn twice"), ("lean-ends=files lean-ends=on", "stands twice"), ("lean-lost=out:flop", "a sign that would end"),
                       ("lean-ends=files:flop&x=1", "a sign that would end"), ("lean-ends=hand:preflop", "a sign that would end"), ("lean-share=0.5:flop:turn", "a sign that would end")):
        with pytest.raises(SystemExit, match=why):
            X.bots(on(said, candidate=who(said, f"lean=0.5 {wrong}")))
    with pytest.raises(SystemExit, match="and no lean="):
        X.bots(on(said, candidate=who(said, "lean-ends=files:flop")))
    monkeypatch.setenv("HOME", str(tmp_path))
    with pytest.raises(SystemExit, match="MISSING: five, patch, near, elder, other, coarse, page. Without that nothing can be played here"):
        X.ready(cfg, "")
    with pytest.raises(SystemExit, match="AT_nobody}? stands in a bot's name"):
        X.bots(on(said, candidate=who(said, "book=nobody")))
    with pytest.raises(SystemExit, match="A file is named by its name"):
        X.bots(on(said, candidate=who(said, "book=/root/page.book")))


def test_a_word_is_looked_for_where_it_belongs(said, tmp_path, monkeypatch):
    """The engine of a commit that hasn't got a word yet is found out before anybody starts: the same word elsewhere in it is no help."""
    for x, text in (("search/src/over", '"book" "lean"'), ("search/src/seat6", ""), ("search/src/lean", '"known" "lost" "ends"'), ("search/src/adviser", '"least"'), ("council/src/agent", '"lock"'), ("blueprint/src/table_play", '"small-fifth"')):
        os.makedirs(os.path.dirname(at := tmp_path / f"engine/crates/{x}.rs"), exist_ok=True)
        at.write_text(text)
    frozen = {x: {**y, "page": os.path.join(ROOT, KIT, y["page"])} for x, y in said["bots"].items() if x != "about"}
    monkeypatch.setattr(X.K, "ROOT", str(tmp_path))
    cfg = lambda words, reads="": on(said, bots=frozen, files={**said["files"], **PAGE}, candidate=who(said, words, reads=reads))
    X.right(cfg("lock=both book=page", "small-fifth"))
    for word, place, at in (("book", "thinking", "search/src/over"), ("lock", "council", "council/src/agent")):
        text = (tmp_path / f"engine/crates/{at}.rs").read_text()
        (tmp_path / f"engine/crates/{at}.rs").write_text("")
        (tmp_path / "engine/crates/search/src/seat6.rs").write_text(text)          # another program's word of the same name
        with pytest.raises(SystemExit, match=f"the engine of this commit doesn't know {word}= in the {place}"):
            X.right(cfg("lock=both book=page"))
        (tmp_path / f"engine/crates/{at}.rs").write_text(text)
    X.right(cfg("lean=0.5 lean-lost=out lean-ends=on:flop"))
    with pytest.raises(SystemExit, match="doesn't know lean-least= in the thinking"):        # the adviser has a word least
        X.right(cfg("lean=0.5 lean-least=0.05"))
    with pytest.raises(SystemExit, match="can't read a file with big-between"):
        X.right(cfg("lock=both book=page", "big-between"))


def test_a_bot_that_reads_our_file_otherwise(said):
    """The engine has other words for how our file is read: then the council and the thinking both have them, and nobody else."""
    cfg = on(said, candidate=who(said, "", reads="small-folds+small-folds-many"))
    b, was, now = X.bots(cfg), f"read={said['read']}&", f"read={said['read']}+small-folds+small-folds-many&"
    assert b["rival"].replace(was, now) == b["both"] and b["both"].count(now) >= 2 and X.bots(cfg, "weak")["rival"].replace(was, now) == X.bots(cfg, "weak")["both"]
    assert all(now not in b[x] for x in ("on", "file", "file or council", "other dice", "thinker", "minds"))         # the ruler and everybody else are as they were
    assert X.case_of(cfg) == "both" and "what the candidate has that the base hasn't" not in X.still_open(cfg)
    X.right(on(said, candidate=who(said, A, reads="small-folds")))
    for reads, why in (("no-such-word", "can't read a file with no-such-word"), ("small-folds+small-folds", "reads small-folds"), ("tiny-first", "reads tiny-first"), ("x&map=0", "reads x&map=0"), ("book:page", "reads book:page")):
        with pytest.raises(SystemExit, match=re.escape(why)):
            X.right(on(said, candidate=who(said, A, reads=reads)))


def test_a_program_that_builds_a_bot_wrongly_is_found_out(said, monkeypatch):
    """A name from which its words are taken out again has to be the frozen bot, letter for letter: here somebody has broken the function that puts them in."""
    cfg = on(said, candidate=who(said, A, reads="small-folds"))
    X.right(cfg)
    built = X.P.with_pieces
    monkeypatch.setattr(X.P, "with_pieces", lambda name, words: built(name, words).replace("&lent=1&", "&", 1) if words else built(name, words))
    with pytest.raises(SystemExit, match="without its words the candidate isn't next any more"):
        X.right(cfg)


def test_the_shown_table(said):
    """Five of `second` who think: in no line of the rule, as many evenings as its error asks for, and its noise is measured in the practice like everybody's."""
    cfg = on(said)
    p = X.parts(cfg)[X.SHOWN]
    words = X.P.command(cfg, p, 0, 4, cfg["judging"], "P", 4)
    table, second = words[words.index("--table") + 1], X.K.place_of(cfg, "second")
    assert table == f"minds:over:{cfg['searchers']['D']['search']}&unless=lost@blueprint:{second[0]}?tables={second[1]}&read={cfg['strangers read']}&map=1" and "council" not in table and "lean" not in table
    like = X.P.command(cfg, X.parts(cfg)["think-1"], 0, 4, cfg["judging"], "P", 4)
    assert [x for x, y in zip(like, words) if x != y] == [like[like.index("--table") + 1], like[like.index("--seed") + 1]] and len(like) == len(words)
    d = X.design_of(cfg)
    assert X.SHOWN not in d["tables"] and not [c for c in [*d["limits"], *(c for w in d["wins"].values() for t in w.values() for c in t)] if X.SHOWN in c["tables"]]
    assert X.SHOWN in X.beside({**cfg, "design": d}) and X.is_measured(p)
    error = lambda c: 100 * c["noise"]["strong second thinks"] / (X.parts(c)[X.SHOWN]["sessions"] * 300) ** 0.5
    assert 0.48 < error(cfg) <= 0.5
    loud = {**cfg, "noise": {**cfg["noise"], "strong second thinks": 5.0}}
    assert 50 < 4 * X.P.hours_of(loud, X.parts(loud)[X.SHOWN]) <= 60 and error(loud) > 1
    places = [(q["place"], q["from"]) for q in X.parts(cfg).values()]
    assert places.count((p["place"], p["from"])) == 1 and p["place"] < 40 and p["place"] not in {q["place"] for q in X.parts(cfg).values() if q is not p and q["name"] != X.SHOWN}


def test_a_word_that_tonights_kit_doesnt_know(said):
    with pytest.raises(SystemExit):
        X.bots(on(said, candidate=who(said, "later=3")))
    cfg = on(said, candidate=who(said, "later=3"), **{"new words": {"about": "", "later": "council"}})
    assert "&later=3" in X.bots(cfg)["both"].split("|over:")[0] and X.case_of(cfg) == "a"


def test_the_rule_is_tonights(said):
    """With every condition read once, on the whole sizes, the design refuses and passes whatever pieces.py's rule does, for made-up figures on both sides of every line."""
    raw = json_at("docs/research/runs/exam/pieces/settings.json")
    old, dice, seen = O.chosen(raw), random.Random(5), set()
    cfg = on(said, **{"attackers": copy.deepcopy(said["attackers"])})
    d = X.design_of(cfg)
    d.update({"noise look": False, "futility": False})
    for tests in d["wins"].values():
        for c in sum(tests.values(), []):
            c.pop("looks", None)
    for t in d["tables"].values():
        t.pop("win", None)
        t["once"] = 10
    for _ in range(400):
        level, rows = {k: dice.choice([-1.5, 0, 0.5, 2, 5]) for k in ("strong", "formula", "amateur", "learned")}, {}
        one = {t: dice.uniform(-1, 1) for t in X.P.STRONG}
        for t in d["tables"]:
            p = X.parts(cfg)[t]
            lead = {"fcpa6": dice.uniform(-3, 9), "wide-t": dice.uniform(-20, 90)}.get(t, level.get(p["by"], 0) + one.get(p.get("table"), 0) * dice.choice([0, 1, 1.5]))
            rows[t] = [dice.gauss(lead, 3) for _ in range(10)]
        figs = {"check-bad": O.K.Fig(-60, 1), "check-mixed": O.K.Fig(5, 1), "check-strong": O.K.Fig(1, 1), **{t: O.K.Fig((f := X.L.of_sessions(r)).mean, f.se) for t, r in rows.items()}}
        figs.update({k: O.K.Fig(-60.0 if "ruler" in k else 0.0, 1.0) for k in O.parts(old) if k not in figs})
        figs.update({f"{k} apart": O.K.Fig(0.0, 1.0) for k in O.parts(old)})
        fails = [w for w in O.judged(old, figs)[1] if "clear win" not in w and w not in O.looks(old, figs)]
        verdict, won, refused = X.L.verdict(X.L.follow(d, X.L.Rows(rows)))
        clear = [w for w in O.judged(old, figs)[1] if w.startswith("a clear win")]
        assert (len(refused), len(won)) == (len(fails), len(clear)), (fails, refused, clear, won)
        seen.add((verdict, len(refused) > 0, len(won)))
    assert {("passes", False, 1), ("passes", False, 2), ("don't adopt", True, 0), ("don't adopt", True, 1), ("don't adopt", False, 0)} <= seen


# --- who plays what ---------------------------------------------------------------------------------------------

@pytest.fixture
def cfg(said):
    """As the counted half sees the settings, if the practice measured what they expect."""
    design, _, words = X.closing(on(said), {"noise": {}, "seconds": {}})
    return X.with_closing(on(said, open=[]), {"design": design, "closed": words})


def test_the_pieces_lie_on_one_grid(cfg):
    """Whatever a look says: the pieces of fewer sessions are the first ones of more. They reach as far as the look asks, and the attackers end with the plan."""
    for name in cfg["design"]["tables"]:
        fixed, n = cfg["design"]["tables"][name].get("fixed"), X.parts(cfg)[name]["sessions"]
        long = X.pieces(cfg, name, n)
        for upto in (1, 7, n // 4, n // 2, n):
            some = X.pieces(cfg, name, upto)
            assert some == long[:len(some)] and sum(p[2] for p in some) >= upto > sum(p[2] for p in some[:-1])
        assert not fixed or sum(p[2] for p in long) == n
        assert all(p[2] % 4 == 0 for p in long[:-1]) and [p[1] for p in long] == [sum(q[2] for q in long[:i]) for i in range(len(long))]
        assert all(4 < X.minutes(cfg, p) < 45 for p in long[:-1]), (name, X.minutes(cfg, long[0]))
    for name in X.beside(cfg) + X.beside(cfg, shown=True):
        assert sum(p[2] for p in X.whole(cfg, [name])) == X.parts(cfg)[name]["sessions"]


def test_every_piece_is_dealt_once_and_to_somebody_who_has_its_files(cfg):
    files = {1: "bot", 2: "second"}
    can = lambda j, name: files.get(j, "nothing") not in name
    some = X.all_of(cfg, {t: x["once"] for t, x in cfg["design"]["tables"].items()})
    dealt = X.shares(cfg, some, 5, can)
    assert sorted(tuple(p) for x in dealt.values() for p in x) == sorted(some)
    assert all(can(int(j), p[0]) for j, x in dealt.items() for p in x)
    load = [sum(X.minutes(cfg, p) for p in x) for x in dealt.values()]
    assert max(load) - min(load) < 45
    assert X.shares(cfg, some, 5, can, alive=[2, 4])["1"] == [] and X.shares(cfg, some, 5, can) == dealt


def test_a_slow_machine_gets_less_and_is_helped_first(said, cfg):
    whole_, cfg = cfg, on(said, speed={"about": "", "2": 0.5, "4": 0.67})
    some = [x for name in X.parts(cfg) for x in X.pieces(cfg, name, min(24, X.parts(cfg)[name]["sessions"]))]
    dealt = X.shares(cfg, some, 5, lambda j, name: True)
    assert sorted(tuple(p) for x in dealt.values() for p in x) == sorted(some)
    hours = {j: sum(X.lasts(cfg, p) for p in x) for j, x in dealt.items()}
    assert hours["2"] < 0.65 * hours["1"] and hours["4"] < 0.85 * hours["1"]
    through = {j: h / X.speed(cfg, j) for j, h in hours.items()}
    assert max(through.values()) - min(through.values()) < 2 * max(X.lasts(cfg, p) for p in some)
    even = X.shares(on(said), some, 5, lambda j, name: True)
    assert X.shares(on(said, speed={"about": "", "7": 0.5}), some, 5, lambda j, name: True) == even          # a number that isn't among them
    # Two who owe the same hands: the slow one takes longer over them, so he is helped.
    one, two = [list(x) for x in some[:2]], [list(x) for x in some[2:4]]
    say = {**X.first_said(whole_, 3), "shares": {"1": [], "2": one, "3": two}, "later": {"1": [], "2": [], "3": []}}
    slow = lambda j: {**whole_, "speed": {str(j): 0.1}}
    assert list(turn(slow(2), say, 1)[0]) == one[-1] and list(turn(slow(3), say, 1)[0]) == two[-1]


def test_a_try_may_have_stand_ins_and_says_so(said, tmp_path, monkeypatch, capsys):
    """Not every machine has every file. Others of the same kind show as well that the engine knows the words, but it is written down who stood in, and nobody stands in for our own file."""
    at, them = tmp_path / "stand-ins.json", {"near": {"at": "~/x.bps", "sha256": "0" * 64, "cards": "k10"}, "second": {"at": "~/y.bps", "sha256": "1" * 64, "cards": "k10"}}
    at.write_text(json.dumps(them))
    cfg = on(said)
    assert X.with_stand_ins(cfg) is cfg
    monkeypatch.setenv("STAND_INS", str(at))
    new = X.with_stand_ins(cfg)
    assert new["stand-ins"] == ["near", "second"] and new["files"]["near"] == them["near"] and new["files"]["elder"] == cfg["files"]["elder"] and "stand-ins" not in cfg
    assert "/x.bps" in X.bots(new)["both"] and "/x.bps" not in X.bots(cfg)["both"] and X.tried(new) == X.tried(cfg)
    for bad in ({"five": them["near"]}, {"patch": them["near"]}, {"nobody": them["near"]}, {"near": {**them["near"], "words": "x"}}):
        at.write_text(json.dumps(bad))
        with pytest.raises(SystemExit, match="can't have a stand-in"):
            X.with_stand_ins(cfg)


def test_a_try_after_changed_settings_has_a_folder_of_its_own(said, monkeypatch, tmp_path):
    """The first real try of everything stopped at its first part: the short one before it had left rows that were begun with other leads, and no row is carried on with other settings than it was begun with."""
    cfg = on(said)
    at = X.try_folder(cfg)
    assert X.try_folder(json.loads(json.dumps(cfg))) == at
    others = {**cfg, "speed": {"8": 0.5}}, {**cfg, "session": cfg["session"] + 1}, {**cfg, "stand-ins": ["near"]}
    assert len({at, *map(X.try_folder, others)}) == 4 and all(X.tried(x) == X.tried(cfg) for x in others)


def lists(n, **more):
    return {j: {"machine": j, "at": 99_990.0, "playing": None, "died": [], "cannot": [], "done": [], **more.get(f"m{j}", {})} for j in range(1, n + 1)}


def turn(cfg, said, i, now=100_000.0, can=lambda name: True, **more):
    every = lists(3, **more)
    return X.next_piece(cfg, said, i, every[i], {j: x for j, x in every.items() if j != i}, now, 0.0, can)


def test_the_order_in_which_a_machine_plays(cfg):
    said = X.first_said(cfg, 3)
    share, later = ({int(j): [list(p) for p in x] for j, x in said[k].items()} for k in ("shares", "later"))
    assert turn(cfg, said, 2) == (tuple(share[2][0]), "own")
    assert turn(cfg, said, 2, m2={"done": share[2][:1]}) == (tuple(share[2][1]), "own")
    assert turn(cfg, said, 2, m3={"playing": [*share[2][0], 99_000]})[0] == tuple(share[2][1])            # somebody helps with it already
    assert turn(cfg, said, 2, m2={"died": [share[2][0]]})[0] == tuple(share[2][1])                       # what crashed once comes last
    crashed, mine = {"died": [share[3][0], share[3][0]]}, {"done": share[1] + later[1]}
    assert turn(cfg, said, 1, m1=mine, m2=crashed, m3={"at": 0.0})[0] == tuple(share[3][0])
    assert turn(cfg, said, 1, m1=mine, m2=crashed, m3={"at": 0.0, **crashed})[0] == tuple(share[3][1])   # four times are enough
    done = {"done": share[2]}
    assert turn(cfg, said, 2, m2=done) == (tuple(later[2][0]), "own, ahead")                              # needed whatever the look says
    silent = {"at": 100_000.0 - X.DEAD - 1}
    piece, whose = turn(cfg, said, 2, m2=done, m3=silent)
    assert whose == "a machine's that is gone" and list(piece) in share[3]
    piece, whose = turn(cfg, said, 2, m2={"done": share[2] + later[2]}, m1={"done": share[1][:-3]})
    assert whose == "somebody else's" and list(piece) == share[3][-1]                                     # whoever owes the most, from his end
    all_ = {"done": sum(share.values(), [])}
    assert turn(cfg, said, 2, m2={"done": later[2]}, m1=all_)[1] == "somebody else's, ahead"
    every = {"done": sum(share.values(), []) + sum(later.values(), [])}
    assert turn(cfg, said, 2, m1=every) == "wait"                                                         # until the collector has spoken
    assert turn(cfg, {**said, "stopped": "odd rows"}, 2) is None
    assert turn(cfg, said, 2, can=lambda name: False) == "wait"
    over = X.spoken(cfg, 3, lambda j, name: True, X.union([every]), stage=5, round=4, split={}, play={}, ahead={}, over=True)
    left = X.needed(cfg, over)
    assert turn(cfg, over, 2, m1={"done": [list(p) for p in left]}, can=lambda name: name not in X.beside(cfg, shown=True)) is None


def test_a_table_and_its_repeat_are_two_machines(cfg):
    said = X.first_said(cfg, 3)
    again = next(name for name, p in X.parts(cfg).items() if "again" in p)
    first = X.parts(cfg)[again]["again"]
    for i in (1, 2, 3):
        seen = [tuple(p) for j in ("shares", "later") for p in said[j][str(i)]]
        mine = [p for p in X.pieces(cfg, first, 8)]
        got = turn(cfg, said, i, **{f"m{i}": {"done": [list(p) for p in seen + mine if p[0] != again]}})
        assert got == "wait" or got[0][0] != again or not [p for p in seen if p[0] == again] or got[1] == "what is left"


def test_nobody_waits_for_ever_for_what_nobody_can_play(cfg):
    said = X.first_said(cfg, 3)
    p = list(said["shares"]["1"][0])
    assert not X.stuck(cfg, said, lists(3).values())
    assert "no machine has" in X.stuck(cfg, said, lists(3, **{f"m{j}": {"cannot": [p[0]]} for j in (1, 2, 3)}).values())
    assert not X.stuck(cfg, said, lists(3, m1={"cannot": [p[0]]}, m2={"cannot": [p[0]]}).values())
    assert "crashed wherever" in X.stuck(cfg, said, lists(3, **{f"m{j}": {"died": [p, p]} for j in (1, 2, 3)}).values())
    assert "crashed wherever" in X.stuck(cfg, said, lists(3, m1={"died": [p, p]}, m2={"died": [p, p]}).values())      # four times are enough, whoever it was


# --- the collector ------------------------------------------------------------------------------------------------

def made_up(cfg, play, lead, seed=3):
    """{table: [[bb/100, seconds, hands] ..]}, as the collector joins them, with the same luck for every lead."""
    d, out = cfg["design"], {}
    for t, n in play.items():
        x, dice = d["kinds"][d["tables"][t]["kind"]], random.Random(f"{seed} {t}")
        out[t] = [[lead + dice.gauss(0, 100 * x["noise"] / 300 ** 0.5), 300 * x["seconds"], 300] for _ in range(n)]
    return out


def test_the_collector_can_tell_nobody_who_is_ahead(cfg):
    """After round 1 it says the same to the letter whether the candidate is far ahead or far behind, and after that only the looks' words."""
    first, who = X.first_said(cfg, 3), {"n": 3, "can": lambda j, name: True}
    two = [C.step(cfg, first, made_up(cfg, first["play"], lead), **who) for lead in (-50.0, 50.0)]
    assert json.dumps(two[0]) == json.dumps(two[1]) and two[0][0]["split"]["split"] and two[0][0]["round"] == 0
    after = two[0][0]
    for lead in (-50.0, 1.0, 1.05, 50.0):
        rows = made_up(cfg, after["play"], lead)
        new, pages, headline = C.step(cfg, after, rows, **who)
        text = json.dumps({k: v for k, v in new.items() if k != "split"}) + json.dumps(pages) + headline
        means = [f"{sum(x[0] for x in r) / len(r):.{k}f}" for r in rows.values() for k in (1, 2, 3)]
        assert new["round"] >= 1 and new["split"] == after["split"] and not [m for m in means if re.search(rf"(?<![\d.]){re.escape(m)}(?![\d])", text) and "." in m]
        assert not re.search(r"bb/100|±", text)
    with open(os.path.join(ROOT, KIT, "collector.py"), encoding="utf-8") as f:
        code = f.read()
    assert "print" not in re.sub(r'""".*?"""', "", code, flags=re.S) and "last_page" not in code and "verdict" not in code


def test_the_collector_waits_for_rows_that_didnt_come(cfg):
    first, who = X.first_said(cfg, 3), {"n": 3, "can": lambda j, name: True}
    rows = made_up(cfg, first["play"], 1.0)
    short = {**rows, "second-1": rows["second-1"][:-1]}
    with pytest.raises(C.Short):
        C.step(cfg, first, short, **who)
    after = C.step(cfg, first, rows, **who)[0]
    with pytest.raises(C.Short):          # the same rows again: no new round, so no new word
        C.step(cfg, {**after, "round": 1}, rows, **who)


def test_odd_rows_stop_the_exam(cfg):
    head = {**X.K.made_by(cfg), "files": {"five": "a"}}
    row = {"number": 0, "hands": 300, "seconds": 1.0, "arms": [{"odd": 0}], "each": []}
    good = {"small-1": ([head], {0: row}), "bot-1": ([head], {0: row})}
    assert C.unsound(cfg, good) == ""
    assert "different settings or engines" in C.unsound(cfg, {**good, "bot-1": ([{**head, "engine": "other"}], {0: row})})
    assert "different settings or engines" in C.unsound(cfg, {"bot-1": ([{**head, "settings": "other"}], {0: row})})
    assert "two different files" in C.unsound(cfg, {**good, "bot-1": ([{**head, "files": {"five": "b"}}], {0: row})})
    assert "bot-1: a bot said something else" in C.unsound(cfg, {**good, "bot-1": ([head], {0: {**row, "arms": [{"odd": 1}]}})})


def test_nobody_looks_before_the_last_word_lies_on_a_branch(cfg, monkeypatch):
    """A push that doesn't go through holds the collector up: what it said and what it has joined are on a branch before it says more."""
    now, seen = [X.first_said(cfg, 1)], []

    class Eyes:
        lists, i = {}, 1
        look, newest = (lambda self: self), (lambda self, n: now[0])
    monkeypatch.setenv("BRANCHES", "claude/lab-1")
    for name, what in {"Others": lambda *a: Eyes(), "PAUSE": 0, "needed": lambda *a: [], "my_list": lambda *a: lists(1)[1], "push": lambda *a: seen.append("push") or len(seen) > 3, "write": lambda path, x: now.__setitem__(0, x)}.items():
        monkeypatch.setattr(X, name, what)
    monkeypatch.setattr(C, "word", lambda *a: seen.append("word") or ({**now[0], "stopped": "the end of this test"}, {}, "a headline"))
    C.watch(cfg, 1, 1)
    assert seen == ["push"] * 4 + ["word", "push"]


def test_a_session_that_was_played_twice_has_to_be_the_same(cfg, tmp_path):
    def machine(j, *pieces):
        os.makedirs(at := tmp_path / "got" / str(j))
        for first, lead in pieces:
            rows = [{"number": n, "hands": 300, "seconds": float(j), "arms": [{"chips": lead + n, "ways": [0, 0, 0], "forks": 1, "odd": 0, "thinking": float(j), "pricing": 0.0}], "each": []} for n in range(first, first + 4)]
            for name, text in (("small-1.json", "{}"), (f"small-1.{first}-4.jsonl", "".join(json.dumps(r) + "\n" for r in rows))):
                (tmp_path / name).write_text(text)
            with tarfile.open(at / f"small-1.{first}-4.tar.xz", "w:xz") as tar:
                for name in ("small-1.json", f"small-1.{first}-4.jsonl"):
                    tar.add(tmp_path / name, name)
    machine(1, (0, 1.0), (4, 1.0), (12, 1.0))
    machine(2, (4, 1.0))
    got = X.load(cfg, str(tmp_path / "got"))
    assert [r["number"] for r in X.in_a_row(got, "small-1")] == list(range(8)) and len(got["small-1"][1]) == 12 and X.in_a_row(got, "small-2") == []      # as far as there is no gap; who was faster doesn't matter
    machine(3, (0, 2.0))
    with pytest.raises(SystemExit, match="small-1: session 0 was played twice and came out different"):
        X.load(cfg, str(tmp_path / "got"))


def test_who_is_the_collector(cfg):
    now, every = 100_000.0, lists(4)
    assert [C.rank(cfg, every, i, 4, now, 0.0) for i in (1, 2, 3, 4)] == [0, 1, 2, 3]
    every[1]["at"] = every[3]["at"] = now - X.DEAD - 1
    assert [C.rank(cfg, every, i, 4, now, 0.0) for i in (2, 4)] == [0, 1]
    assert [C.rank({**cfg, "collector": 4}, every, i, 4, now, 0.0) for i in (2, 4)] == [1, 0]


# --- the practice and the closing ------------------------------------------------------------------------------------

def practice_rows(cfg, noise, lead=0.0, seconds=1.0, seed=8):
    """What the collector joins at the end of a practice: {part: [[bb/100, core seconds, hands] ..]}, with the same luck for every lead. ``noise``: big blinds a hand, by kind of table."""
    with X.in_the_practice(cfg) as first:
        out = {}
        for t, p in X.parts(first).items():
            dice, one = random.Random(f"{seed} {t}"), noise.get(X.P.key_of(cfg, p), 1.0)
            out[t] = [[lead + dice.gauss(0, 100 * one / p["hands"] ** 0.5), p["hands"] * seconds, p["hands"]] for _ in range(p["sessions"])]
        return first, out


TONIGHT = {"strong small": 0.75, "strong second": 1.27, "strong bot": 0.55, "strong think": 0.55, "strong second thinks": 1.3, "weak formula": 3.4, "weak amateur": 2.4, "weak learned": 1.7, "fcpa6": 4.8, "wide-t": 3.0}


def test_the_practice_plays_every_part_and_measures_every_kind_once(said):
    """Every part of the exam, and nothing else, with practice cards, in a folder of its own; and no word of it is left in the program afterwards."""
    cfg, was = on(said), dict(os.environ)
    with X.in_the_practice(cfg) as first:
        all_ = X.parts(first)
        assert list(all_) == [*O.parts(O.chosen({**json_at("docs/research/runs/exam/pieces/settings.json"), "pieces": A})), X.SHOWN] and {"check-bad", "check-mixed", "check-strong"} < set(all_)
        long = {name for name, p in all_.items() if X.is_measured(p)}
        assert sorted(X.P.key_of(cfg, all_[t]) for t in long) == sorted([*X.design_of(cfg)["kinds"], "strong second thinks"])
        assert {t: (all_[t]["sessions"], all_[t]["hands"]) for t in ("small-1", "amateur-1", "fcpa6", "wide-t", "small-2", "check-bad")} == {"small-1": (24, 300), "amateur-1": (24, 300), "fcpa6": (1000, 20), "wide-t": (12, 20), "small-2": (4, 12), "check-bad": (4, 12)}
        assert X.K.practice() and not X.dry() and X.rows_path(cfg).endswith("rows/tonights-first") and X.K.work() == os.path.join(was["W"], "first")
        now = X.first_said(first, 17)
        assert sorted(tuple(p) for x in now["shares"].values() for p in x) == sorted(x for t in all_ for x in X.pieces(first, t, all_[t]["sessions"])) and not any(now["later"].values())
        load = [sum(X.lasts(first, p) for p in x) for x in now["shares"].values()]
        assert max(load) < 75 and max(load) - min(load) < 20                 # minutes: the night's first hour
        seeds = X.P.command(first, all_["amateur-1"], 0, 4, cfg["practice"], "", 4)
        assert seeds[seeds.index("--players") + 1] == str(cfg["practice"]["players"][0]) and seeds[seeds.index("--seed") + 1] == str(cfg["practice"]["deals"])
    assert dict(os.environ) == was and not X.practising()
    monkey = {**was, "PRACTICE": "1"}
    os.environ.update(monkey)
    with X.in_the_practice(cfg):
        assert X.dry() and X.rows_path(cfg).endswith("rows/tonights-try-first")
    assert X.dry() and X.rows_path(cfg).endswith("rows/tonights-try")


def test_the_practice_says_the_noise_and_nothing_of_who_is_ahead(said):
    """What the collector says at its end is the same to the letter whether the candidate is far ahead or far behind."""
    cfg, words = on(said), []
    for lead in (-50.0, 50.0):
        first, rows = practice_rows(cfg, TONIGHT, lead)
        with X.in_the_practice(cfg):
            words.append(C.step(first, X.first_said(first, 3), rows, n=3, can=lambda j, name: True))
    assert json.dumps(words[0]) == json.dumps(words[1])
    state, pages, headline = words[0]
    assert state["over"] and state["design"]["measured"]["noise"].keys() == TONIGHT.keys() and headline.startswith("THE EXAM IS CLOSED") and "**any of them,** at most" in pages["closing.md"]
    for kind, got in state["design"]["measured"]["noise"].items():
        assert 0.6 < got / TONIGHT[kind] < 1.6, kind
    counted = X.with_closing(cfg, state)
    assert counted["noise"]["fcpa6"] == state["design"]["measured"]["noise"]["fcpa6"] and counted["seconds"]["weak formula"] == 1.0 and X.parts(counted)["fcpa6"]["sessions"] == state["design"]["tables"]["fcpa6"]["once"] >= 5000
    assert X.K.made_by(counted)["settings"] != X.K.made_by(cfg)["settings"]          # rows that were sized another way are no rows of this exam
    shown = X.parts(counted)[X.SHOWN]["sessions"]
    assert 100 * counted["noise"]["strong second thinks"] / (shown * 300) ** 0.5 <= 0.5 and f"five of `second` who think, {shown * 300:,} hands for an error of 0." in pages["closing.md"]


def test_an_attackers_noise_counts_one_error_up_and_nothing_counts_for_less_than_half(said):
    cfg = on(said)
    _, rows = practice_rows(cfg, TONIGHT)
    sd = lambda t: (sum((y - sum(x[0] for x in rows[t]) / len(rows[t])) ** 2 for y, _, _ in rows[t]) / (len(rows[t]) - 1)) ** 0.5 * rows[t][0][2] ** 0.5 / 100
    got = X.noise_of(cfg, rows)["noise"]
    assert abs(got["strong small"] - sd("small-1")) < 1e-5 and abs(got["weak formula"] - sd("formula-1")) < 1e-5
    assert 1.01 * sd("fcpa6") < got["fcpa6"] < 1.04 * sd("fcpa6") and 1.05 * sd("wide-t") < got["wide-t"]
    low = X.noise_of(cfg, practice_rows(cfg, dict.fromkeys(TONIGHT, 0.0))[1])["noise"]
    assert low == {k: float(f"{cfg['noise'][k] / 2:.6g}") for k in TONIGHT}


def test_it_doesnt_close_where_a_bot_as_good_as_the_base_would_be_refused(said):
    """Tonight's exam would have been stopped here: with fcpa6's 20,000 hands and its weak tables."""
    cfg = on(said)
    noise = {"noise": TONIGHT, "seconds": {}}
    design, page, words = X.closing(cfg, noise)
    some, any_ = X.S.refusals(design)
    assert max(p for _, _, p in some) <= 0.15 and any_ <= 0.25 and f"{any_:.0%} of the time at most" in words
    assert len(some) == len(X.design_of(cfg)["limits"]) == 12 and all(f"| {name} |" in page for name, _, _ in some)
    design_ = design
    for cap in (270, 600):
        design, page, words = X.closing(on(said, level={**said["level"], "hours": cap}), noise)
        assert design is None and f"{cap} are allowed" in words and re.search(r"Most of them: five of formula 3\d\d,\d00 hands \(\d{3} core hours\)", words) and "the four strong tables" in page and "five of amateur" in page
    # What his own test before the exam asks for him is typed in as his sessions: he may get more, never less.
    assert X.design_of(cfg)["tables"]["fcpa6"]["once"] == 5000 < design_["tables"]["fcpa6"]["once"] < 12500
    floor, _, _ = X.closing(on(said, sessions={**said["sessions"], "fcpa6": 12500}), noise)
    assert floor["tables"]["fcpa6"]["once"] == 12500 and X.S.refusals(floor)[1] <= 0.25
    loud = X.closing(cfg, {"noise": {**TONIGHT, "fcpa6": 200.0}, "seconds": {}})
    assert loud[0] is None and re.search(r"Most of them: fcpa6, more than from the base [\d,]+ hands", loud[2])
    old = X.design_of(on(said, sessions={**said["sessions"], "fcpa6": 1000}, **{"by case": {**said["by case"], "both": {**said["by case"]["both"], "noise": {**said["by case"]["both"]["noise"], **TONIGHT}}}}))
    assert 0.6 < dict((n, p) for n, _, p in X.S.refusals(old)[0])["fcpa6, more than from the base"] < 0.8 and X.S.refusals(old)[1] > 0.9


def test_a_part_is_opened_with_the_counted_seeds_and_without_a_hand(said, tmp_path, monkeypatch):
    """The two parts of the night before: they had run on practice cards, and the engine refused them on counted seeds alone."""
    cfg, bins = on(said), tmp_path / "bin"
    kit_lab.programs(str(bins), {"judging": [str(x) for x in said["judging"]["players"]]})
    monkeypatch.setenv("PRACTICE", "1")
    for name, p in X.parts(cfg).items():
        X.door(cfg, p, str(bins), 1)
    assert os.environ["PRACTICE"] == "1"
    monkeypatch.setattr(X.P, "ways", lambda c, p: "own,all")          # as it stood in the closed kit
    for name in ("check-bad", "check-mixed", "amateur-1"):
        with pytest.raises(X.B.Crashed, match=f"{name} doesn't open with the counted seeds: .*nobody looks into those players"):
            X.door(cfg, X.parts(cfg)[name], str(bins), 1)
    X.door(cfg, X.parts(cfg)["check-strong"], str(bins), 1)
    kit_lab.programs(str(bins), {"deals anyway": 12})
    with pytest.raises(X.B.Crashed, match="small-1 doesn't open with the counted seeds: it dealt a hand, though it was asked for none"):
        X.door(cfg, X.parts(cfg)["small-1"], str(bins), 1)


# --- before the first hand, and after the last -----------------------------------------------------------------------

def test_it_is_ready_only_when_everything_is_known_and_tried(said, monkeypatch):
    monkeypatch.setattr(X.K, "made_by", lambda cfg: {"engine": "e", "settings": "s"})
    with pytest.raises(SystemExit, match="haven't been tried"):
        X.ready_to_go(said)
    done = {**said, "tried": {"two": {k: said[k] for k in ("base", "candidate")}, "engine": "e", "not tried": []}}
    new, page = X.ready_to_go(copy.deepcopy(done))
    assert new == {**done, "open": []} and page.startswith("**Estimated, with the noise that the settings expect.**") and "Beside them" in page and "WOULDN'T CLOSE" not in page
    assert "**IT WOULDN'T CLOSE:** " in X.ready_to_go(copy.deepcopy({**done, "level": {**done["level"], "hours": 300}}))[1]          # said, and the practice has the last word
    X.checked(X.chosen(copy.deepcopy(new)))
    for change, why in (({"exam": ""}, "exam's name"), ({"candidate": {**said["candidate"], "name": ""}}, "the candidate's name"), ({"candidate": {**said["candidate"], "words": ""}}, "has that the base hasn't"), ({"judging": None}, "the seeds"), ({"seeds spent": [said["judging"]["deals"]]}, "dealt an exam before"),
                        ({"judging": json_at("docs/research/runs/exam/pieces/settings.json")["judging"]}, "dealt an exam before")):
        with pytest.raises(SystemExit, match=why):
            X.ready_to_go(copy.deepcopy({**done, **change}))
    with pytest.raises(SystemExit, match="more on a machine that has all files"):
        X.ready_to_go({**done, "tried": {**done["tried"], "not tried": ["second-1"]}})
    with pytest.raises(SystemExit, match="haven't been tried"):
        X.ready_to_go({**done, "tried": {**done["tried"], "engine": "another"}})
    monkeypatch.setattr(X.K, "made_by", lambda cfg: {"engine": "e+", "settings": "s"})
    with pytest.raises(SystemExit, match="aren't committed"):
        X.ready_to_go({**done, "tried": {**done["tried"], "engine": "e+"}})


def test_nobody_carries_the_file_of_somebody_at_the_table(said):
    his = said["files"]["small"]["sha256"]
    with pytest.raises(SystemExit, match="NOT PLAYED"):
        X.right(on(said, files={**said["files"], "near": {**said["files"]["near"], "sha256": his}}))
    with pytest.raises(SystemExit, match="NOT PLAYED"):
        X.right(on(said, files={**said["files"], "near": {**said["files"]["near"], "sha256": said["other forms"]["second"][0]}}))
    with pytest.raises(SystemExit, match="our own"):
        X.right(on(said, files={**said["files"], "near": {**said["files"]["near"], "sha256": said["files"]["five"]["sha256"]}}))


def test_a_list_names_only_what_is_packed(said, tmp_path, monkeypatch):
    """A piece ends while the other program of this machine packs (a collector that died in just that second, 1 January 2027): it may not be on the list before its rows are there."""
    cfg, rows = on(said), tmp_path / "rows"
    monkeypatch.setenv("W", str(tmp_path))
    monkeypatch.setattr(X.K, "rows_at", lambda: str(rows))
    rows.mkdir()
    ends = lambda name: [(rows / f"{name}{x}").write_text("{}\n") for x in (".json", ".0-20.jsonl")]
    ends("small-1")
    opened = X.tarfile.open
    monkeypatch.setattr(X.tarfile, "open", lambda *a, **k: (ends("bot-2"), opened(*a, **k))[1])
    for there in (["small-1"], ["bot-2", "small-1"]):
        X.pack(cfg, 1)
        assert [x[0] for x in json.loads(open(os.path.join(X.packed(), "machine-1.json")).read())["done"]] == there
        assert sorted(x for x in os.listdir(X.packed()) if x.endswith(".xz")) == [f"{x}.0-20.tar.xz" for x in there]


def test_the_line_for_the_list(cfg):
    line = X.line(cfg, "c" * 40, ["claude/a-1", "claude/b-2"], "bot=1 second=1,2")
    assert line == f"exam-tonights | 1 2 | {'c' * 40} | MACHINE={{N}}/2 COMMIT={{COMMIT}} BRANCHES=claude/a-1~~claude/b-2 WHERE=bot=1~~second=1,2 kit {KIT}/play.sh"
    for wrong in (["claude/a-1", "claude/a-1"], ["claude/a-1", "main"], ["claude/a 1", "claude/b"]):
        with pytest.raises(SystemExit):
            X.line(cfg, "c" * 40, wrong)


def test_a_sick_exam_says_nothing(cfg, monkeypatch):
    """Its looks at itself stand above the rule's word."""
    def rows(name, lead):
        p = X.parts(cfg)[name]
        who, usual = X.names_of(cfg, p), {"check-bad": -60.0, "check-mixed": 5.0, "check-strong": 1.0, "check-ruler": -30.0, "check-ruler-chips": -30.0, "fcpa6": -1.0, "wide-t": -1.0}
        dice = random.Random(name.replace("again-", ""))

        def arm(bot):
            won = p["hands"] * (0.0 if bot == "same" else (lead.get(name, usual.get(name, 0.0 if p["kind"] == "dice" else 30.0)) + luck + 7.0 * (p["kind"] == "attack") if bot not in ("rival", "bare") else 7.0))
            return {"chips": won, "ways": [0.0, won, won], "forks": 3, "odd": 0, "thinking": 1.0, "pricing": 1.0}
        out = {}
        for n in range(p["sessions"]):
            luck = dice.gauss(0, 0.3)
            out[n] = {"number": n, "hands": p["hands"], "seconds": 1.0, "arms": [arm(x) for x in who], "each": []}
        return [{**X.K.made_by(cfg), "commit": "c" * 40, "files": {}}], out
    for lead, words in (({}, "passes: it may become"), ({"check-bad": 50.0}, "the exam says nothing"), (dict.fromkeys(("check-dice-formula", "check-dice-amateur", "check-dice-learned"), 9.0), "the exam says nothing")):
        got = {name: rows(name, lead) for name in X.parts(cfg)}
        for name, p in X.parts(cfg).items():
            if "again" in p:
                got[name] = (got[name][0], {n: got[p["again"]][1].get(n, got[name][1][n]) for n in range(p["sessions"])})
        r = X.L.Rows({t: [X.figure(cfg, X.parts(cfg)[t], x) for x in X.in_a_row(got, t)] for t in cfg["design"]["tables"]})
        design = {**cfg["design"], "noise look": False}
        text = X.page(cfg, {"split": design, "closed": "a level candidate is refused 20% of the time"}, X.L.follow(design, r), r, got, {1: "a clock"})
        assert f"# The exam of the pieces: {words}" in text, text[:3000]


# --- whole exams -----------------------------------------------------------------------------------------------

def test_a_whole_exam_that_is_settled_after_round_1(lab):
    """All of its tables stop, the others go to their end, and nobody reads before. Two machines don't have every file, as it was with every exam so far."""
    x = lab(fake=win(400), without={2: ["second"], 3: ["bot"]})
    for j in (1, 2, 3):
        x.play(j)
    assert "isn't over" in x.last().stderr or x.state() and x.state()["over"]
    x.over()
    first, look = rounds(x)
    assert first.startswith("ROUND 1 IS WHOLE. The hours are split anew") and look.startswith("LOOKS 1 TO 4 OF 4: strong tables settled yes; weak tables settled yes; no limit refuses. THE LOOKS ARE OVER")
    when = next(y.split()[0] for y in x.git("log", "--format=%H %s", "refs/heads/claude/lab-1").splitlines() if "ROUND 1 IS WHOLE" in y)
    before = json.loads(x.git("show", f"{when}:{x.rows}/state.json"))
    assert before["round"] == 0 and before["split"] and before["split"] == x.state()["split"]            # the hours were split, and that lay on a branch, before anybody looked
    page = whole(x, "passes")
    assert "| strong tables | 1 | the four strong tables, 2.5 errors | settled yes | 1 |" in page
    d = json.loads(x.file(1, "state.json"))["split"]["tables"]
    assert max(t["win"] for t in d.values() if "win" in t) < 20          # nobody plays what no look needs
    lists = [json.loads(x.file(j, f"machine-{j}.json")) for j in (1, 2, 3)]
    assert not any("second" in p[0] for p in lists[1]["done"]) and not any("bot" in p[0] for p in lists[2]["done"]) and {"second-1", "bot-1"} <= set(lists[1]["cannot"] + lists[2]["cannot"])
    assert all("IS THERE" in y or "ARE THERE" in y or "rows, unread" in y or "ROUND 1" in y or "LOOK" in y or "THE EXAM IS CLOSED" in y or y.endswith("ITS PRACTICE IS OVER") for j in (1, 2, 3) for y in x.heads(j))
    # The practice came first: every part on practice cards, every table opened with the counted seeds, and the exam was closed on a branch before anybody played a hand of it.
    parts_ = {p[0] for j in (1, 2, 3) for p in json.loads(x.file(j, f"machine-{j}.json", first=True))["done"]}
    assert {"check-bad", "check-mixed", "check-strong", "again-second-1", "small-2", "chips-amateur", "fcpa6", "wide-t", X.SHOWN} < parts_ and len(parts_) == 42
    closed = x.git("log", "--format=%H", "--grep=THE EXAM IS CLOSED", "refs/heads/claude/lab-1").strip()
    assert closed and not x.git("ls-tree", "-r", "--name-only", closed, x.rows + "/") and "**any of them,** at most" in x.file(1, "closing.md", first=True)
    first = [int(x.git("log", "--reverse", "--format=%ct", f"refs/heads/claude/lab-{j}", "--", x.rows + "/").split()[0]) for j in (1, 2, 3)]
    assert min(first) >= int(x.git("log", "-1", "--format=%ct", closed)) and "Said before the first counted hand, from the practice's noise: a candidate exactly as good as the base is refused" in page


@pytest.mark.parametrize("why, more", [("as good as the base may be refused at most 15% by one limit and 25% by any, and that takes", {"fake": {"noise": {"formula": 50.0}}}),
                                       ("check-bad, sessions 0 to 3, crashed wherever it was tried", {"fake": {"shut": ["check-bad"]}})])
def test_an_exam_that_isnt_fair_or_cant_be_played_deals_no_counted_hand(lab, why, more):
    """A kind of table that is too noisy for the hours; and a part that runs on practice cards and is refused with the counted seeds."""
    x = lab(fake={**win(400, sleep=0), **more["fake"]})
    for j in (1, 2, 3):
        x.play(j)
    if fair := "fair" not in why and "noise" in more["fake"]:
        x.over()
        assert all("ALL ITS ROWS ARE THERE. The practice's alone: NOT CLOSED, and no counted hand is played" in x.play(j, "look") for j in (1, 2, 3)) and "formula" in x.state(first=True)["closed"]
    else:
        x.until(lambda: all("IT DOESN'T RUN" in x.play(j, "look") for j in (1, 2, 3)))
        assert "doesn't open with the counted seeds" in "".join(x.steps(j) for j in (1, 2, 3))
    assert all(why in x.steps(j) for j in (1, 2, 3)) and any(why in y for y in x.heads(1))
    assert not any(x.git("ls-tree", "-r", "--name-only", f"refs/heads/claude/lab-{j}", x.rows + "/") for j in (1, 2, 3)) and not any(os.path.isdir(os.path.join(x.home(j), "w", "rows")) for j in (1, 2, 3))
    assert ("NOT CLOSED" if fair else "the practice isn't over") in x.last().stderr


def test_a_candidate_that_is_far_behind_ends_early_and_the_page_is_whole(lab):
    x = lab(fake=win(-400, sleep=0))
    for j in (1, 2, 3):
        x.play(j)
    x.over()
    assert x.state()["round"] < 4 and x.state()["over"] and rounds(x)[-1].endswith("THE LOOKS ARE OVER")
    page = whole(x, "don't adopt")
    assert "not read, not needed" in page and "the exam's look at itself" in page.lower()


def test_an_exam_that_is_never_settled_before_its_end_and_a_machine_that_dies_in_round_2(lab):
    x = lab(fake=SLOW, leads=LEADS, env=kit_lab.QUICKLY)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1 and len(x.heads(3)) > 3)
    x.dies(3)
    x.over((1, 2))
    said = rounds(x)
    spoken = [re.match(r"LOOKS? (\d)(?: TO (\d))? OF 4: ", y) for y in said[1:]]
    assert said[0].startswith("ROUND 1 IS WHOLE") and [n for m in spoken for n in range(int(m[1]), int(m[2] or m[1]) + 1)] == [1, 2, 3, 4], said          # each once and in their order, also where two are said at once because the machines were far ahead
    assert all("strong tables go on" in y for y in said[1:-1]) and "THE LOOKS ARE OVER" in said[-1]
    whole(x, "")


def test_a_collector_that_is_stopped_in_the_middle_goes_on_with_the_same_line(lab):
    x = lab(fake=SLOW, leads=LEADS)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1)
    split = x.state()["split"]
    x.dies(1)           # a new container too: nothing of it is left but its branch
    done = json.loads(x.file(1, "machine-1.json"))["done"]
    x.play(1)
    x.over()
    assert done and not [p for p in done if f"Z {p[0]}: sessions {p[1]} to" in x.steps(1)]          # and what was pushed isn't played again (the whole name after the clock: "again-bot-2" is another part)
    assert x.state()["split"] == split and not x.file(2, "state.json") and not x.file(3, "state.json")
    whole(x, "")


def test_a_collector_that_never_comes_back_is_followed_by_the_next_number(lab):
    x = lab(fake=SLOW, leads=LEADS, env=kit_lab.QUICKLY)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1)
    split = x.state()["split"]
    x.dies(1)
    x.over((2, 3))
    assert x.state()["split"] == split and x.file(2, "state.json")
    whole(x, "", 2)


def test_a_table_that_crashes_everywhere_stops_the_exam_and_the_same_line_goes_on_once_it_doesnt(lab):
    x = lab(fake=win(400, fail=["second"], sleep=0))
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: all("IT DOESN'T RUN" in x.play(j, "look") for j in (1, 2, 3)))
    assert all("STOPPED" in x.steps(j) and "crashed wherever it was tried" in x.steps(j) for j in (1, 2, 3)) and not x.state(first=True)
    assert all(any("STOPPED" in y for y in x.heads(j)) for j in (1, 2, 3)) and "isn't over" in x.last().stderr
    kit_lab.programs(x.env["BIN"], win(400, sleep=0))
    for j in (1, 2, 3):
        x.play(j)
    x.over()
    whole(x, "passes")


def test_rows_that_cant_be_right_stop_the_exam(lab):
    x = lab(fake=win(400, odd=["second"], sleep=0))
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: all("IT DOESN'T RUN" in x.play(j, "look") for j in (1, 2, 3)))
    assert "said something else about its hand" in x.state(first=True)["stopped"] and not x.state()
    assert all("STOPPED" in x.steps(j) for j in (1, 2, 3)) and "isn't over" in x.last().stderr


def test_it_runs_as_one_line_of_the_machines_list(lab):
    """A counted exam as on the night: the line that kit.py line prints, taken from the list by the real queue (docs/research/runs/queue/queue.sh) on three machines, with a job before it and one after."""
    x = lab(fake=win(400, sleep=0), counted=True)
    x.checkout(1)
    line = x.kit(1, "line", x.at, *x.branches).stdout.strip()
    assert line.startswith("exam-lab | 1 2 3 | " + x.at)
    line = line.replace("MACHINE=", "PAUSE=0.3 EVERY=3 MACHINE=")
    queue = "docs/research/runs/queue"
    with open(os.path.join(ROOT, queue, "queue.sh"), encoding="utf-8") as f:
        x.branch("claude/list", {f"{queue}/queue.sh": f.read(), f"{queue}/jobs/hello.sh": "echo $N > $OUT/hello\n", f"{queue}/jobs.txt": f"one | all | {x.at} | @hello\n{line}\ntwo | all | {x.at} | @hello\nEND\n"})
    for j in (1, 2, 3):
        x.queue(j, "claude/list")
    x.until(lambda: all(any("ALL ITS JOBS ARE DONE" in y for y in x.heads(j)) for j in (1, 2, 3)))
    assert all([y.split(": ")[1] for y in x.heads(j)[::-1] if y.startswith("QUEUE") and "IS THERE" in y] == ["one IS THERE", "exam-lab IS THERE", "two IS THERE"] for j in (1, 2, 3))
    assert "A TRY" not in " ".join(sum((x.heads(j) for j in (1, 2, 3)), [])) and "DRY RUN" not in whole(x, "passes")

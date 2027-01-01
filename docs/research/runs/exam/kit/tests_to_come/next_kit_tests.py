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
LEADS = {"strong": 4.0, "formula": 9.0, "amateur": 9.0, "learned": 9.0}


def program(name, path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    made = importlib.util.module_from_spec(spec)
    sys.modules[name] = made
    spec.loader.exec_module(made)
    return made


X = program("kit", f"{KIT}/kit.py")
C = program("kit_collector", f"{KIT}/collector.py")
O = program("kit_pieces_alone", "docs/research/runs/exam/pieces/pieces.py")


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
SLOW = win(1.2, leads={"formula": 4.5, "amateur": 4.5, "learned": 4.5}, sleep=0.3)


def rounds(lab):
    """The collector's headlines, oldest first, from whichever branch they are on. On a busy computer the next number may think that the collector is gone: then both say the same, and it stands here once."""
    return list(dict.fromkeys(x.split("PRACTICE: ")[1] for x in sum((lab.heads(j)[::-1] for j in range(1, lab.n + 1)), []) if re.search("PRACTICE: (ROUND|LOOK|THE COLL)", x)))


def whole(lab, verdict, j=1):
    page = lab.last(j)
    assert page.returncode == 0, page.stderr[-2000:]
    assert f"# The exam of the lab's candidate: {verdict}" in page.stdout, page.stdout[:3000]
    return page.stdout


# --- the two bots, the rule and the sizes ---------------------------------------------------------------------

A = "deals=2 margin=0.7 lean=0.5 lean-on=near lean-on=elder lean-on=other lean-on=coarse lean-streets=turn+river lean-when=shut"


@pytest.fixture(autouse=True)
def clean(monkeypatch, tmp_path):
    for name in ("PRACTICE", "SMALL", "SETTINGS", "KIT_W", "BRANCHES", "BRANCH", "MACHINE", "COMMIT", "REMOTE", "WHERE", "BIN", "T"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("W", str(tmp_path / "w"))
    os.makedirs(tmp_path / "w")


def json_at(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture
def said():
    """The kit's own settings, filled in as they would have been for tonight's candidate."""
    out = json_at(f"{KIT}/settings.json")
    out.update(exam="tonights", leads={"strong": 1.0, "formula": 21.0, "amateur": 4.0, "learned": 11.0}, tried=None)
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
    assert X.case_of(new) == O.case_of(old) and list(X.parts(new)) == list(O.parts(old))
    for name, p in O.parts(old).items():
        assert X.parts(new)[name] == p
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
    """A design as kit.py close would write it."""
    design, _ = X.S.within(X.design_of(on(said)), said["hours"])
    return on(said, open=[], design=design)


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


# --- before the first hand, and after the last -----------------------------------------------------------------------

def test_it_closes_only_when_everything_is_known_and_tried(said, monkeypatch):
    monkeypatch.setattr(X.K, "made_by", lambda cfg: {"engine": "e", "settings": "s"})
    with pytest.raises(SystemExit, match="haven't been tried"):
        X.close(said)
    done = {**said, "tried": {"two": {k: said[k] for k in ("base", "candidate")}, "engine": "e", "not tried": []}}
    new, page = X.close(copy.deepcopy(done))
    assert new["open"] == [] and new["design"]["tables"] and "Beside them" in page and abs(sum(h for t, h in X.S.hours(new["design"]).items() if not new["design"]["tables"][t].get("fixed")) - 270) < 3 and {k: v for k, v in new.items() if k not in ("open", "design")} == {k: v for k, v in done.items() if k != "open"}
    X.checked(X.chosen(copy.deepcopy(new)))
    for change, why in (({"exam": ""}, "exam's name"), ({"candidate": {**said["candidate"], "name": ""}}, "the candidate's name"), ({"candidate": {**said["candidate"], "words": ""}}, "has that the base hasn't"), ({"judging": None}, "the seeds"), ({"seeds spent": [said["judging"]["deals"]]}, "dealt an exam before"),
                        ({"judging": json_at("docs/research/runs/exam/pieces/settings.json")["judging"]}, "dealt an exam before")):
        with pytest.raises(SystemExit, match=why):
            X.close(copy.deepcopy({**done, **change}))
    with pytest.raises(SystemExit, match="more on a machine that has all files"):
        X.close({**done, "tried": {**done["tried"], "not tried": ["second-1"]}})
    with pytest.raises(SystemExit, match="haven't been tried"):
        X.close({**done, "tried": {**done["tried"], "engine": "another"}})
    monkeypatch.setattr(X.K, "made_by", lambda cfg: {"engine": "e+", "settings": "s"})
    with pytest.raises(SystemExit, match="aren't committed"):
        X.close({**done, "tried": {**done["tried"], "engine": "e+"}})


def test_nobody_carries_the_file_of_somebody_at_the_table(said):
    his = said["files"]["small"]["sha256"]
    with pytest.raises(SystemExit, match="NOT PLAYED"):
        X.right(on(said, files={**said["files"], "near": {**said["files"]["near"], "sha256": his}}))
    with pytest.raises(SystemExit, match="NOT PLAYED"):
        X.right(on(said, files={**said["files"], "near": {**said["files"]["near"], "sha256": said["other forms"]["second"][0]}}))
    with pytest.raises(SystemExit, match="our own"):
        X.right(on(said, files={**said["files"], "near": {**said["files"]["near"], "sha256": said["files"]["five"]["sha256"]}}))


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
        text = X.page(cfg, {"split": design}, X.L.follow(design, r), r, got, {1: "a clock"})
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
    assert first.startswith("ROUND 1 IS WHOLE. The hours are split anew") and look.startswith("LOOK 4 OF 4: strong tables settled yes; weak tables settled yes; no limit refuses. THE LOOKS ARE OVER")
    when = next(y.split()[0] for y in x.git("log", "--format=%H %s", "refs/heads/claude/lab-1").splitlines() if "ROUND 1 IS WHOLE" in y)
    before = json.loads(x.git("show", f"{when}:{x.rows}/state.json"))
    assert before["round"] == 0 and before["split"] and before["split"] == x.state()["split"]            # the hours were split, and that lay on a branch, before anybody looked
    page = whole(x, "passes")
    assert "| strong tables | 1 | the four strong tables, 2.5 errors | settled yes | 1 |" in page
    d = json.loads(x.file(1, "state.json"))["split"]["tables"]
    assert max(t["win"] for t in d.values() if "win" in t) < 20          # nobody plays what no look needs
    lists = [json.loads(x.file(j, f"machine-{j}.json")) for j in (1, 2, 3)]
    assert not any("second" in p[0] for p in lists[1]["done"]) and not any("bot" in p[0] for p in lists[2]["done"]) and {"second-1", "bot-1"} <= set(lists[1]["cannot"] + lists[2]["cannot"])
    assert all("IS THERE" in y or "ARE THERE" in y or "rows, unread" in y or "ROUND 1" in y or "LOOK" in y for j in (1, 2, 3) for y in x.heads(j))


def test_an_exam_that_is_never_settled_before_its_end_and_a_machine_that_dies_in_round_2(lab):
    x = lab(fake=SLOW, leads=LEADS, env=kit_lab.QUICKLY)
    for j in (1, 2, 3):
        x.play(j)
    x.until(lambda: (s := x.state()) and s["round"] == 1 and len(x.heads(3)) > 3)
    x.dies(3)
    x.over((1, 2))
    said = rounds(x)
    assert [y[:13] for y in said] == ["ROUND 1 IS WH", "LOOK 1 OF 4: ", "LOOK 2 OF 4: ", "LOOK 3 OF 4: ", "LOOK 4 OF 4: "], said
    assert all("strong tables go on" in y for y in said[1:4]) and "THE LOOKS ARE OVER" in said[4]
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
    assert done and not [p for p in done if f"{p[0]}: sessions {p[1]} to" in x.steps(1)]           # and what was pushed isn't played again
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
    assert all("STOPPED" in x.steps(j) and "crashed wherever it was tried" in x.steps(j) for j in (1, 2, 3)) and not x.state()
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
    assert "said something else about its hand" in x.state()["stopped"] and x.state()["round"] == 0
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
    assert "PRACTICE" not in " ".join(sum((x.heads(j) for j in (1, 2, 3)), [])) and "DRY RUN" not in whole(x, "passes")

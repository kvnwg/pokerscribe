"""The one tree with finer card groups (tools/full_size/finer.py, finer_job.py): the count of the numbers and what hangs on it, a whole run on a stand-in
program in which every file plays with its own card tables, what is refused before the training, the launch's small steps with ``--cards``, and the exam's
page and the check for holes for a file with card tables of its own. Without ``--cards`` nothing changes: test_one_tree.py is about that."""
import json
import os
import re
import shutil
import struct
import subprocess

import pytest

from tools.cloud import settings as cloud
from tools.full_size import finer
from tools.full_size import finer_job as FJ
from tools.full_size import job as J
from tools.full_size import one_tree as O
from tools.full_size.tests import test_one_tree as T

steps, trees, made, trained = T.steps, T.trees, T.made, T.trained       # its fixtures
KNOWN = {"flop": 6018674145, "flopturn": 7978545695, "flopriver": 7994326645, "turn": 7456827295}       # docs/research/runs/shared_tree/FINER_FIVE.md
rows = pytest.mark.parametrize("row", sorted(KNOWN))


def f_of(row):
    return {"form": "five", "cards": row, "reading": "a page"}


@pytest.fixture(autouse=True)
def tables(tmp_path, monkeypatch):
    """Made-up card tables on this machine, with their own sums in the rows."""
    monkeypatch.setattr(finer, "LOCAL", str(tmp_path / "abstraction"))
    new = {}
    for name, x in finer.ROWS.items():
        folder = tmp_path / "abstraction" / x["folder"]
        folder.mkdir(parents=True)
        for t in finer.STREETS:
            (folder / t).write_text(f"{name} {t}")
        new[name] = {**x, "sums": {t: J.sha256_of(str(folder / t)) for t in finer.STREETS}}
    monkeypatch.setattr(finer, "ROWS", new)
    return tmp_path / "abstraction"


def test_the_rows_are_the_pages():
    assert {k: finer.numbers(f_of(k)) for k in finer.ROWS} == KNOWN and finer.places("five", (200, 200, 200)) == O.places("five") == 5496955745
    assert finer.places("five", (300, 5, 5)) == 617719735        # the dry run's


def test_the_sums_of_the_tables_that_are_known_are_the_ones_of_the_page(monkeypatch):
    monkeypatch.undo()
    assert finer.ROWS["flop"]["sums"]["flop.abs"].startswith("290d46112ce4e678") and finer.PLAIN["flop.abs"].startswith("668e7275c81d5442")
    for x in finer.ROWS.values():
        assert set(x["sums"]) == set(finer.STREETS) and all(s is None or len(s) == 64 for s in x["sums"].values())
        g, kept = x["groups"], x.get("kept", ())
        assert all((x["sums"][t] == finer.PLAIN[t]) == (t in kept or all(n == 200 for n in g[i:])) for i, t in enumerate(finer.STREETS) if x["sums"][t]), "a street stands on those after it"
    assert [k for k, x in finer.ROWS.items() if "kept" in x] == ["turn"] and finer.ROWS["turn"]["sums"] == {**finer.PLAIN, "turn.abs": finer.ROWS["flopturn"]["sums"]["turn.abs"]}


@rows
def test_only_the_cards_and_the_count_differ_from_fives_own_training(row):
    f = f_of(row)
    a, b = O.plan(f), finer.plan(f)
    own, folder = b.pop("own_tables"), "/opt/pscloud/bundle/files/" + finer.ROWS[row]["folder"]
    assert own["dir"] == b["training"]["trainer"]["spec"].pop("abstraction") == folder and a["training"]["trainer"]["spec"].pop("abstraction") == a["tables"]["dir"] == "/opt/pscloud/bundle/files/k200"
    assert (a["training"].pop("places"), b["training"].pop("places")) == (5496955745, KNOWN[row]) and (a.pop("format"), b.pop("format")) == (J.FORMAT, FJ.FORMAT)
    assert a.pop("about") != b.pop("about") and a == b


def test_no_row_without_its_sums_and_none_for_the_other_trees(monkeypatch, tables):
    for f in ({"form": "wide", "cards": "flop"}, {"form": "five", "cards": "k200"}, {"form": "five"}):
        with pytest.raises(SystemExit, match="stop"):
            finer.plan({**f, "reading": "a page"})
    x = finer.ROWS["flop"]
    (tables / x["folder"] / "turn.abs").write_text("another one")
    with pytest.raises(SystemExit, match="isn't the table that the test played with"):
        finer.plan(f_of("flop"))
    monkeypatch.setitem(finer.ROWS, "flopturn", {**finer.ROWS["flopturn"], "sums": {**x["sums"], "flop.abs": None}})
    for call in (lambda: finer.plan(f_of("flopturn")), lambda: finer.build("flopturn")):
        with pytest.raises(SystemExit, match="sha256 of its card tables isn't in"):
            call()


@pytest.mark.parametrize("flop", ["turn flop.abs", "another one"])
def test_the_turn_alone_gets_k200s_own_flop_back(monkeypatch, tables, flop):
    """The builder makes a flop on top of every new turn. That one isn't the row's: k200's takes its place before the sums are looked at."""
    x = finer.ROWS["turn"]
    shutil.rmtree(tables / x["folder"])
    (tables / "k200").mkdir()
    (tables / "k200" / "flop.abs").write_text(flop)

    def run(cmd, check):
        assert cmd == [finer.PROGRAM, "build", *"--flop 1000 --turn 550 --streets turn,flop --over".split(), str(tables / "k200"), "--out", str(tables / x["folder"]) + ".part"] and check
        os.mkdir(cmd[-1])
        for t in finer.STREETS:
            with open(os.path.join(cmd[-1], t), "w") as f:
                f.write("the builder's" if t == "flop.abs" else f"turn {t}")
    monkeypatch.setattr(finer, "subprocess", type("S", (), {"run": staticmethod(run)}))
    monkeypatch.setattr(finer, "PROGRAM", __file__)
    if flop.startswith("turn"):
        assert "card tables match" in finer.build("turn") and (tables / "k200" / "flop.abs").read_text() == flop
    else:
        with pytest.raises(SystemExit, match="flop.abs isn't the table"):
            finer.build("turn")


@pytest.mark.parametrize("good", [True, False])
def test_the_tables_are_built_beside_k200_and_looked_at(monkeypatch, tables, good):
    x = finer.ROWS["flop"]
    kept = {t: (tables / x["folder"] / t).read_text() for t in finer.STREETS}
    shutil.rmtree(tables / x["folder"])
    with pytest.raises(SystemExit, match="builds it"):
        finer.plan(f_of("flop"))

    def run(cmd, check):
        assert cmd == [finer.PROGRAM, "build", "--flop", "1000", "--streets", "flop", "--over", str(tables / "k200"), "--out", str(tables / x["folder"]) + ".part"] and check
        os.mkdir(cmd[-1])
        for t, text in kept.items():
            with open(os.path.join(cmd[-1], t), "w") as f:
                f.write(text if good else "x")
    monkeypatch.setattr(finer, "subprocess", type("S", (), {"run": staticmethod(run)}))
    monkeypatch.setattr(finer, "PROGRAM", __file__)
    if good:
        assert "card tables match" in finer.build("flop") and "card tables match" in finer.build("flop")        # a second time it builds nothing: the folder is there
    else:
        with pytest.raises(SystemExit, match="isn't the table"):
            finer.build("flop")


# --- the run -----------------------------------------------------------------------------------

class Machine(T.Machine):
    module, plan, python = "tools.full_size.finer_job", staticmethod(lambda: finer.plan(f_of("flop"))), staticmethod(FJ.python_sources)

    def __init__(self, tmp):
        super().__init__(tmp)
        self.own = os.path.join(tmp, "own")
        os.mkdir(self.own)
        o = self.cfg["own_tables"]
        o["dir"] = self.cfg["training"]["trainer"]["spec"]["abstraction"] = self.own
        for name, rec in o["files"].items():
            self.write(os.path.join(self.own, name), "own " + name, rec)
        for key in self.cfg["files"]:
            self.header(key, self.cfg["tables"]["dir"])

    def header(self, key, folder):
        """R4 or big-tree with a header like the engine's, which names card tables."""
        x, text = self.cfg["files"][key], json.dumps({"table": {"abstraction": folder}}).encode()
        path = os.path.join(self.dir, x["file"])
        with open(path, "wb") as f:
            f.write(b"PSBLUEP\n" + struct.pack("<II", 8, len(text)) + text + b"numbers")
        x.update(bytes=os.path.getsize(path), sha256=J.sha256_of(path))


@pytest.fixture
def machine(tmp_path):
    os.mkdir(tmp_path / "m")
    return Machine(str(tmp_path / "m"))


def test_the_whole_run_every_file_with_its_own_card_tables(machine):
    r = machine.run(FAKE_PLACES=KNOWN["flop"], FAKE_TIES="plain=0.6,p1=0.2,p2=0.5,p3=0.7", FAKE_ATTACK="plain=20,p1=24,p2=23,p3=22", FAKE_LAST="plain=50,p1=99,p2=99,p3=41", FAKE_LBR6_SD=2)
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["outcome"] == {"end": "trained", "exam": f"one-tree-{O.AT[-1]}.bps"} and s["points"]["at"] == O.AT and s["format"] == FJ.FORMAT
    assert all(machine.leg(x)["spec"]["abstraction"] == machine.own for x in ("start", "p1", "p2", "p3"))
    d, k200 = machine.dir, machine.cfg["tables"]["dir"]
    done = [json.load(open(os.path.join(d, x)))["command"] for x in os.listdir(d) if x.endswith(".done.json")]
    games, attacks = [c for c in done if "table-match" in c], [c for c in done if "lbr6" in c]
    assert len(games) == 24 and len(attacks) == 8 + 4
    for c in games:         # each plays with the tables that its header names, so nothing else may be said
        assert "--tables" not in c and c[c.index("--aivat") + 1] == "off" and "?tables" not in c[c.index("--strategies") + 1]
    for c in attacks:
        who = c[c.index("--against") + 1]
        assert (f"?tables={machine.own}&read=" in who) == ("one-tree-" in who) and c[c.index("--tables") + 1] == k200 and "?tables" not in c[c.index("--play") + 1]
    assert {c[c.index("--against") + 1].split("?")[0] for c in attacks} == {"blueprint:hands-file-1438500000.bps", *(f"blueprint:one-tree-{n}.bps" for n in O.AT)}


@pytest.mark.parametrize("what, match", [("table", "own/flop.abs is not the planned table"), ("header", "plain: its header names other card tables"), ("none", "R4: its header names other card tables .None."),
                                         ("places", "isn't the one that was asked for")])
def test_what_is_refused_before_the_training(machine, what, match):
    if what == "table":
        with open(os.path.join(machine.own, "flop.abs"), "a") as f:
            f.write("x")
    elif what == "header":
        machine.header("plain", "/opt/pscloud/bundle/files/second")
    elif what == "none":
        x = machine.cfg["files"]["R4"]
        machine.write(os.path.join(machine.dir, x["file"]), "mark 3\n", x)
    r = machine.run(FAKE_PLACES=O.places("five") if what == "places" else KNOWN["flop"])
    assert r.returncode == 2 and not machine.calls("train")
    assert __import__("re").search(match, r.err), r.err


def test_a_config_that_isnt_whole_is_refused(machine):
    own = machine.cfg["own_tables"]
    for change in ({"own_tables": None}, {"own_tables": {**own, "dir": machine.cfg["tables"]["dir"]}}, {"own_tables": {**own, "files": machine.cfg["tables"]["files"]}}, {"stop": {"p3": 1}}, {"format": J.FORMAT}):
        with pytest.raises(FJ.Refused):
            FJ.check_config({**machine.cfg, **change})
    FJ.check_config(machine.cfg)


def test_the_small_form_and_the_time_a_larger_state_takes(machine, monkeypatch):
    monkeypatch.setattr(FJ.small_form, "main", lambda argv: argv)
    assert FJ.main(["--config", "c", "--small-form"]) == ["--config", "c", "--small-form"]
    monkeypatch.setattr(J.Job, "beat", lambda self: 1000.0)
    assert FJ.Job.beat(object.__new__(FJ.Job)) == 1000.0 - FJ.LONGER


# --- the launch's small steps ------------------------------------------------------------------

@rows
def test_one_more_word_makes_and_chooses_five_with_finer_cards(made, row):
    f, folder = f_of(row), os.path.join(made.conf, f"one-tree-1-five-{row}")
    path = os.path.join(made.conf, "cloud-one-tree-1.env")
    with pytest.raises(SystemExit, match="`ahead` comes first"):
        made.choose("five", "a page", made.conf, cards=row)
    plain = {x: open(os.path.join(made.conf, "one-tree-1-five", x)).read() for x in ("cloud-one-tree-1.env", "one-tree-1-launch.json")}
    said = made.ahead("1.40", "1.70", made.conf, cards=row)
    assert "sources match; the bucket has R4 and big-tree; reckoned at $1.446 an hour" in said and said.endswith(f"five WITH {row} READY. Nothing is chosen and nothing is launched")
    assert plain == {x: open(os.path.join(made.conf, "one-tree-1-five", x)).read() for x in plain}      # today's stand there as they were
    with pytest.raises(SystemExit, match="for `five` only"):
        made.choose("wide", "a page", made.conf, cards=row)
    assert made.choose("five", "a page", made.conf, cards=row) == f"CHOSEN: {finer.say(f)}, cap $6.50, from a page" and " / ".join(f"{g:,}" for g in finer.ROWS[row]["groups"]) + " card groups" in finer.say(f)
    s = cloud.load(path, environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and (s.RUN_NAME, float(s.BUDGET_USD), s.MACHINE_TYPE) == ("one-tree-1", 6.5, "c4a-highcpu-64")
    assert s.TRAINER_PYTHON_MODULE == "tools.full_size.finer_job" and s.values["TRAINER_FILES"] == ["~/abstraction/k200", "~/abstraction/" + finer.ROWS[row]["folder"]]
    cfg = json.load(open(s.TRAINER_CONFIG))
    FJ.check_config(cfg)
    assert cfg == finer.launch(f) and os.path.dirname(s.TRAINER_CONFIG) == made.conf
    changed = {a.split("=")[0] for a, b in zip(open(path), open(os.path.join(made.conf, "one-tree-1-five", "cloud-one-tree-1.env"))) if a != b}
    assert changed == {"TRAINER_CONFIG", "CHECKPOINT_GB", "ARTIFACTS_GB", "TRAINER_MEMORY_GB", "TRAINER_PYTHON_MODULE", "TRAINER_FILES"} and os.path.exists(folder)
    assert made.chosen(made.conf) == ("five", row)


def test_without_the_word_not_one_byte_is_different(made):
    """The settings are the committed example's but for the account's lines and the config's place, and the config is one_tree's own."""
    said = finer.words(["choose", "five", "a page"]), finer.words(["choose", "five", "a page", "--cards", "k200"])
    assert said[0] == said[1] == (["choose", "five", "a page"], "k200") and finer.words(["ahead", "--cards", "flop", "1", "2"]) == (["ahead", "1", "2"], "flop")
    for bad in (["choose", "five", "--cards"], ["choose", "five", "--cards", "river"]):
        with pytest.raises(SystemExit, match="NOTHING CHOSEN"):
            finer.words(bad)
    made.choose("five", "a page", made.conf)
    with open(os.path.join(T.FOLDER, "cloud-one-tree-1.env.example")) as a, open(os.path.join(made.conf, "cloud-one-tree-1.env")) as b:
        diff = [(x, y) for x, y in zip(a.readlines(), b.readlines(), strict=True) if x != y]
    assert [y.split("=")[0] for _, y in diff] == ["PROJECT", "BUCKET", "SERVICE_ACCOUNT", "TRAINER_CONFIG"]
    with open(os.path.join(made.conf, "one-tree-1-launch.json")) as f:
        text = f.read()
    assert text == json.dumps(O.launch(T.FIVE), indent=1) + "\n" and "finer" not in text and "own_tables" not in text


@rows
def test_the_disk_the_memory_and_the_time_hold_it(tmp_path, row):
    f = f_of(row)
    with open(os.path.join(T.FOLDER, "cloud-one-tree-1.env.example")) as x:
        mine = {"PROJECT": "p", "BUCKET": "bucket-b", "SERVICE_ACCOUNT": "a@b", **finer.env(f)}
        lines = [f"{k}={mine.get(k, v)}\n" for k, v in (y.rstrip("\n").split("=", 1) for y in x if "=" in y and not y.startswith("#"))]
    (tmp_path / "s.env").write_text("".join(lines))
    s, n, c = cloud.load(str(tmp_path / "s.env"), environ={}, require_file=True), KNOWN[row], finer.plan(f)
    fetched, state = (16501669795 + 5881958700) / 1e9, 12 * n / 1e9
    assert s.problems(for_launch=False) == [] and state <= s.CHECKPOINT_GB < state + 1 and state + fetched / 2 < 134.8
    assert 6 * n / 1e9 + fetched <= s.ARTIFACTS_GB < 6 * n / 1e9 + fetched + 2 and s.disk_needed_gb() <= s.DISK_SIZE_GB == 350
    assert s.CHECKPOINT_GB * 1000 / s.DISK_THROUGHPUT_MBPS < 0.6 * s.PREEMPTION_NOTICE_SECONDS      # a save fits into Google's notice
    assert state + 14 < s.TRAINER_MEMORY_GB < T.MC.HOLDS[s.MACHINE_TYPE] - 10       # big-tree took 11.8 GB beside its numbers
    assert c["memory"]["reserve_gb"] > 2 * n / 1e9 + fetched                        # the three files, mapped
    # The time. Against `five` a state takes up to 0.3 minutes more to load or to save, and there are four starts and eight saves.
    x, more = O.FORMS["five"], (s.CHECKPOINT_GB - 66) * 1000 / s.DISK_THROUGHPUT_MBPS / 60
    dearest = 60 * x["cap"] / (T.DEAREST[s.MACHINE_TYPE] + s.SPOT_IP_PRICE_PER_HOUR + s.disk_price_per_hour)
    end_by, after = x["end_by"] - FJ.LONGER / 60, J.AFTER / 60 + 4 * more
    assert 4 * more <= FJ.LONGER / 60 and end_by + after <= dearest - s.BUDGET_MARGIN_MINUTES
    last = (s.CHECKPOINT_GB + 2 * n / 1e9) * 1000 / 75 / 60          # the last save and file going up
    assert last < s.BUDGET_MARGIN_MINUTES and 60 * last < s.FINAL_UPLOAD_SECONDS and x["every"] > last
    seconds = 60 * (end_by - T.BEFORE["five"] - 12 * more)
    assert O.AT[-1] < 0.85 * T.SPEED["five"] * 198613 * seconds         # the planned rounds, also if finer cards took 15% of the speed


# --- after the training ------------------------------------------------------------------------

@rows
def test_the_exam_and_the_check_for_holes_know_the_cards(trained, tmp_path, monkeypatch, row):
    monkeypatch.setattr(trained.FINER, "result", lambda *_: "DONE. For the exam: x")
    shutil.copy(os.path.join(T.FOLDER, "holes", "cloud-one-tree-holes.env.example"), tmp_path / "holes")
    shutil.copy(os.path.join(T.FOLDER, "holes", "readers.py"), tmp_path / "holes")
    choose, folder = trained.choose, finer.ROWS[row]["folder"]
    trained.ahead("1.40", "1.70", trained.conf, cards=row)
    trained.choose = lambda which, page, conf: choose(which, page, conf, cards=row)
    down, last = trained.of("five")
    assert "wrote" in trained.pages(down, conf=trained.conf)
    # The exam: the file sorts by its own tables, so our best file is a stranger to it, and stays none to itself.
    E, R = trained.exams, trained.exams.R
    cfg = E.two_councils()
    trained.exam.check_config(json.loads(json.dumps(cfg)))
    assert cfg["files"]["five"]["cards"] == folder and cfg["cards"][folder] == {"dir": f"/opt/pscloud/bundle/files/{folder}", "files": finer.ROWS[row]["sums"]}
    for who in ("five", "five-council"):
        r = R.row_config(cfg, who)
        assert set(r["strangers"]) == set(r["pool"]) == {E.BEST, "stranger", "second", "bot"}
    assert E.BEST not in R.row_config(cfg, "cut")["strangers"]
    # Its settings on the Mac bring the tables along.
    spec = T.importlib.util.spec_from_file_location("fourth_prepare", os.path.join(T.kit.RUNS, "exam", "fourth", "prepare.py"))
    fourth = T.importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fourth)
    (tmp_path / "mac").mkdir()
    (tmp_path / "mac" / fourth.OLD).write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=a@b\n")
    assert fourth.settings(str(tmp_path / "mac")) == "ready"
    s = cloud.load(str(tmp_path / "mac" / fourth.SETTINGS), environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and s.values["TRAINER_FILES"][-1] == f"~/abstraction/{folder}" and "~/abstraction/k200" in s.values["TRAINER_FILES"]
    # The check for holes: more numbers, so more rounds, more memory, and the machine that has it.
    P = _holes(tmp_path)
    assert P.settings(str(tmp_path / "mac")) == "ready: br6"
    s = cloud.load(str(tmp_path / "mac" / "cloud-one-tree-holes.env"), environ={}, require_file=True)
    step = json.load(open(tmp_path / "holes" / "steps.json"))["steps"][0]
    exact = {"flop": 17462168945, "flopturn": 23308017345, "flopriver": 21046371745, "turn": 17981630145}[row]      # 169 groups before the flop, then the row's
    assert finer.count(trained.EXACT_BY_STREET, finer.ROWS[row]["groups"]) == exact and sum(trained.EXACT_BY_STREET) == trained.EXACT["five"]
    assert s.problems(for_launch=False) == [] and s.MACHINE_TYPE == "c4a-highmem-64" and step["gb"] == round(3 + 6.7 * 2 * exact / 1e9, 1) <= float(s.TRAINER_MEMORY_GB)
    assert float(s.BUDGET_USD) == 5.0 and s.values["TRAINER_FILES"] == [f"~/abstraction/{folder}"]      # a higher cap is the owner's word
    assert step["runs"][0]["cmd"][9] == str(round(E.BR6["iterations"] * 2 * exact / 5881958696)) and step["expects"] < step["minutes"] < step["limit"]


def _holes(tmp_path):
    spec = T.importlib.util.spec_from_file_location("holes_prepare", os.path.join(T.kit.RUNS, "exam", "after", "prepare.py"))
    P = T.importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    P.job(str(tmp_path / "holes"))
    return P


DRY = """
import json, os, sys, types
root, k5, own, *more = sys.argv[1:]
sys.argv = ["rehearse.py", "--form", "five", "--at", "160000,300000,440000"] + (["--own", own, "--groups", "300,5,5"] if more else [])
sys.path.insert(0, %r)
import rehearse as D
r = D.Rehearsal(types.SimpleNamespace(root=root, tables=k5, menu="six-mwi", threads=4))
assert len(sys.argv) == 1
os.makedirs(r.src)
r.report["commit"], r.r4, r.beside = "0" * 40, os.path.join(root, "r4"), os.path.join(root, "plain")
for x in (r.r4, r.beside):
    open(x, "w").write(x)
with open(r.config()) as f:
    cfg = json.load(f)
spec = r.trainer()["spec"]
r.plain(spec)
new, few = r.trainer()["spec"], [169, 300, 5, 5] if more else [169, 5, 5, 5]


def info(spec, cards, points):      # what the engine's `info` prints of a file, as far as the checks read it: four card groups, the 169 hands before the flop first
    return {"game": {"buckets": cards, "decision_points": points}, "slots": r.PLACES, "table": {k: spec[k] for k in ("menu", "share", "abstraction") if k in spec}}


r.engine = os.path.join(root, "engine")
with open(r.engine, "w") as f:
    print("#!/bin/sh", "echo '" + json.dumps(info(spec, [169, 5, 5, 5], 19325402)) + "'", sep=chr(10), file=f)
os.chmod(r.engine, 0o755)
first, infos = [{"written_first": {"bytes": 12 * r.PLACES - 1000}}], [info(new, few, 28728732)] * 3
r.checks(first, first, [], infos)
for cards, folder in ([169, 6, 5, 5], new["abstraction"]), (few, "/elsewhere"):
    try:
        r.checks(first, first, [], infos[:2] + [info({**new, "abstraction": folder}, cards, 28728732)])
    except AssertionError:
        continue
    raise SystemExit("a file with other card groups went through the checks")
print(json.dumps([cfg, spec, r.JOB.__name__, r.KIT.__name__, r.report]))
""" % os.path.join(T.FOLDER, "dry_run")


@pytest.mark.parametrize("more", [[], ["own"]])
def test_the_dry_runs_config_is_one_the_job_takes(tmp_path, more):
    """With 5 card groups as ever, and with 300, 5 and 5 of the new file's own. The checks at the run's end take the engine's own four numbers."""
    for x in ("k5", "own"):
        (tmp_path / x).mkdir()
        for t in finer.STREETS:
            (tmp_path / x / t).write_text(t + (x if t == "flop.abs" else ""))
    r = subprocess.run([T.sys.executable, "-c", DRY, str(tmp_path / "root"), str(tmp_path / "k5"), str(tmp_path / "own"), *more], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    cfg, plain, job, kit, report = json.loads(r.stdout)
    assert (report["groups"], report["decision_points"]) == ([300, 5, 5] if more else [5, 5, 5], {"new": 28728732, "big-tree": 19325402})
    (FJ if more else J).check_config(cfg)
    assert (job, kit) == (("tools.full_size.finer_job", "tools.full_size.finer") if more else ("tools.full_size.job", "tools.full_size.one_tree"))
    assert cfg["training"]["places"] == (617719735 if more else 425336075) and cfg["training"]["trainer"]["spec"]["abstraction"] == str(tmp_path / ("own" if more else "k5"))
    assert cfg["tables"]["dir"] == plain["abstraction"] == str(tmp_path / "k5") and "share" not in plain and ("own_tables" in cfg) == bool(more)


def test_the_last_look_at_todays_kit_doesnt_ask_about_the_finer_one():
    """dry_run/changed.sh leaves these files out: a launch with 200 groups never loads them on the machine."""
    assert not set(J.PYTHON_FILES) & {"tools/full_size/finer.py", "tools/full_size/finer_job.py"} and set(FJ.PYTHON_FILES) - set(J.PYTHON_FILES) == {"tools/full_size/finer_job.py"}
    for name in ("job", "kit", "small_form", "one_tree"):
        with open(os.path.join(J.ROOT, "tools", "full_size", name + ".py")) as f:
            assert not re.search("finer|import.*longer|longer.*import", f.read())       # the longer training (longer.py) is built on the finer kit, and nobody loads it but its own launch
    r = subprocess.run(["git", "grep", "-l", "full_size.*import.*finer", "--", "tools", ":!tools/full_size/finer*.py", ":!tools/full_size/longer.py", ":!tools/*/tests/*"], cwd=J.ROOT, capture_output=True, text=True)
    assert r.stdout.split() in ([], ["tools/exam/make_config.py"])

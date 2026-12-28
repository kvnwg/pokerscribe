"""The fifth exam's kit (docs/research/runs/exam/fifth/): a longer-trained file with finer cards, alone and with today's council, against `five` alone and with it."""
import importlib.util
import json
import os
import re

import pytest

from tools.cloud import settings as cloud
from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam.tests.test_fourth import small_files, whole
from tools.full_size import finer, longer

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fifth")
NAME, TOP, TODAY = "four-flopturn", "four-flopturn-council", "five-council"
FORM = {"form": "five", "cards": "flopturn", "length": "four", "reading": "made up"}
MADE = {"file": "long-tree-3271000000.bps", "bytes": 15965430000, "sha256": "ab" * 32}
EMPTY = {"sits": "no", **dict.fromkeys(("name", "file", "bytes", "sha256", "run", "owner on memory"), "")}
FILE = {"sits": "yes", "name": NAME, "file": MADE["file"], "bytes": str(MADE["bytes"]), "sha256": MADE["sha256"], "run": "long-tree-1", "owner on memory": "yes, made up", "cards": "k200-flopturn"}
BEFORE = MC.as_of("fourth")


def load(name="prepare"):
    spec = importlib.util.spec_from_file_location(f"exam_fifth_{name}", os.path.join(FOLDER, name + ".py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def text(name):
    with open(os.path.join(FOLDER, name), encoding="utf-8") as f:
        return f.read()


@pytest.fixture
def kit(monkeypatch, tmp_path):
    """The kit with an empty page of its own, and an old settings file with the account lines."""
    m = load()
    (tmp_path / "new_file.json").write_text(json.dumps(EMPTY))
    monkeypatch.setattr(MC, "NEW_FILE", str(tmp_path / "new_file.json"))
    (tmp_path / m.kit.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s\nRUN_NAME=old\n")
    return m


# --- what is played ----------------------------------------------------------------------------------------

def test_the_new_file_meets_five_in_the_fourth_exams_places():
    cfg, was = (json.loads(json.dumps(x)) for x in (MC.two_councils(file=FILE), BEFORE.two_councils(file={k: v for k, v in FILE.items() if k != "cards"})))
    J.check_config(cfg)
    assert (cfg["best"], cfg[J.BEST_FILE], cfg["fixed"]) == (TODAY, "five", "r-plus") and cfg["pool"] == ["five", "stranger", "second", "bot"]
    assert cfg["seeds"] == {"test": [1316733, 1316734], "attack": 1316735}
    # `big-tree` has left, as R4 had left the strong tables when `big-tree` came. R4 is there for the known reading alone.
    assert set(cfg["files"]) == {"r-plus", "r4", "five", "second", NAME} and not [x for x in J.plays(cfg) if "r4" in json.dumps(x) and x["group"] in ("file", "council")]
    assert "big-tree" not in json.dumps({k: v for k, v in cfg.items() if k != "rows"})
    # The same tables, sessions, limits and checks as in the fourth exam, seat for seat, with `five` where `big-tree` sat.
    new = lambda x: json.loads(json.dumps(x).replace("big-tree", "five"))
    assert [{k: v for k, v in x.items()} for x in J.plays(cfg)] == new(J.plays(was))
    assert {k: cfg[k] for k in ("attack", "known", "trained", "processed", "keep", "last", "fetched", "br6")} == {k: new(was[k]) for k in ("attack", "known", "trained", "processed", "keep", "last", "fetched", "br6")}
    ours = lambda c: {n: {k: r[k] for k in ("sessions", "strong", "weak", "fixed", "through", "three_steps", "seats", "attack") if k in r} for n, r in c["rows"].items()}
    assert ours(cfg) == new(ours(was))
    r = R.row_config(cfg, TOP)
    assert (r["best"], r["through"], r["three_steps"], r["seats"]) == (TODAY, NAME, "five", ["five"]) and R.row_config(cfg, NAME)["best"] == "five"


def test_each_file_has_its_own_cards_and_reads_as_our_best_bot():
    cfg = MC.two_councils(file=FILE)
    assert {n: f["cards"] for n, f in cfg["files"].items()} == {"r-plus": "k200", "r4": "k200", "five": "k200", "second": "second", NAME: "k200-flopturn"}
    assert cfg["cards"]["k200-flopturn"] == {"dir": MC.FILES + "/k200-flopturn", "files": finer.ROWS["flopturn"]["sums"]}
    assert {n for n, f in cfg["files"].items() if f["read"] == MC.READ_NOW} == {"five", NAME}
    # So `five` is a stranger to the new file. With the usual cards it isn't.
    assert set(R.row_config(cfg, NAME)["strangers"]) == set(cfg["pool"])
    assert set(R.row_config(MC.two_councils(file={k: v for k, v in FILE.items() if k != "cards"}), NAME)["strangers"]) == {"stranger", "second", "bot"}
    # Both councils are today's, option for option, and nobody has a mend or thinks.
    a, b = cfg["agents"][TODAY], cfg["agents"][TOP]
    assert a.replace("{five}", "X") == b.replace("{%s}" % NAME, "X") and not re.search("patch|think|search", a + b + cfg["agents"]["five"] + cfg["agents"][NAME])


def test_five_is_the_file_that_passed_and_its_page_is_the_fourth_exams():
    five, page = MC.our_files()["five"], os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fourth", "new_file.json")
    with open(page, encoding="utf-8") as f:
        x = json.load(f)
    assert MC.SAT == [page] and five == {"file": x["file"], "bytes": int(x["bytes"]), "sha256": x["sha256"], "cards": "k200", "read": MC.READ} and x["run"] == "one-tree-1"
    with open(os.path.join(J.ROOT, "docs", "research", "runs", "exam", "thinker", "FROZEN_FIVE.md"), encoding="utf-8") as f:
        assert x["sha256"][:8] in f.read()
    assert (BEFORE.BEST, BEFORE.SAT, BEFORE.NEW_COUNCIL_SEED) == ("big-tree", [], 1316722) and set(BEFORE.our_files()) == {"r-plus", "r4", "big-tree"} | set(MC.STRONG)


def test_the_card_says_what_wide_t_says_about_a_file_that_reads_as_five():
    said = " ".join(MC.two_councils(file=FILE)["rows"][NAME]["beside"])
    assert "131 ± 35 less from five than from the fixed file" in said and "beside five's -131" in said and "57" not in said
    with open(os.path.join(J.ROOT, "docs", "research", "runs", "exam", "fourth", "RESULTS.md"), encoding="utf-8") as f:
        page = f.read()
    assert "| wide-T wins more than from R+ (limit 20, error included) | -131.1 ± 35.4 |" in page and "-145.7 ± 11.5" in page


# --- the page of the new file ------------------------------------------------------------------------------

def test_the_repositorys_pages_are_empty_or_whole():
    with open(os.path.join(FOLDER, "settings.json"), encoding="utf-8") as f:
        assert json.load(f)["council"] == MC.OUT
    with open(os.path.join(FOLDER, "new_file.json"), encoding="utf-8") as f:
        x = json.load(f)
    if x["sits"] == MC.OUT:
        assert x == EMPTY
        with pytest.raises(SystemExit):
            load().config()
    else:
        cfg = load().config()
        J.check_config(cfg)
        assert cfg["files"][x["name"]]["sha256"] == x["sha256"]


@pytest.fixture
def trained(kit, tmp_path, monkeypatch):
    """The training as it lies on the Mac when it is done: its record, and the plan that was launched. Only its reader's words are made up, because they need the bucket."""
    (tmp_path / "form.json").write_text(json.dumps(FORM))
    monkeypatch.setattr(longer, "FORM", str(tmp_path / "form.json"))
    monkeypatch.setattr(finer, "tables", lambda f: {"dir": "x", "files": {t: {"bytes": 1, "sha256": s} for t, s in finer.ROWS[f["cards"]]["sums"].items()}})      # 157 MB that lie on the Mac
    T = kit.training()
    monkeypatch.setattr(kit, "training", lambda: T)
    T.said = "DONE. For the exam: x\n" + T.STEPS.ABOUT
    monkeypatch.setattr(T.STEPS, "result", lambda folder, conf: T.said)
    (tmp_path / T.STEPS.b.CONFIG).write_text(json.dumps(longer.plan(FORM)))
    (tmp_path / "s1b-bp2-summary.json").write_text(json.dumps({"training": {"files": [{"file": "long-tree-817750000.bps", "bytes": 1, "sha256": "cd" * 32}, {**MADE, "seconds": 1}]}}))
    return T


def page(kit, tmp_path, *words):
    return kit.page(str(tmp_path), *words, conf=str(tmp_path))


def now():
    with open(MC.NEW_FILE, encoding="utf-8") as f:
        return json.load(f)


def test_the_page_comes_from_the_trainings_record(kit, trained, tmp_path):
    said = page(kit, tmp_path)
    assert said.endswith("four-flopturn, long-tree-3271000000.bps, 15,965,430,000 bytes, card tables k200-flopturn")
    with open(os.path.join(FOLDER, "settings.json"), encoding="utf-8") as f:
        words = json.load(f)["owner on memory"]
    assert now() == {**FILE, "owner on memory": words} and words
    assert kit.config()["files"][NAME]["sha256"] == MADE["sha256"]
    with pytest.raises(SystemExit, match="already holds a file"):
        page(kit, tmp_path)


def test_the_page_isnt_written_for_another_training_or_one_that_isnt_done(kit, trained, tmp_path):
    def refused(words, *seen):
        with pytest.raises(SystemExit) as e:
            page(kit, tmp_path, *seen)
        assert words in str(e.value) and now() == EMPTY

    good, trained.said = trained.said, "memory: 110 GB at the most\nNOT FINISHED"
    refused("the training isn't done")
    trained.said = "TRAINED, BUT NOT DONE: long-tree-3271000000.bps can't be seen in the bucket"
    refused("the training isn't done", "the manager: go")
    trained.said = good + f"\n{trained.STEPS.WAIT}: it lost to five"
    refused("the manager looks at that first")
    refused("the manager looks at that first", "  ")
    plan = tmp_path / trained.STEPS.b.CONFIG
    plan.write_text(json.dumps(longer.plan({**FORM, "cards": "k200"})))
    refused("isn't the one in long_training/form.json", "the manager, 28 December: go")
    plan.write_text(json.dumps(longer.plan(FORM)))
    assert "wrote" in page(kit, tmp_path, "the manager, 28 December: go")


def test_a_training_with_the_usual_cards_gets_no_line_for_them(kit, trained, tmp_path):
    form = {**FORM, "cards": "k200"}
    (tmp_path / "form.json").write_text(json.dumps(form))
    (tmp_path / trained.STEPS.b.CONFIG).write_text(json.dumps(longer.plan(form)))
    assert page(kit, tmp_path).endswith("card tables k200") and "cards" not in now() and now()["name"] == "four-k200"


# --- the launch's steps ------------------------------------------------------------------------------------

def test_the_launchs_steps(kit, tmp_path, monkeypatch):
    with open(MC.NEW_FILE, "w", encoding="utf-8") as f:
        json.dump(FILE, f)
    conf = str(tmp_path)
    assert kit.settings(conf) == "ready" and "already exists" in kit.settings(conf)
    s = cloud.load(str(tmp_path / "cloud-exam-fifth.env"), environ={}, require_file=True)
    assert s.problems(for_launch=False) == [] and (s.values["RUN_NAME"], s.BUDGET_USD) == ("exam-fifth-1", 5.0) and s.values["TRAINER_CONFIG"] == str(tmp_path / "exam-fifth.json")
    assert s.values["TRAINER_PYTHON_MODULE"] == "tools.exam.job" and {"~/abstraction/k200", "~/abstraction/k200-second", "~/abstraction/k200-flopturn"} < set(s.values["TRAINER_FILES"])
    cfg = json.loads((tmp_path / "exam-fifth.json").read_text())
    reuse = s.values["REUSE_ARTIFACTS"]
    assert {f["file"] for f in cfg["files"].values()} | {"exam-stranger.bps", "exam-small.bps"} == {x.split(":")[1] for x in reuse} and len(reuse) == 7
    assert "long-tree-1:" + MADE["file"] in reuse and "one-tree-1:" + cfg["files"]["five"]["file"] in reuse and not [x for x in reuse if "hands-file" in x]
    changed, size = [], {f["file"]: f["bytes"] for f in cfg["files"].values()}

    def run(cmd, **_):
        if cmd[0] == "git":
            out = "abc1234" if cmd[1] == "log" else "\n".join(f"?? {x}" for x in changed if any(x.startswith(p) for p in cmd[4:]))
        else:
            out = f"  {size.get(cmd[4].rsplit('/', 1)[1], 7)}  2026-12-28T00:00:00Z  {cmd[4]}"
        return kit.kit.subprocess.CompletedProcess(cmd, 0, out + "\n", "")

    monkeypatch.setattr(kit.kit.subprocess, "run", run)
    assert kit.files(conf).endswith("all 7 files are there") and "secret" not in kit.files(conf)
    assert kit.sources(conf) == f"sources match: commit abc1234. The new file {NAME} ({MADE['file']}) sits too, alone and with today's council."
    size[MADE["file"]] = 5
    assert kit.files(conf).endswith("1 WRONG: stop")
    changed.append("engine/crates/exam/src/main.rs")
    assert kit.sources(conf) == "SOURCES DIFFER: stop"


def test_the_fourth_exams_kit_keeps_its_day(kit):
    old = kit.load("exam_fourth_kit", "..", "fourth", "prepare.py")
    assert old.MC is BEFORE and old.HERE.endswith("fourth") and old.CONFIG == "exam-fourth.json" and old.MC.BEST == "big-tree"


# --- the answer ----------------------------------------------------------------------------------------------

@pytest.mark.parametrize("gain, words, never", [
    (2.0, ("**four-flopturn is a better file than five.**", "**With today's council four-flopturn clearly beats our best bot"), ("big-tree",)),
    (0.0, ("**four-flopturn isn't shown to be a better file than five:**", "Our best bot stays five-council"), ("big-tree", "clearly beats"))])
def test_the_answer_names_five_and_says_what_sat_here(kit, monkeypatch, gain, words, never):
    monkeypatch.setattr("tools.exam.tests.test_fourth.MC", MC)
    monkeypatch.setattr("tools.exam.tests.test_fourth.FILE", FILE)
    up = {"weak": gain, "strong": gain}
    cfg, got = whole({NAME: up, TOP: up}, both=False)
    got["exam-sources.json"] = {"trees": {**dict.fromkeys(cfg["files"], "lean"), "five": "other", NAME: "other"}}
    said = kit.whole_page(cfg, got)
    answer = said[said.index("# The answer, by the plan's own rule"):]
    assert answer.count(kit.WHO) == said.count(kit.WHO) == 1 and "without the thinking and without the mend" in answer and "\u2014" not in said
    for w in words:
        assert w in answer, answer
    for w in never:
        assert w not in answer, answer


# --- the pages, and the small run ----------------------------------------------------------------------------

def test_the_seeds_are_registered_and_nobody_else_has_them():
    with open(os.path.join(J.ROOT, "docs", "research", "seeds.json"), encoding="utf-8") as f:
        rows = json.load(f)["allocations"]
    named = [x["name"] for x in rows if re.search(r"1,316,73[345]", x["use"])]
    assert named == ["exam-judging"] and [x["name"] for x in rows if x["seeds"][0] <= MC.NEW_COUNCIL_SEED <= x["seeds"][1]] == ["exam-judging"]


def test_the_pages_say_what_the_kit_does():
    plan, launch, env = text("PLAN.md"), text("LAUNCH.md"), text("cloud-exam-fifth.env.example")
    assert "BUDGET_USD=5.00\n" in env and "**$5.00**" in plan and "**Cap $5.00**" in launch and "\nRUN_NAME=exam-fifth-1\n" in env
    assert all(x in plan and x in launch for x in ("1,316,733", "1,316,734", "1,316,735"))
    for page in (plan, launch, env):
        assert "\u2014" not in page and not re.search(r"^(PROJECT|BUCKET|SERVICE_ACCOUNT)=.+", page, re.M)
    for line in launch.splitlines():
        for part in line.split("&&") if line.startswith("cd ") else []:
            if re.search(r"\bgit\b.*\b(pull|commit|push|fetch|merge)\b", part):
                assert "gc.auto=0 -c maintenance.auto=false" in part, part
    assert set(re.findall(r"fifth/prepare\.py (\w+)", launch)) == {"page", "settings", "sources", "files", "result"}


def test_the_small_whole_run_has_the_exams_shape(tmp_path):
    dry = load("dry_run")
    small_files(tmp_path)
    (tmp_path / "fine.bps").write_bytes(b"x" * 14)
    (tmp_path / "fine").mkdir()
    for f in J.ABS:
        (tmp_path / "fine" / f).write_bytes(b"fine")
    small, real = dry.config(str(tmp_path), "fine.bps:fine"), MC.two_councils(file=FILE)
    J.check_config(small)
    assert small["files"]["five"]["file"] == "mwi2.bps" and (small["files"]["newer"]["file"], small["files"]["newer"]["cards"]) == ("fine.bps", "fine")
    assert (small["best"], small["pool"], small["strangers"]) == (TODAY, ["five", "stranger", "bot"], ["five", "stranger", "bot"]) and small["seeds"]["test"] == [1316654, 1316655]
    as_real = lambda x: json.loads(json.dumps(x).replace("newer", NAME))
    rows = {n: {k: v for k, v in as_real(small["rows"][n]).items() if k not in ("sessions", "beside")} for n in ("newer", "newer-council")}
    assert {n.replace("newer", NAME): r for n, r in rows.items()} == {n: {k: v for k, v in real["rows"][n].items() if k not in ("sessions", "beside")} for n in (NAME, TOP)}
    assert as_real(small["agents"]["newer-council"]) == real["agents"][TOP] and small["agents"][TODAY] == real["agents"][TODAY]


def test_the_small_run_takes_the_outside_bots_small_file(tmp_path, monkeypatch):
    dry, seen = load("dry_run"), []
    monkeypatch.setattr(J, "PINNED", {"weights": {"file": "big", "bytes": 9, "sha256": "0", "parts": ["x"]}, "cards": {"file": "c"}})
    monkeypatch.setattr(J, "main", lambda a: seen.append(a) or 0)
    (tmp_path / "small.plcp").write_bytes(b"abc")
    assert dry.job(str(tmp_path / "small.plcp"), "--config", "c.json", "--checkpoint-dir", str(tmp_path / "run")) == 0
    assert J.PINNED == {"weights": {"file": "small.plcp", "bytes": 3, "sha256": dry.SMALL_B, "parts": []}, "cards": {"file": "c"}} and seen == [["--config", "c.json", "--checkpoint-dir", str(tmp_path / "run")]]
    assert (tmp_path / "run" / "work" / "outside-file" / "small.plcp").read_bytes() == b"abc"
    with open(os.path.join(J.ROOT, "docs", "research", "runs", "outside_bot", "SMALL.md"), encoding="utf-8") as f:
        assert dry.SMALL_B in f.read()

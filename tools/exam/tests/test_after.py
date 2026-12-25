"""The rented job after the third exam (docs/research/runs/exam/after/): its steps and commands, its settings, and its readings on made-up tables."""
import importlib.util
import json
import os
import tarfile

import pytest

from tools.cloud import settings as cloud
from tools.exam import job as J
from tools.exam import make_config as MC
from tools.exam import read as R
from tools.exam import steps as S

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "after")


@pytest.fixture(scope="module")
def kit():
    spec = importlib.util.spec_from_file_location("exam_after_prepare", os.path.join(FOLDER, "prepare.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture(scope="module")
def cfg(kit):
    return json.loads(json.dumps(kit.config()))


def step(cfg, name):
    return next(s for s in cfg["steps"] if s["name"] == name)


def exams(monkeypatch):
    """The third exam, as it was launched."""
    monkeypatch.setattr(MC, "BEST", "r4")
    f = MC.our_files()["big-tree"]
    with open(MC.FROZEN_COUNCIL, encoding="utf-8") as x:
        page = json.load(x)
    return MC.version("big-tree", f["file"], f["bytes"], f["sha256"], 1316713, reader=True,
                      council={**page, "owner on memory": "yes", "council's code": "x", "free tests": "", "owner on two steps": "yes"})


def test_the_first_steps_can_go_alone(cfg):
    on = [s["name"] for s in cfg["steps"] if s["on"] == "yes"]
    assert on[:2] == ["folk", "br6"]        # whatever comes later never waits for the others, and comes after them
    assert {"big-tree", "r4"} <= set(cfg["files"]) and cfg["fetched"] == ["b"]


def test_our_best_bot_is_the_one_that_passed_the_exam(cfg, monkeypatch):
    then = exams(monkeypatch)
    for name in ("big-tree", "big-tree-council", "r4"):
        assert cfg["agents"][name] == then["agents"][name]
        assert cfg["files"].get(name) == then["files"].get(name)
    assert cfg["agents"]["b"] == then["agents"]["bot"]


def test_the_councils_on_b_are_those_of_the_tables_it_is_compared_with(cfg):
    # docs/research/runs/council/folk/on_b/run.sh, its lines F, C and A.
    f = "plcp:{b}"
    c = f"council:{f}&map=1&kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat"
    theirs = [f, f"{c}&pays=0.06&credit=7.5", f"{c}&pays=0.24&credit=7.5&agree=off", f"{c}&pays=0.06&credit=7.5&agree=off"]
    cmd = next(k for k in step(cfg, "folk")["known"] if k["name"] == "b")["cmd"]
    names = [x[len("{agent:"):-1] for x in cmd[cmd.index("--agent") + 1].split(",")]
    assert [cfg["agents"][n] for n in names] == theirs
    same = [cfg["agents"][n].replace("plcp:{b}", "FILE") for n in ("b-council", "b-average")]
    assert same == [cfg["agents"][n].replace("{big-tree}", "FILE") for n in ("big-tree-council", "big-tree-average")]


def test_the_same_tables_for_everybody_and_all_thousand(cfg):
    s, seen = step(cfg, "folk"), []
    for r in s["runs"]:
        get = lambda k: r["cmd"][r["cmd"].index(k) + 1]     # noqa: E731, B023
        assert (get("--seed"), get("--hands"), get("--agent")) == ("1317844", "300", "{agent:big-tree-council},{agent:big-tree},{agent:big-tree-average},{agent:r4}")
        seen += range(int(get("--first")), int(get("--first")) + int(get("--sessions")))
    assert seen == list(range(1000))
    assert all(len(k["rows"]) == 20 for k in s["known"])


def test_the_known_rows_are_those_that_were_played_beside_b(kit):
    rows = os.path.join(kit.read_folk.ON_B, "rows-0-599.tar.xz")
    if os.path.exists(rows):        # with the pull request that brings B's tables
        got, _ = kit.read_folk.load("/nowhere")
        known = [[got[n][s] for n in kit.read_folk.B] for s in range(20)]
        assert known == kit.load("known.json")["b"]["rows"]
    assert len(kit.load("known.json")["b"]["rows"]) == 20


def test_br6_is_asked_exactly_as_in_the_exam(cfg, monkeypatch, tmp_path):
    then = exams(monkeypatch)
    job = J.Job(then, str(tmp_path), text="", blueprint="/bin/blueprint")
    job.threads, said = 64, {}
    monkeypatch.setattr(job, "run_one", lambda what, cmd, **more: said.update(cmd=[str(c) for c in cmd], **more) or (_ for _ in ()).throw(J.Failed("enough")))
    size, other = (then["files"][n]["bytes"] for n in ("big-tree", "r-plus"))
    with pytest.raises(J.Failed):
        job.respond("big-tree", size / other, limit=J.OWN_TREE["seconds"])
    s, w = step(cfg, "br6"), job.where("big-tree")
    fill = {"{program:blueprint}": "/bin/blueprint", "{file:big-tree}": w["path"], "{cards:big-tree}": w["cards"], "{scratch}/answer.bps": os.path.join(job.work, "answer.bps"), "{threads}": "64"}
    assert [fill.get(x, x) for x in s["runs"][0]["cmd"]] == said["cmd"]
    # The same rounds, so the same answer. It only gets a quarter of an hour more to finish them.
    assert said["limit"] == 3600 and s["limit"] == 75 and abs(s["gb"] - (J.OWN_TREE["gb"] + J.OWN_TREE["times"] * size / 1e9)) < 0.1


def test_the_settings_are_whole_and_nothing_private_is_printed(kit, tmp_path, monkeypatch):
    (tmp_path / kit.OLD).write_text("PROJECT=p\nBUCKET=secret-bucket\nSERVICE_ACCOUNT=s@p.iam.gserviceaccount.com\nRUN_NAME=old\n")
    assert kit.settings(str(tmp_path)).startswith("ready: folk, br6") and "already exists" in kit.settings(str(tmp_path))
    got, cfg = kit.env(str(tmp_path / kit.SETTINGS)), json.loads((tmp_path / kit.CONFIG).read_text())
    assert (got["PROJECT"], got["RUN_NAME"], got["TRAINER_PYTHON_MODULE"], got["ARTIFACT_PATTERNS"]) == ("p", "after-1", "tools.exam.steps", S.PREFIX + "*")
    assert 0 < float(got["BUDGET_USD"]) <= 5
    assert {x.split(":")[1] for x in got["REUSE_ARTIFACTS"].split(",")} == {f["file"] for f in cfg["files"].values()} | {f"exam-{n}.bps" for n in cfg["trained"]}
    s = cloud.load(str(tmp_path / kit.SETTINGS), environ={}, require_file=True)
    assert s.BUDGET_USD <= 5 and s.DELETE_WHEN_FINISHED
    size = {f["file"]: f["bytes"] for f in cfg["files"].values()}

    def run(cmd, **_):
        if cmd[0] == "git":
            return kit.subprocess.CompletedProcess(cmd, 0, "abc1234\n" if cmd[1] == "log" else "", "")
        assert cmd[4].startswith("gs://secret-bucket/runs/")
        return kit.subprocess.CompletedProcess(cmd, 0, f"  {size.get(cmd[4].rsplit('/', 1)[1], 7)}  2026-12-25T00:00:00Z  {cmd[4]}\n", "")

    monkeypatch.setattr(kit.subprocess, "run", run)
    said = kit.stored(str(tmp_path))
    assert said.endswith("files are there") and "secret" not in said
    size[MC.STRONG["r4"]["file"]] = 5
    assert kit.stored(str(tmp_path)).endswith("1 WRONG: stop")
    assert kit.sources(str(tmp_path)).startswith("sources match: commit abc1234. On: folk, br6")
    monkeypatch.setattr(MC, "READ", "never-all-in")     # another checkout would make another config
    assert kit.sources(str(tmp_path)) == "SOURCES DIFFER: stop"


def test_the_price_fits_under_the_cap_and_the_limits_leave_room(kit):
    said = kit.price()
    cost, cap = (float(x.split()[0].rstrip(",")) for x in said.rsplit("$", 2)[1:])
    assert cost < cap <= 5 and "together about" in said
    on = [s for s in kit.load("steps.json")["steps"] if s["on"] == "yes"]
    assert all(0 < s["expects"] <= s["minutes"] <= s["limit"] for s in on)
    # Even if both steps run into their limits, the cap isn't reached.
    minutes = cap / kit.PRICE * 60 - 15
    assert kit.START + on[0]["limit"] + on[1]["limit"] < minutes


def test_the_small_file_goes_out_only_after_a_clean_check(kit, tmp_path):
    steps = kit.load("steps.json")["steps"]
    s = next(s for s in steps if s["name"] == "small")
    s["on"] = "yes"
    cfg = kit.config(steps)         # with its switch on it is a whole step
    assert [r["cmd"][2] for r in step(cfg, "small")["runs"]] == ["look", "make", "check"] and s["keep"] == {s["runs"][1]["cmd"][-1]: "big-tree-small.bps"}
    (tmp_path / "after-small--check.json").write_text(json.dumps({"numbers": 1234567, "different": 0, "the_same": True}))
    (tmp_path / "after-small--make.json").write_text(json.dumps({"old_bytes": 16.5e9, "small_bytes": 1.3e9, "times_smaller": 12.7}))
    assert "all 1,234,567 numbers" in kit.small(str(tmp_path))[0]


def test_the_step_about_bs_lead_is_whole_with_its_switch_on(kit):
    steps = kit.load("steps.json")["steps"]
    s = next(s for s in steps if s["name"] == "where")
    s.update(on="yes", kit=os.path.relpath(FOLDER, J.ROOT))         # its own scripts come with its own pull request
    got = step(kit.config(steps), "where")
    assert [r["cmd"] for r in got["runs"]] == [["bash", "{kit}/" + x] for x in ("run.sh", "sizes.sh", "after.sh")]
    env = got["runs"][0]["env"]
    assert all(r["env"] == env for r in got["runs"]) and {env[k] for k in ("SEED", "FRESH", "CARDS")} == {"1318170", "1318172", "1318176"}      # the full-size seeds of its plan, no others
    assert set(got["kit"]["files"]) == {"prepare.py", "read_folk.py", "dry_run.py"}


@pytest.mark.parametrize("seed", ["1317861", "1,317,880", "1316801"])
def test_a_step_with_sealed_people_is_refused_on_the_mac(kit, seed):
    steps = kit.load("steps.json")["steps"]
    steps[0]["runs"][0]["cmd"][4] = seed
    with pytest.raises(SystemExit, match="sealed"):
        kit.config(steps)


# --- the readings ---

def made_up(kit, tmp_path, best=40.0, b0=30.0, b=38.0, *, tables=1000, b_tables=600, illegal=0):
    folder, on_b = tmp_path / "got", tmp_path / "on_b"
    folder.mkdir(), on_b.mkdir()
    luck = lambda s, k: ((s * 37 + k * 11) % 21 - 10) * 3.0        # noqa: E731  the same cards for everybody, and a little of its own
    row = lambda s, v: json.dumps({"session": s, "bb_per_100": [x + luck(s, 0) + luck(s, i + 1) / 3 for i, x in enumerate(v)], "illegal": [illegal] * len(v)})       # noqa: E731
    for first, n in ((0, 200), (200, 400), (600, 400)):
        (folder / f"after-folk--part-{first}.jsonl").write_text("\n".join(row(s, [best, 25.0, 45.0, 20.0]) for s in range(first, min(first + n, tables))))
    part = tmp_path / "part-0.jsonl"
    part.write_text("\n".join([*(row(s, [20.0, b, 41.0, 50.0]) for s in range(b_tables)), json.dumps({"agent": "x", "bb_per_100": 1.0})]))
    with tarfile.open(on_b / "rows-0-599.tar.xz", "w:xz") as t:
        t.add(part, "part-0.jsonl")
    (tmp_path / "b0.jsonl").write_text("\n".join(json.dumps({"session": s, "bb_per_100": [b0 + luck(s, 0) + luck(s, 7) / 3]}) for s in range(1000)))
    return str(folder), {"on_b": str(on_b), "b0": str(tmp_path / "b0.jsonl")}


@pytest.mark.parametrize("best, b0, b, first, second", [
    (40.0, 30.0, 30.0, "is ahead of the old rule engine", "wins clearly more from single real people than the outside bot's"),
    (40.0, 50.0, 50.0, "The old rule engine is still ahead", "speaks against the choice"),
    (40.0, 40.1, 39.9, "can't be told apart", "These tables speak for neither")])
def test_one_plain_sentence_for_each_case(kit, tmp_path, best, b0, b, first, second):
    folder, where = made_up(kit, tmp_path, best, b0, b)
    got = kit.read_folk.page(folder, **where)
    assert first in got[0] and second in got[1] and "Over 600 tables" in got[1]
    assert "| Our best bot minus B0 | 1,000 |" in got[3] and "| Our best bot minus the outside bot's file with the council | 600 |" in got[3]


def test_the_figures_are_by_table(kit, tmp_path):
    folder, where = made_up(kit, tmp_path)
    got, _ = kit.read_folk.load(folder, **where)
    d = kit.read_folk.minus(got, "best", "b0")
    m, e = kit.read_folk.mean(d)
    alone = kit.read_folk.mean(list(got["best"].values()))[1]
    assert len(d) == 1000 and abs(m - 10) < 0.5 and e < alone       # the cards' luck is the same for both, so the difference is surer


def test_no_answer_before_every_table_is_there_and_an_illegal_move_is_said_first(kit, tmp_path):
    folder, where = made_up(kit, tmp_path, tables=700)
    assert kit.read_folk.page(folder, **where) == ["**Not yet:** 700 of 1,000 tables are there. The answer is read once, over all of them."]
    (tmp_path / "x").mkdir()
    folder, where = made_up(kit, tmp_path / "x", illegal=1)
    assert "4000 ILLEGAL MOVES" in kit.read_folk.page(folder, **where)[0]


@pytest.mark.parametrize("won, word", [(6.17, "No hole"), (6.19, "A HOLE"), (-3.0, "No hole")])
def test_br6s_bar(kit, tmp_path, won, word):
    (tmp_path / "after-br6--answer.jsonl").write_text(json.dumps({"iterations": 5049849407, "train_seconds": 2900.0, "peak_resident_bytes": 70e9, "value": {"bb_per_100": won, "std_err": 0.4}}))
    (tmp_path / "after-br6.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 3000}))
    (tmp_path / "after-folk.json").write_text(json.dumps({"state": "failed", "why": "told to", "tries": 1}))
    assert word in kit.br6(str(tmp_path))[0] and kit.MOST == R.BR6
    page = kit.result(str(tmp_path))
    assert word in page and "## folk: **FAILED**" in page and "Why: told to" in page and "not reached yet" in page


def test_a_result_that_cant_be_read_hides_no_other_answer(kit, tmp_path):
    for n in ("folk", "br6"):
        (tmp_path / f"after-{n}.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 60}))
    (tmp_path / "after-folk--part-0.jsonl").write_text("half a li")
    (tmp_path / "after-br6--answer.jsonl").write_text(json.dumps({"iterations": 5, "train_seconds": 60, "value": {"bb_per_100": 9.0, "std_err": 0.4}}))
    page = kit.result(str(tmp_path))
    assert "COULDN'T BE READ" in page.split("## br6")[0] and "A HOLE" in page.split("## br6")[1]

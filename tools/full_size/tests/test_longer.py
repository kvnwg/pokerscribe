"""The longer training's kit (tools/full_size/longer.py): what differs from `five`'s own training and nothing else, that no new file lies on top of `five`, that the time, the
cap and the disk fit together, and that nothing can be launched before the lab's word and the owner's cap."""
import fnmatch
import importlib.util
import json
import os
import shutil

import pytest

from tools.cloud import settings as cloud
from tools.full_size import finer, kit, longer
from tools.full_size import job as J
from tools.full_size import one_tree as O

HERE = os.path.join(kit.RUNS, "next_tree", "long_training")
EXAMPLE = os.path.join(HERE, "cloud-long-tree-1.env.example")
ROWS = sorted(longer.LIMITS)


def of(row, reading="a page"):
    return {"form": "five", "cards": row[1], "length": row[0], "reading": reading}


def committed(row):
    with open(os.path.join(HERE, "plans", f"{row[0]}-{row[1]}.json"), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(autouse=True)
def tables(monkeypatch):
    """No card tables lie on a test machine: the committed plan says their bytes and sums, and the sums have to be the lab's."""
    own = committed(("four", "flopturn"))["own_tables"]
    assert {t: x["sha256"] for t, x in own["files"].items()} == finer.SUMS["flopturn"]
    monkeypatch.setattr(finer, "tables", lambda f: json.loads(json.dumps(own)))


@pytest.fixture
def example():
    return cloud.load(EXAMPLE, environ={}, require_file=True)


@pytest.mark.parametrize("row", ROWS)
def test_the_committed_plans_are_the_makers_and_the_job_takes_them(row):
    cfg = longer.plan(of(row))
    assert cfg == committed(row)
    longer.launch(of(row))          # the job's own check of a config
    with pytest.raises(SystemExit, match="hasn't said yes"):
        longer.launch(of(row, ""))


@pytest.mark.parametrize("row", ROWS)
def test_only_the_length_and_what_hangs_on_it_differs_from_fives_training(row):
    new, old = longer.plan(of(row)), (finer if row[1] != "k200" else O).plan(of(row))
    t, u = new["training"], old["training"]
    times = {"four": 4, "eight": 8}[row[0]]
    assert t["at"][-1] == times * u["at"][-1] and t["max_iterations"] == t["at"][-1] and all(x % t["round"] == 0 for x in t["at"])
    a, b = t["trainer"]["spec"]["training"], u["trainer"]["spec"]["training"]
    assert a["linear"] == [4 * x for x in b["linear"]] and a["linear"][1] <= t["at"][1]
    assert (a["compact_scale"], a["regret_floor"]) == (25.0, -8e7) and -2 ** 31 / 25 < -8e7        # room below the floor in the engine's whole numbers
    for x in (a, b):
        x.pop("linear"), x.pop("seed"), x.pop("compact_scale"), x.pop("regret_floor")
    for x in (t, u):
        for k in ("at", "max_iterations", "slowest", "slowest_start", "end_by"):
            x.pop(k)
    for x in (new, old):
        x["files"].pop("plain"), x["agents"].pop("plain"), x.pop("kind"), x.pop("about"), x.pop("matches"), x["attack"].pop("seed"), x["attack"]["last"].pop("seed")
    assert (new.pop("stop"), new["attack"].pop("stop")) == ({"p1": 1.5, "p2": 0.75}, {"p1": 5.0, "p2": 5.0}) and new["attack"]["deals"] == 600000
    assert (old.pop("stop"), old["attack"].pop("stop")) == ({"p1": 3.0, "p2": 1.5}, {"p1": 8.0, "p2": 8.0})
    assert new == old


def test_a_healthy_file_stays_and_a_broken_one_ends_the_run():
    """The errors are those that `five`'s own matches had (0.21 and 0.22, fcpa6 0.63)."""
    job = object.__new__(longer.K.J.Job)
    job.cfg = longer.plan(of(("four", "flopturn")))

    def over(label, alone=0.0, other=0.0, more=0.0):
        return job.over(label, {"plain": {"alone": {"bb100": alone, "se": 0.21}, "plain_alone": {"bb100": other, "se": 0.22}}, "attack": {"more": {"bb100": more, "se": 0.63}}})
    assert not over("p1", -0.46, 0.46, 1.7) and not over("p2", -0.46, 0.46, 1.7)      # as far behind as `five`'s own quarter was behind the finished `five`
    assert not over("p1", -2.0) and over("p1", -2.1)["seat"] == "alone" and over("p1", 0, 2.1)["seat"] == "plain_alone"
    assert not over("p2", -1.25) and over("p2", -1.3)["seat"] == "alone" and over("p2", 0, 0, 6.7)["seat"] == "attack" and not over("p2", 0, 0, 6.5)


def test_no_new_file_lies_on_top_of_five(example):
    for row in ROWS:
        cfg = longer.plan(of(row))
        plain = cfg["files"]["plain"]["file"]
        assert plain == f"one-tree-{longer.FIVE}.bps" and plain not in [f"{cfg['kind']}-{x}.bps" for x in cfg["training"]["at"]]
        assert not [p for p in example.artifact_patterns if fnmatch.fnmatch(plain, p)]
        assert all(any(fnmatch.fnmatch(f"{cfg['kind']}-{x}.bps", p) for p in example.artifact_patterns) for x in cfg["training"]["at"])
    seeds = {longer.SEED + i for i in range(5)} | {longer.ATTACKER, longer.OTHER}
    assert len(seeds) == 7 and not seeds & {O.SEED + i for i in range(8)}


@pytest.mark.parametrize("row", ROWS)
def test_the_time_the_cap_and_the_disk_fit_together(row, example):
    slowest, start, end_by, cap = longer.LIMITS[row]
    minutes, rounds = 60 * cap / example.price_per_hour, longer.AT[row[0]][-1]
    after = J.AFTER / 60 + (finer.JOB.LONGER / 60 if row[1] != "k200" else 0)
    assert end_by + after + int(example.BUDGET_MARGIN_MINUTES) <= minutes
    assert longer.ENOUGH <= slowest * 60 * (end_by - 33) / rounds < 1.0 <= 125000 * 60 * (end_by - 33) / rounds        # at the slowest speed that goes on, nine tenths; all at 125,000
    assert start > slowest
    e = {k: int(v) for k, v in longer.env(of(row)).items() if k.endswith("_GB")}
    assert 2 * e["CHECKPOINT_GB"] + e["ARTIFACTS_GB"] + 30 < e["DISK_SIZE_GB"] and e["TRAINER_MEMORY_GB"] + 15 < O.HOLDS["c4a-highcpu-64"]


def test_the_example_is_the_committed_rows_and_eight_times_needs_the_owners_cap(example, monkeypatch, tmp_path):
    f = longer.form()
    with open(EXAMPLE, encoding="utf-8") as x:
        said = dict(line.rstrip("\n").split("=", 1) for line in x if "=" in line and not line.startswith("#"))
    assert f == {**of(("four", "flopturn")), "reading": f["reading"]} and {k: said[k] for k in longer.env(f)} == longer.env(f)
    spec = importlib.util.spec_from_file_location("long_prepare", os.path.join(HERE, "prepare.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    monkeypatch.setattr(longer, "form", lambda: of(("eight", "k200")))
    assert P.settings("1.45").startswith("STOP: the example's cap is $17.00") and P.settings("1.60").startswith("NO LAUNCH")
    assert P.fives("speed (big-tree: 227,144), beside big-tree") == "speed (five: 157,291), beside five"
    with pytest.raises(SystemExit):
        longer.limits(of(("four", "flop")))


# --- the check for holes after a passed exam (holes/PLAN.md) --------------------------------------------------

FILE = {"file": "long-tree-3271000000.bps", "bytes": 15965430000, "sha256": "ab" * 32}
PAGE = {"sits": "yes", "name": "four-flopturn", **FILE, "bytes": str(FILE["bytes"]), "run": "long-tree-1", "owner on memory": "yes, made up", "cards": "k200-flopturn"}


def load(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(kit.RUNS, *path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture
def after(tmp_path, monkeypatch):
    """The training's record and the exam's page as they lie on the Mac after a passed exam, and a job folder of its own."""
    P = load("long_prepare", "next_tree", "long_training", "prepare.py")
    (tmp_path / "s1b-bp2-summary.json").write_text(json.dumps({"training": {"files": [{**FILE, "file": "long-tree-817750000.bps"}, {**FILE, "seconds": 1}]}}))
    (tmp_path / "new_file.json").write_text(json.dumps(PAGE))
    (tmp_path / "holes").mkdir()
    for x in ("cloud-long-tree-holes.env.example", "readers.py"):
        shutil.copy(os.path.join(HERE, "holes", x), tmp_path / "holes")
    monkeypatch.setattr(P.exams, "NEW_FILE", str(tmp_path / "new_file.json"))
    monkeypatch.setattr(P, "HOLES", str(tmp_path / "holes" / "steps.json"))
    monkeypatch.setattr(longer, "form", lambda: of(("four", "flopturn")))
    return P


def test_the_check_for_holes_asks_what_the_exam_asks_in_each_seat_about_the_file_that_sat_it(after, tmp_path):
    assert "23,308,017,345 numbers" in after.holes(str(tmp_path), "a page")
    with open(tmp_path / "holes" / "steps.json", encoding="utf-8") as f:
        job = json.load(f)
    cfg, steps = after.exams.two_councils(), job["steps"]
    assert job["files"] == {"four-flopturn": {"run": "long-tree-1", **FILE, "cards": "k200-flopturn"}} and "a page" in job["about"]
    # The command is the one that the exam's own code would give, with as many more rounds as there are more numbers, each street by its own groups.
    J1 = after.one_tree().exam
    exam, said, name = J1.Job(json.loads(json.dumps(cfg)), str(tmp_path / "job"), text="", blueprint="/bin/blueprint"), {}, "four-flopturn"
    exam.threads, exam.run_one = 64, lambda what, cmd, **more: said.update(cmd=[str(c) for c in cmd]) or (_ for _ in ()).throw(J1.Failed("enough"))
    with pytest.raises(J1.Failed):
        exam.respond(name, 2 * 23308017345 / 5881958696)
    w = exam.where(name)
    fill = {"{program:blueprint}": "/bin/blueprint", "{file:%s}" % name: w["path"], "{cards:%s}" % name: w["cards"], "{scratch}/answer.bps": os.path.join(exam.work, "answer.bps"), "{threads}": "64"}
    # And here it is cut in six: every seat once, a sixth of the rounds, the discounts at a sixth of theirs, 4 million hands. Nothing else differs.
    whole, seats = said["cmd"], []
    at = {x: whole.index(x) + 1 for x in ("--iterations", "--linear", "--value-hands", "--seed", "--value-seed")}
    rounds, linear = int(whole[at["--iterations"]]), [int(x) for x in whole[at["--linear"]].split(",")]
    for s in steps:
        cmd = [fill.get(x, x) for x in s["runs"][0]["cmd"]]
        i = cmd.index("--seat")
        seats.append(int(cmd[i + 1]))
        del cmd[i:i + 2]
        assert s["name"] == f"br6-{seats[-1]}" and len(cmd) == len(whole) and all(a == b for n, (a, b) in enumerate(zip(cmd, whole)) if n not in (at["--iterations"], at["--linear"], at["--value-hands"]))
        mine, its = int(cmd[at["--iterations"]]), [int(x) for x in cmd[at["--linear"]].split(",")]
        assert abs(6 * mine - rounds) <= 3 and all(abs(6 * a - b) <= 45 for a, b in zip(its, linear)) and its[1] == 15 * its[0] < mine and cmd[at["--value-hands"]] == "4000000"
        assert cmd[at["--seed"]] == cmd[at["--value-seed"]] == str(cfg["seeds"]["attack"])
    assert sorted(seats) == [0, 1, 2, 3, 4, 5] and w["cards"].endswith("k200-flopturn")
    # As many rounds for each number as `five` got, to half a percent.
    with open(os.path.join(kit.RUNS, "next_tree", "one_tree", "holes", "steps.json"), encoding="utf-8") as f:
        fives = json.load(f)["steps"][0]
    assert abs(rounds / 23308017345 / (int(fives["runs"][0]["cmd"][9]) / 12135781745) - 1) < 0.005 and all(s[k] == fives[k] for s in steps for k in ("build", "whole", "on"))


@pytest.fixture
def job(after, tmp_path):
    after.holes(str(tmp_path), "a page")
    P = load("holes_prepare", "exam", "after", "prepare.py")
    P.job(str(tmp_path / "holes"))
    (tmp_path / "mac").mkdir()
    (tmp_path / "mac" / P.OLD).write_text("PROJECT=p\nBUCKET=bucket-b\nSERVICE_ACCOUNT=a@b\n")
    assert P.settings(str(tmp_path / "mac")) == "ready: br6-2, br6-1, br6-3, br6-4, br6-5, br6-0"
    with open(tmp_path / "mac" / "long-tree-holes.json", encoding="utf-8") as f:
        return P, json.load(f), cloud.load(str(tmp_path / "mac" / "cloud-long-tree-holes.env"), environ={}, require_file=True)


def test_the_check_for_holes_is_a_whole_job_that_fits_its_machine_and_its_cap(after, job):
    P, cfg, s = job
    assert "together about 228 minutes and $6.80, cap $10.50" in P.price()
    assert s.problems(for_launch=False) == [] and (s.RUN_NAME, s.MACHINE_TYPE, float(s.BUDGET_USD), s.TERMINATION_ACTION) == ("long-tree-holes", "c4a-standard-64", 10.5, "DELETE")
    assert s.values["REUSE_ARTIFACTS"] == [f"long-tree-1:{FILE['file']}"] and s.values["TRAINER_FILES"] == ["~/abstraction/k200-flopturn"]
    assert cfg["cards"]["k200-flopturn"]["files"] == finer.SUMS["flopturn"] and cfg["files"]["four-flopturn"]["sha256"] == FILE["sha256"]
    # Memory: the same reckoning is over what BR6 really took from `five` and from `big-tree`, all six seats at once (their rows; 65 bytes for each place that it met).
    for size, numbers, places, met, took in ((10993913278, 12135782574, 5720682652, 426352576, 116833542144), (16501669795, 8250834877, 8250834877 / 2.12, 238e6, 78309269504)):
        assert took < 1e9 * after.most_gb(size, numbers, places) - 65 * places / 40 + 65 * met < 1.25 * took
    gb = {x["gb"] for x in cfg["steps"]}
    assert gb == {185} and 185 < float(s.TRAINER_MEMORY_GB) < 256 * 1.073741824 * 0.75        # a quarter of the machine stays free
    # Disk: the file, one answer, and 42 GB for the system and the builds, as with `five`.
    assert FILE["bytes"] + 2 * 23308017345 + 42e9 < 0.75e9 * int(s.DISK_SIZE_GB) and s.disk_needed_gb() <= int(s.DISK_SIZE_GB)
    # Time: the six fit under the cap at 1.5 times `five`'s time a round, and even at 2.0. One Spot stop at the worst moment fits at 1.3, and at 1.5 all but the small blind's last minutes.
    buys, steps = 60 * float(s.BUDGET_USD) / s.price_per_hour - int(s.BUDGET_MARGIN_MINUTES), cfg["steps"]
    once, longer_by = {k: after.START + sum(x[k] for x in steps) + 3 for k in ("expects", "minutes")}, 23308017345 / 12135782574
    assert abs(s.price_per_hour - after.HOUR) < 0.01 and once["expects"] < once["minutes"] and after.START + after.FIVE * longer_by * 2.0 + 6 * after.EACH + 3 <= buys
    lost = {k: after.START + max(x[k] for x in steps) for k in ("expects", "minutes")}
    assert once["expects"] + lost["expects"] <= buys and once["minutes"] + lost["minutes"] <= buys + 2
    # One limit for every seat, and the cap guards the money. No seat comes to it at 2.0 times, also if the small blind takes 1.99 times the average, the most of phase 8's files.
    assert {x["limit"] for x in steps} == {100} and all(x["expects"] < x["minutes"] < 100 for x in steps) and after.FIVE * longer_by * 2.0 * 1.99 / 6 + after.EACH <= 100


def test_the_seats_shares_of_the_time_lie_between_the_small_tree_and_the_full_size_files(after):
    """Phase 8 trained BR6 for ten minutes in each seat of its files, so a seat's rounds say what a round costs there (30 rows, 64 threads). The lab's small tree has the other end."""
    small, full = (0.72, 1.31, 1.38, 0.92, 0.87, 0.80), []
    for file, seed in (("16M", 1), ("16M", 2), ("256M", 1), ("256M", 2), ("1024M", 1), ("1024M", 2)):
        its = []
        for k in range(6):
            at = os.path.join(kit.RUNS, "phase8", "results", "gate1", f"gate-g3-{file}-t{seed}-seat{k}.json")
            if os.path.exists(at):
                with open(at, encoding="utf-8") as f:
                    its.append(json.load(f)["respond"])
        if len(its) == 6:
            each = [x["train_seconds"] / x["iterations"] for x in its]
            full.append([6 * x / sum(each) for x in each])
    assert len(full) == 5 and abs(sum(after.SHARE) - 6) < 1e-9
    for k, share in enumerate(after.SHARE):
        ends = [small[k], *(x[k] for x in full)]
        assert min(ends) - 0.005 <= share <= max(ends) + 0.005
    assert max(x[1] for x in full) < 1.99


def test_the_page_gives_no_answer_before_all_six_seats(after, job, tmp_path):
    P = job[0]

    def play(k, won, minutes=30.0, **more):
        (tmp_path / f"after-br6-{k}.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 60 * minutes}))
        x = {"seat": k, "strategy": "/x/" + FILE["file"], "seed": after.exams.two_councils()["seeds"]["attack"], "iterations": 2377577118, "linear": [79252571, 1188788565],
             "train_seconds": 60 * minutes, "prepare_seconds": 0.0, "value": {"bb_per_100": won, "std_err": 0.6, "hands": more.pop("hands", 4000000)}, **more}
        (tmp_path / f"after-br6-{k}--answer.jsonl").write_text(json.dumps(x))
        return P.result(str(tmp_path))
    first = play(2, -30.0, 90.0)
    assert "NO ANSWER YET: BR6 hasn't played the small blind, first to act, second, third, the button" in first and "1 of 6 seats took 90 minutes, 1." in first and "hole:" not in first.lower().replace("no answer", "")
    for k, won in ((1, -14.0), (3, 11.0), (4, 15.0), (5, 20.0)):
        assert "hasn't played" in play(k, won) and "No hole" not in P.result(str(tmp_path))
    for won, word in ((6 * 6.18 - 2, "No hole"), (6 * 6.19 - 2, "A HOLE"), (-20.0, "DON'T BELIEVE IT YET: BR6 loses to the file")):      # the other five add up to 2
        page = play(0, won)
        assert word in page and ("BR6 loses" in page) == (won < 0) and "+5.55 ± 0.54 from `five`" in page and "± 0.24" in page and "NO ANSWER" not in page and page.count("The mean of the six seats") == 1
    # The warning stands in the line of the word itself.
    line, = [x for x in page.splitlines() if "No hole" in x]
    assert "DON'T BELIEVE IT" in line
    # A seat that played anything else than steps.json asks gives no word at all.
    for wrong in ({"seed": 8}, {"iterations": 2377577117}, {"strategy": "/x/long-tree-817750000.bps"}, {"hands": 100000}, {"linear": [79252571, 1109536000]}, {"seat": 1}):
        page = play(0, 1.0, **{k: v for k, v in wrong.items() if k != "seat"}) if "seat" not in wrong else None
        if page is None:
            (tmp_path / "after-br6-0--answer.jsonl").write_text((tmp_path / "after-br6-1--answer.jsonl").read_text())
            page = P.result(str(tmp_path))
        assert page.count("ITS RESULTS COULDN'T BE READ") == 6 and "o hole" not in page and "A HOLE" not in page
    assert "**No hole" in play(0, 1.0)


def test_a_later_run_with_the_missing_seats_is_read_together_with_the_first(after, job, tmp_path):
    """The reader's own case: two seats alone said `No hole`, and all six together are a hole."""
    P, wins = job[0], {0: 29.0, 1: 0.0, 2: 9.0, 3: 12.0, 4: 10.0, 5: 12.0}       # the mean of 1 and 2 is under the bar, that of all six is over it
    with open(tmp_path / "holes" / "steps.json", encoding="utf-8") as f:
        whole = json.load(f)

    def seat(k, won):
        (tmp_path / f"after-br6-{k}.json").write_text(json.dumps({"state": "done", "tries": 1, "seconds": 1800}))
        x = {"seat": k, "strategy": "/x/" + FILE["file"], "seed": after.exams.two_councils()["seeds"]["attack"], "iterations": 2377577118, "linear": [79252571, 1188788565],
             "train_seconds": 1800.0, "prepare_seconds": 0.0, "value": {"bb_per_100": won, "std_err": 0.6, "hands": 4000000}}
        (tmp_path / f"after-br6-{k}--answer.jsonl").write_text(json.dumps(x))
    for later in ([s for s in whole["steps"] if s["name"] in ("br6-1", "br6-2")], [{**s, "on": s["on"] if s["name"] in ("br6-1", "br6-2") else "no"} for s in whole["steps"]]):
        (tmp_path / "holes" / "steps.json").write_text(json.dumps({**whole, "steps": later}))
        for x in tmp_path.glob("after-br6-*"):
            x.unlink()
        for k in (1, 2):
            seat(k, wins[k])
        page = P.result(str(tmp_path))
        assert "NO ANSWER YET: BR6 hasn't played the button, first to act, second, third.**" in page and "first run have to lie in this folder" in page and "No hole" not in page and "2 of 2 seats" in page
        for k in (0, 3, 4, 5):
            seat(k, wins[k])
        page = P.result(str(tmp_path))
        assert "A HOLE: BR6 wins +10.82 more" in page and "From an earlier run: the button +29.00, first to act +12.00" in page and page.count("The mean of the six seats") == 1


def test_no_check_for_holes_without_a_passed_exam_or_for_another_file(after, tmp_path):
    with pytest.raises(SystemExit, match="after a passed exam"):
        after.holes(str(tmp_path), " ")
    for wrong in ({"sha256": "cd" * 32}, {"bytes": "15965430001"}, {"name": "other"}, {"file": "long-tree-817750000.bps"}):
        (tmp_path / "new_file.json").write_text(json.dumps({**PAGE, **wrong}))
        with pytest.raises(SystemExit, match="isn't the file"):
            after.holes(str(tmp_path), "a page")
    assert not os.path.exists(after.HOLES)

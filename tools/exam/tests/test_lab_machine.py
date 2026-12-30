"""The general lab job (docs/research/runs/lab_machine/): what a plan becomes, its limits, what `ready` refuses, and a small one played here. The job itself: test_steps.py."""
import datetime
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import tarfile

import pytest

from tools.cloud import control
from tools.exam import job as J

HERE = os.path.join(J.ROOT, "docs", "research", "runs", "lab_machine")
TOY = os.path.join(HERE, "dry_run", "toy")


@pytest.fixture
def lab(tmp_path, monkeypatch):
    """lab.py with a folder of the owner's that names nobody, and a plan that a test may change."""
    spec = importlib.util.spec_from_file_location("lab_under_test", os.path.join(HERE, "lab.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    shutil.copy(os.path.join(TOY, "plan.json"), tmp_path / "plan.json")
    m.tmp, m.conf = tmp_path, str(tmp_path / "conf")
    os.makedirs(m.conf)
    monkeypatch.setenv("HOME", str(tmp_path / "home"))
    (tmp_path / "home" / "abstraction" / "k200").mkdir(parents=True)
    with open(os.path.join(m.conf, m.P.OLD), "w") as f:
        f.write("PROJECT=somebodys-project\nBUCKET=somebodys-bucket\nSERVICE_ACCOUNT=somebody@example.com\n")
    own = {"big-tree-small": {"run": "after-2", "file": "after-big-tree-small.bps", "bytes": 988522300, "sha256": "a" * 64, "cards": "k200"}}

    def change(**more):
        p = json.loads((tmp_path / "plan.json").read_text())
        p.update(more)
        (tmp_path / "plan.json").write_text(json.dumps({k: v for k, v in p.items() if v is not None}))
    m.change = change
    change(**{"its own files": own})
    m.job(str(tmp_path))
    monkeypatch.setattr(m.P, "sources", lambda conf: "sources match: commit abc1234. On: all")      # its own tests: test_after_job.py
    return m


def edit(lab, old, new):
    at = os.path.join(lab.conf, lab.P.SETTINGS)
    text = open(at).read()
    assert text.count(old) == 1, old
    open(at, "w").write(text.replace(old, new))


def test_a_plan_becomes_a_launch(lab):
    assert lab.settings(lab.conf).startswith("ready: build, rows, fails, slow, read")
    said = lab.ready(lab.conf)
    assert said.startswith("sources match") and said.endswith("Cap $1.00, 0.7 hours at $1.51")
    s = lab.cloud.load(os.path.join(lab.conf, lab.P.SETTINGS), environ={}, require_file=True)
    assert not s.problems() and s.values["RUN_NAME"] == "lab-toy" and s.values["BUDGET_USD"] == 1.0 and s.values["DELETE_WHEN_FINISHED"] and s.values["TERMINATION_ACTION"] == "DELETE"
    assert s.reuse_artifacts == [{"run": "after-2", "pattern": "after-big-tree-small.bps"}] and os.path.isfile(s.python_requirements())
    cfg = json.load(open(os.path.join(lab.conf, lab.P.CONFIG)))
    # Every script lies in the bundle where the config looks for it, and every program of the job goes along.
    there = {name: at for name, at in control.trainer_file_list(s)}
    folder = cfg["repo"]["dir"][len("/opt/pscloud/bundle/"):]
    assert set(cfg["repo"]["files"]) == {"docs/research/runs/lab_machine/dry_run/toy/toy.sh", "docs/research/runs/lab_machine/dry_run/toy/read.py"}
    assert all(lab.MC.sha256_of(there[f"{folder}/{f}"]) == sha for f, sha in cfg["repo"]["files"].items())
    assert {"python/" + x for x in cfg["python"]} <= {name for name, _ in control.python_file_list(s)}
    steps = cfg["steps"]
    assert [x["stops"] for x in steps] == [True, True, False, False, False] and [x["each machine"] for x in steps] == [True, False, False, False, False]
    assert lab.settings(lab.conf).endswith("already exists: stop")


def test_the_limits_of_the_owner(lab):
    assert "One hour costs $1.51 in all" in lab.price() and "NOT ALLOWED" not in lab.price()
    for cap, why in ((5.01, "$5.00 is the most"), (4.90, "3 are the most"), (0.60, "the cap leaves"), (0, "the most")):
        lab.change(cap=cap)
        assert "NOT ALLOWED" in lab.price() and why in lab.price(), cap
        with pytest.raises(SystemExit, match="NOT ALLOWED"):
            lab.settings(lab.conf)
    assert not os.path.exists(os.path.join(lab.conf, lab.P.SETTINGS))
    lab.change(cap=4.50)
    assert "NOT ALLOWED" not in lab.price()


@pytest.mark.parametrize("kind, spot, gb", [("c4a-highcpu-8", 0.180736, 13), ("c4a-standard-8", 0.214272, 28), ("c4a-highmem-8", 0.28135, 56)])
def test_a_plan_may_name_a_small_machine(lab, kind, spot, gb):
    lab.change(machine=kind, cap=0.50)
    assert f"in all, on {kind}" in lab.price() and "NOT ALLOWED" not in lab.price() and f"must show `{kind}`, Spot" in lab.commands()
    lab.settings(lab.conf)
    s = lab.cloud.load(os.path.join(lab.conf, lab.P.SETTINGS), environ={}, require_file=True)
    assert not s.problems() and (s.values["MACHINE_TYPE"], s.values["SPOT_PRICE_PER_HOUR"], s.values["TRAINER_MEMORY_GB"], s.vcpus()) == (kind, spot, gb, 8) and gb < s.machine_memory_gb()
    assert lab.ready(lab.conf).startswith("sources match")
    edit(lab, f"MACHINE_TYPE={kind}", "MACHINE_TYPE=c4a-highcpu-64")
    with pytest.raises(SystemExit, match="MACHINE_TYPE"):
        lab.ready(lab.conf)
    # The same dollars buy more hours of a small machine, so the hours are the limit there.
    lab.change(cap=4.0)
    assert "3 are the most" in lab.price()


def test_a_plan_may_name_its_own_hours_and_never_more_dollars(lab):
    lab.change(**{"cap": 4.9, "most hours": 4})
    assert "NOT ALLOWED" not in lab.price()
    lab.change(cap=5.01)
    assert "NOT ALLOWED: the cap is $5.01, and $5.00 is the most" in lab.price()
    lab.change(**{"cap": 4.9, "most hours": 3.1})
    assert "3.1 are the most" in lab.price()
    for bad in (0, 25, "4"):
        lab.change(**{"most hours": bad})
        with pytest.raises(SystemExit, match="most hours is a number up to 24"):
            lab.plan()
    lab.change(**{"most hours": None, "machine": "c4a-highcpu-72"})
    with pytest.raises(SystemExit, match="the machine is one of c4a-highcpu-64, "):
        lab.plan()


YES = {"dollars": 10.0, "until": "2026-12-29T00:00:00Z", "said": "his words, and where they stand"}
OPENLY = {"seeds": [1316736, 1316737], "why": "it is the exam"}


def test_only_an_exam_with_the_owners_yes_costs_more_and_only_until_it_ends(lab, monkeypatch):
    at = lambda day, hour: monkeypatch.setattr(lab, "now", lambda: datetime.datetime(2026, 12, day, hour, tzinfo=datetime.timezone.utc))
    at(28, 15)
    lab.change(**{"cap": 10.0, "most hours": 7, "the owner's yes": YES, "may name judging seeds": OPENLY})
    assert "NOT ALLOWED" not in lab.price()
    lab.settings(lab.conf)
    assert lab.ready(lab.conf).startswith("sources match")
    at(29, 0)       # the same settings, one minute too late
    with pytest.raises(SystemExit, match="NOT READY, don't launch: the cap is .10.00, and .5.00 is the most. The owner's yes ended at 2026-12-29T00:00:00Z"):
        lab.ready(lab.conf)
    at(28, 15)
    for more, most in (({"cap": 10.01}, "$10.00"), ({"cap": 10.01, "the owner's yes": {**YES, "dollars": 50.0}}, "$10.00"), ({"cap": 8.01, "the owner's yes": {**YES, "dollars": 8.0}}, "$8.00")):
        lab.change(**more)
        assert f"{most} is the most" in lab.price()
    lab.change(**{"cap": 5.01, "the owner's yes": None})
    assert "$5.00 is the most" in lab.price()
    for wrong in ({"the owner's yes": YES, "may name judging seeds": None}, {"the owner's yes": {**YES, "said": " "}, "may name judging seeds": OPENLY}, {"the owner's yes": {"dollars": 10.0}, "may name judging seeds": OPENLY}):
        lab.change(**wrong)
        with pytest.raises(SystemExit, match="the owner's yes has dollars, until and said"):
            lab.plan()


def test_judging_seeds_only_where_the_plan_names_them_and_sealed_ones_never(lab, monkeypatch, tmp_path):
    at = tmp_path / "repo"
    at.mkdir()
    monkeypatch.setattr(lab, "ROOT", str(at))
    names = lambda text, f="settings.json": ((at / f).write_text(text), lab.change(script="play.sh", brings=[f]))
    (at / "play.sh").write_text("echo\n")
    names('{"players": [1316736, 1316737]}')
    with pytest.raises(SystemExit, match="settings.json names 1316736, 1316737: judging or sealed, and never for a lab job but an exam's own"):
        lab.scripts(lab.plan())
    lab.change(**{"may name judging seeds": OPENLY})
    assert set(lab.scripts(lab.plan())) == {"play.sh", "settings.json"}
    names('{"players": [1316736, 1,316,738]}')
    with pytest.raises(SystemExit, match="names 1316738: judging"):
        lab.scripts(lab.plan())
    names('{"people": 1317861}')
    with pytest.raises(SystemExit, match="names 1317861: judging or sealed, and never for a lab job$"):
        lab.scripts(lab.plan())
    for bad in ({"seeds": [], "why": "x"}, {"seeds": [1317861], "why": "x"}, {"seeds": [1316736], "why": ""}, {"seeds": [1316736]}):
        lab.change(**{"may name judging seeds": bad})
        with pytest.raises(SystemExit, match="one by one, and why"):
            lab.plan()


def test_a_step_that_goes_on_may_start_with_fewer_minutes_and_a_script_is_told_its_commit(lab):
    p = json.loads((lab.tmp / "plan.json").read_text())
    p["steps"][1]["starts with"] = 1
    lab.change(steps=p["steps"], env={**p.get("env", {}), "MADE_FROM": "{made from}"})
    steps = lab.load("steps.json")["steps"]
    assert (steps[1]["minutes"], steps[1]["expects"], steps[0]["minutes"]) == (1, p["steps"][1]["expects"], p["steps"][0]["expects"])
    commit, engine = steps[1]["runs"][0]["env"]["MADE_FROM"].split()
    assert [commit, engine] == subprocess.run(["git", "rev-parse", "HEAD", "HEAD:engine"], cwd=J.ROOT, capture_output=True, text=True).stdout.split()


@pytest.mark.parametrize("old, new, why", [
    ("BUDGET_USD=1.00", "BUDGET_USD=4.00", "BUDGET_USD"), ("MACHINE_TYPE=c4a-highcpu-64", "MACHINE_TYPE=c4a-highcpu-72", "MACHINE_TYPE"), ("DELETE_WHEN_FINISHED=true", "DELETE_WHEN_FINISHED=false", "DELETE_WHEN_FINISHED"),
    ("PROVISIONING=SPOT", "PROVISIONING=STANDARD", "PROVISIONING"), ("\nSPOT_PRICE_PER_HOUR=1.445888", "\nSPOT_PRICE_PER_HOUR=0.1", "less than half"), ("\nSPOT_PRICE_PER_HOUR=1.445888", "\nSPOT_PRICE_PER_HOUR=2.40", "the cap leaves")])
def test_settings_that_somebody_changed_are_not_ready(lab, old, new, why):
    lab.change(cap=0.80)
    lab.settings(lab.conf)
    edit(lab, old if old != "BUDGET_USD=1.00" else "BUDGET_USD=0.80", new)
    with pytest.raises(SystemExit, match="NOT READY, don't launch: .*" + why):
        lab.ready(lab.conf)


def test_todays_spot_price_may_be_typed_in(lab):
    lab.settings(lab.conf)
    edit(lab, "\nSPOT_PRICE_PER_HOUR=1.445888", "\nSPOT_PRICE_PER_HOUR=1.60")
    assert lab.ready(lab.conf).endswith("0.6 hours at $1.67")


def test_scripts_that_changed_since_are_not_ready(lab, monkeypatch):
    lab.settings(lab.conf)
    at = os.path.join(lab.conf, "lab-toy-repo", "docs/research/runs/lab_machine/dry_run/toy/toy.sh")
    text = open(at).read()
    open(at, "w").write(text + "\n")
    with pytest.raises(SystemExit, match="toy.sh beside the settings is another one"):
        lab.ready(lab.conf)
    open(at, "w").write(text)
    lab.ready(lab.conf)
    monkeypatch.setattr(lab.P, "sources", lambda conf: "SOURCES DIFFER: stop")
    with pytest.raises(SystemExit, match="SOURCES DIFFER"):
        lab.ready(lab.conf)


def test_a_plan_with_a_wrong_word_is_refused(lab):
    lab.change(kep=["x"])
    with pytest.raises(SystemExit, match="kep isn't known"):
        lab.plan()
    lab.change(kep=None, steps=[{"name": "a", "about": "a", "run": "x", "expects": 1, "limit": 1}])
    with pytest.raises(SystemExit, match="if it fails"):
        lab.plan()
    lab.change(steps=[{"name": "a", "about": "a", "run": "x", "expects": 1, "limit": 1, "if it fails": "goes on"}], script="docs/nothing.sh")
    with pytest.raises(SystemExit, match="nothing.sh isn't in the repo"):
        lab.price() and lab.load("steps.json")


def test_a_step_waits_only_for_its_own_files(lab, tmp_path):
    steps = lab.plan()["steps"]
    steps[0]["files"], steps[1]["files"] = [], ["big-tree-small"]
    for x in ("river.abs", "file.bps"):
        (tmp_path / x).write_text(x)
    lab.change(files=["big-tree-small", "b"], steps=steps, here={"files": {"big-tree-small": [str(tmp_path / "file.bps"), str(tmp_path)]}, "env": {}, "slower": 1})
    lab.settings(lab.conf)
    cfg = json.load(open(os.path.join(lab.conf, lab.P.CONFIG)))
    assert [s["needs"] for s in cfg["steps"][:3]] == [[], ["big-tree-small"], ["big-tree-small", "b"]] and cfg["fetched"] == ["b"] and cfg["agents"]["b"] == "plcp:{b}"
    assert all("b" not in s["needs"] for s in lab.small_config()["steps"])        # the outside bot stays away from a small run
    steps[2]["files"] = ["r4"]
    lab.change(steps=steps)
    with pytest.raises(SystemExit, match="a step needs r4, and files doesn't name it"):
        lab.plan()


@pytest.mark.parametrize("seed", ["1316716", "1,316,801", "1_317_861"])
def test_a_script_that_names_a_judging_or_sealed_seed_never_goes(lab, tmp_path, monkeypatch, seed):
    (tmp_path / "play.sh").write_text(f"play --seed {seed}\n")
    monkeypatch.setattr(lab, "ROOT", str(tmp_path))
    with pytest.raises(SystemExit, match="judging or sealed"):
        lab.scripts({"script": "play.sh", "steps": []})
    (tmp_path / "play.sh").write_text("play --seed 1316627\n")
    assert list(lab.scripts({"script": "play.sh", "steps": []})) == ["play.sh"]


def test_a_file_without_a_digest_waits_for_it(lab, tmp_path, monkeypatch):
    page = {"files": {"small": {"run": "after-2", "file": "small.bps", "bytes": 5, "sha256": "", "cards": "k200"}}}
    monkeypatch.setattr(lab, "HERE", str(tmp_path))
    (tmp_path / "files.json").write_text(json.dumps(page))
    lab.change(files=["small"])
    with pytest.raises(SystemExit, match="small has no sha256 yet: digest small"):
        lab.settings(lab.conf)
    (tmp_path / "copy").write_text("other size")
    with pytest.raises(SystemExit, match="Nothing is written"):
        lab.digest("small", str(tmp_path / "copy"))
    assert json.loads((tmp_path / "files.json").read_text()) == page
    (tmp_path / "copy").write_text("small")
    assert "written" in lab.digest("small", str(tmp_path / "copy"))
    assert lab.settings(lab.conf).startswith("ready")
    (tmp_path / "copy").write_text("smell")
    with pytest.raises(SystemExit, match="another sha256"):
        lab.digest("small", str(tmp_path / "copy"))


def test_a_file_of_the_plan_goes_beside_its_run_once(lab, tmp_path, monkeypatch):
    """With a gcloud of our own, whose bucket is a folder."""
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "gcloud").write_text('#!/bin/bash\nset -e\nto="$FAKE/${@: -1}"; to=${to//gs:\\/\\//}\ncase "$2" in ls) [ -f "$to" ];; cp) mkdir -p "$(dirname "$to")"; cp "${@: -2:1}" "$to";; esac\n')
    (tmp_path / "bin" / "gcloud").chmod(0o755)
    monkeypatch.setenv("PATH", f"{tmp_path / 'bin'}:{os.environ['PATH']}")
    monkeypatch.setenv("FAKE", str(tmp_path / "bucket"))
    lab.change(**{"its own files": {"mend": {"run": "one-tree-1", "file": "big.patch", "bytes": 5, "sha256": hashlib.sha256(b"small").hexdigest(), "cards": "k200"}}})
    (tmp_path / "copy").write_text("smell")
    with pytest.raises(SystemExit, match="isn't the plan's mend. Nothing is sent"):
        lab.put("mend", str(tmp_path / "copy"), lab.conf)
    assert not (tmp_path / "bucket").exists()
    (tmp_path / "copy").write_text("small")
    said = lab.put("mend", str(tmp_path / "copy"), lab.conf)
    assert said == "big.patch: 5 bytes lie beside the files of one-tree-1"
    assert (tmp_path / "bucket" / "somebodys-bucket" / "runs" / "one-tree-1" / "artifacts" / "big.patch").read_text() == "small"
    with pytest.raises(SystemExit, match="there already"):
        lab.put("mend", str(tmp_path / "copy"), lab.conf)


def test_the_page_of_files_is_whole():
    page = json.load(open(os.path.join(HERE, "files.json")))["files"]
    assert all(set(x) == {"about", "run", "file", "bytes", "sha256", "cards"} and re.fullmatch("([0-9a-f]{64})?", x["sha256"]) and x["cards"] in ("k200", "second") for x in page.values())


def test_a_small_one_here(lab, tmp_path):
    for x in ("river.abs", "file.bps"):
        (tmp_path / x).write_text(x)
    lab.change(here={"files": {"big-tree-small": [str(tmp_path / "file.bps"), str(tmp_path)]}, "env": {}, "slower": 10})
    page = lab.try_here(str(tmp_path / "try"), "fails", "read")
    assert "## fails: **FAILED**" in page and "this is why" in page and "## read: done" in page and "0 rows, the sum of their numbers is 0" in page and "It ended with" not in page
    assert lab.try_here(str(tmp_path / "try"), "read").count("done") == 1       # again, with other steps: what is there stays
    assert lab.rows(str(tmp_path / "try" / "run"), str(tmp_path / "rows")).startswith("3 files") and (tmp_path / "rows" / "rows" / "of-fails.csv").read_text() == "1\n"


def test_the_commands_of_a_job(lab):
    lab.job(TOY)
    text = lab.commands()
    assert "docs/research/runs/lab_machine/dry_run/toy" in text and "cloud-lab-toy.env" in text and "JOB" not in text and "NAME" not in text
    blocks = re.findall(r"```bash\n(.*?)```", text, re.S)
    assert blocks and all(x.startswith("cd ~/pokerscribe && ") and x.count("\n") == 1 for x in blocks)
    launch = [x for x in blocks if re.search(r"\blaunch\b(?! --dry-run)", x)]
    assert len(launch) == 1 and launch[0].index("lab.py --job docs/research/runs/lab_machine/dry_run/toy ready && ") < launch[0].index(" launch")
    assert {m for x in blocks for m in re.findall(r"lab\.py --job \S+ (\w+)", x)} <= {"price", "settings", "ready", "files", "result", "rows", "digest", "put"}


def test_the_first_example_is_within_the_limits_and_waits_for_its_file(lab):
    lab.job(os.path.join(HERE, "two_files"))
    assert "NOT ALLOWED" not in lab.price()
    p = lab.plan()
    if os.path.exists(os.path.join(J.ROOT, p["script"])):
        assert p["script"] in lab.load("steps.json")["repo"]["files"]
        with open(os.path.join(J.ROOT, p["script"]), encoding="utf-8") as f:
            text = f.read()
        assert all(w == "read" or re.search(rf"^{w}\(\)", text, re.M) for s in p["steps"] for w in s["run"].split())       # the script still knows every step
        with pytest.raises(SystemExit, match="td-full has no sha256 yet"):      # the training isn't bought
            lab.settings(lab.conf)
    else:
        with pytest.raises(SystemExit, match="two_files.sh isn't in the repo"):
            lab.load("steps.json")


def test_a_folder_may_hold_a_second_plan(lab, tmp_path):
    p = json.loads((tmp_path / "plan.json").read_text())
    (tmp_path / "other.json").write_text(json.dumps({**p, "name": "lab-other", "cap": 0.9}))
    lab.job(str(tmp_path / "other.json"))
    assert lab.plan()["name"] == "lab-other" and "cap $0.90" in lab.price() and "/other.json price" in lab.commands() and "cloud-lab-other.env" in lab.commands()
    lab.job(str(tmp_path))
    assert lab.plan()["name"] == "lab-toy"


@pytest.mark.parametrize("name", ["plan.json", "attackers.json"])
def test_the_jobs_for_search_are_within_the_limits(lab, name):
    lab.job(os.path.join(HERE, "search", name))
    assert lab.settings(lab.conf).startswith("ready: build, ")      # the machine's own check of the steps takes it
    p = lab.plan()
    assert "NOT ALLOWED" not in lab.price() and p["env"]["SEARCH"].startswith("over:streets=flop+turn+river&") and set(p["here"]["files"]) <= set(p["files"]) and "big-tree-small" in p["here"]["files"]


def test_free_machines_share_a_plan_and_play_each_number_once(tmp_path):
    """free.sh with a made-up counting program: three machines, one of them started twice, and then every table number of the plan is there once."""
    folder, home = os.path.join(HERE, "search"), tmp_path / "home"
    fake = tmp_path / "forks"
    fake.write_text("""#!/bin/bash
echo x >> "$CALLS"
while [ $# -gt 0 ]; do case $1 in --table) table=$2 ;; --first) first=$2 ;; --count) count=$2 ;; --hands) hands=$2 ;; --arms) arms=$2 ;; esac; shift; done
for ((n = first; n < first + count; n++)); do echo "$table $n $hands $arms"; done
""")
    fake.chmod(0o755)
    (home / "k200").mkdir(parents=True)
    (home / "k200" / "flop.abs").write_text("x")
    (home / "file").write_text("the bot")
    env = {**os.environ, "BIG_FILE": str(home / "file"), "BIG_CARDS": str(home / "k200"), "BIG_SHA": hashlib.sha256(b"the bot").hexdigest()[:8], "FORKS": str(fake), "L": str(tmp_path / "L"),
           "TO": str(tmp_path / "to"), "CALLS": str(tmp_path / "calls")}
    calls = []
    for share in ("1/3", "2/3", "3/3", "2/3"):
        subprocess.run(["bash", os.path.join(folder, "free.sh")], env={**env, "SHARE": share}, check=True, capture_output=True)
        calls.append(len((tmp_path / "calls").read_text().split()))
    assert calls[0] < calls[1] < calls[2] == calls[3]        # the second time nothing is played again
    p = json.load(open(os.path.join(folder, "attackers.json")))
    rows = []
    for pack in sorted((tmp_path / "to").iterdir()):
        with tarfile.open(pack) as t:
            rows += [line.split() for m in t if m.name.endswith(".jsonl") for line in t.extractfile(m).read().decode().splitlines()]
    assert {r[2] for r in rows} == {p["env"]["HANDS"]} and all(r[3].startswith(p["env"]["SEARCH"] + "@blueprint:") for r in rows)
    for table, most in (("fcpa6", 10240), ("wide-t", 8192)):
        assert sorted(int(r[1]) for r in rows if r[0] == table) == list(range(most))
    wrong = subprocess.run(["bash", os.path.join(folder, "free.sh")], env={**env, "SHARE": "1/3", "BIG_SHA": "00000000"}, capture_output=True, text=True)
    assert wrong.returncode and "isn't big-tree's small file" in wrong.stdout

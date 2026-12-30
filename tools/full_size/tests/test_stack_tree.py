"""The kit that trains `five`'s tree at 50 and at 200 big blinds: what differs from `five`'s own training
and nothing else, that time, cap and disk fit together, the whole run and its stops on a stand-in program."""
import importlib.util
import json
import os

import pytest

from tools.big_tree.tests import test_big_tree as T
from tools.cloud import settings as cloud
from tools.full_size import job as J
from tools.full_size import kit as K
from tools.full_size import one_tree as O
from tools.full_size import stack_job as S
from tools.full_size import stack_tree as MC
from tools.full_size.tests import test_weak_seats as TW

FOLDER = os.path.join(K.RUNS, "stack_sizes", "training")
STACKS = sorted(MC.AT)


def example(stack):
    return cloud.load(os.path.join(FOLDER, f"cloud-stack-{stack}-1.env.example"), environ={}, require_file=True)


class Machine(TW.Machine):
    module, python = "tools.full_size.stack_job", staticmethod(S.python_sources)
    stack = 50

    def plan(self):
        return {**MC.plan(self.stack), "attack": {}}         # the machine that this one comes from makes its attack smaller

    def __init__(self, tmp):
        super().__init__(tmp)
        self.cfg.pop("attack")
        self.cfg["chair"]["sessions"] = self.cfg["weak"]["sessions"] = 100
        os.remove(self.engine)
        os.symlink(os.path.join(os.path.dirname(os.path.abspath(__file__)), "fake_stack.py"), self.engine)

    def run(self, **kw):
        return super().run(**{"FAKE_PLACES": MC.places(self.stack), **kw})


class Deep(Machine):
    stack = 200


@pytest.fixture(params=[Machine, Deep], ids=["50", "200"])
def machine(request, tmp_path):
    return request.param(str(tmp_path))


# --- the plan ----------------------------------------------------------------------------------

@pytest.mark.parametrize("stack", STACKS)
def test_the_committed_config_is_the_plan_and_the_job_takes_it(stack):
    with open(os.path.join(FOLDER, f"stack-{stack}.json")) as f:
        assert json.load(f) == MC.plan(stack)
    cfg = MC.launch(stack)
    assert MC.same_plan(cfg, MC.plan(stack)) and "tools/full_size/stack_job.py" in cfg["sources"]["python"]


@pytest.mark.parametrize("stack", STACKS)
def test_the_tree_the_cards_and_the_sharing_are_fives(stack):
    new, old = MC.plan(stack), O.plan({"form": "five", "reading": ""})
    a, b = new["training"]["trainer"], old["training"]["trainer"]
    x, y = a["spec"].pop("training"), b["spec"].pop("training")
    assert (a["spec"].pop("stack_bb"), b["spec"].pop("stack_bb")) == (stack, 100) and a["spec"] == b["spec"] and a["spec"]["share"] == "spr13"
    assert new["tables"] == old["tables"] and new["read"] == old["read"] and new["files"]["R4"] == old["files"]["R4"]
    # The discounts take the same share of the training, in the same number of steps.
    at, five = new["training"]["at"], old["training"]["at"]
    assert x["linear"][1] / at[-1] == pytest.approx(y["linear"][1] / five[-1], rel=0.01) and x["linear"][1] / x["linear"][0] == y["linear"][1] / y["linear"][0]
    assert {k: v for k, v in x.items() if k not in ("seed", "linear", "compact_scale", "regret_floor")} == {
        k: v for k, v in y.items() if k not in ("seed", "linear", "compact_scale", "regret_floor")}
    assert -2 ** 31 / x["compact_scale"] < x["regret_floor"]        # the numbers reach the floor


def test_the_count_of_places_gives_fives_own_at_100():
    assert MC.places(100) == O.places("five") == 5496955745
    assert (MC.places(50), MC.places(150), MC.places(200)) == (1784165459, 9688584067, 13865702671)


@pytest.mark.parametrize("stack", STACKS)
def test_the_seeds_are_new_and_apart(stack):
    seeds = [s for x in MC.AT.values() for s in x["seeds"]]
    assert len(set(seeds)) == len(seeds) and all(1320781 <= s <= 1320788 for s in seeds)
    assert MC.WEAK["seed"] in S.S.TUNING and MC.CHAIR["seed"] in S.S.TUNING


@pytest.mark.parametrize("stack", STACKS)
def test_time_cap_and_disk_fit_together(stack):
    s, t, e = example(stack), MC.plan(stack)["training"], MC.env(stack)
    said = {k: ",".join(v) if isinstance(v, (list, tuple)) else v for k, v in s.values.items()}
    assert all(said[k] == e[k] for k in ("RUN_NAME", "ARTIFACT_PATTERNS", "REUSE_ARTIFACTS", "TRAINER_PYTHON_MODULE", "MACHINE_TYPE"))
    assert all(float(s.values[k]) == float(v) for k, v in e.items() if v.replace(".", "").isdigit())
    assert not any(s.values.get(k) for k in ("PROJECT", "BUCKET", "SERVICE_ACCOUNT"))
    minutes = 60 * MC.cap(stack) / s.price_per_hour
    assert t["end_by"] <= minutes - float(s.values["BUDGET_MARGIN_MINUTES"]) - J.AFTER / 60        # the job's own guard never has to cut it
    # At the slowest speed that goes on, the last file still has most of its rounds.
    before = 21
    assert t["slowest"] * 60 * (t["end_by"] - before) >= 0.75 * t["at"][-1]
    # The speed is read well before the first file, at the fastest that anybody expects.
    assert 1.25 * 1.24 * 157291 * t["calibration"]["after_seconds"] < t["at"][0]
    places = MC.places(stack)
    ck, file = 12 * places / 1e9, 2 * places / 1e9
    assert float(e["CHECKPOINT_GB"]) >= ck and float(e["ARTIFACTS_GB"]) >= 3 * file + 16.88
    assert 2 * ck + 3 * file + 16.88 + 30 < float(s.values["DISK_SIZE_GB"])
    assert float(e["TRAINER_MEMORY_GB"]) >= ck + 14 and float(e["TRAINER_MEMORY_GB"]) < 0.8 * O.HOLDS[e["MACHINE_TYPE"]]
    # The last saved state and the last file go up at 75 MB a second inside the time that is kept for them.
    assert (ck + file) / 0.075 <= float(s.values["FINAL_UPLOAD_SECONDS"]) <= 60 * float(s.values["BUDGET_MARGIN_MINUTES"])
    assert ck / 0.075 / 60 < t["trainer"]["every_minutes"]
    assert 1.15 * ck * 1000 / float(s.values["DISK_THROUGHPUT_MBPS"]) < 100        # a Spot stop gives 120 seconds


# --- the launch's steps --------------------------------------------------------------------------

def steps():
    spec = importlib.util.spec_from_file_location("stack_prepare", os.path.join(FOLDER, "prepare.py"))
    P = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(P)
    return P


@pytest.fixture
def conf(tmp_path):
    (tmp_path / "conf").mkdir()
    (tmp_path / "conf" / "cloud-fast64.env").write_text("PROJECT=p\nBUCKET=b\nSERVICE_ACCOUNT=a\nBUDGET_USD=99\n")
    return str(tmp_path / "conf")


def test_the_settings_need_a_yes_and_a_price_that_fits_under_the_cap(conf):
    P = steps()
    assert P.settings("1.45", "", conf).startswith("NOTHING WRITTEN") and P.settings("1.51", "a page", conf).startswith("NO LAUNCH") and os.listdir(conf) == ["cloud-fast64.env"]
    assert P.settings("1.48", "a page", conf) == "ready: `five`'s tree with 50 blinds, 408.75 million rounds, cap $4.00, from a page"
    s = cloud.load(os.path.join(conf, "cloud-stack-50-1.env"), environ={}, require_file=True)
    assert (s.values["PROJECT"], float(s.values["BUDGET_USD"]), float(s.values["SPOT_PRICE_PER_HOUR"])) == ("p", 4.0, 1.48)
    with open(s.values["TRAINER_CONFIG"]) as f:
        cfg = json.load(f)
    assert MC.same_plan(cfg, MC.plan(50)) and cfg["build"]
    # At the dearest machine that the step takes, the training's last minute, its own time after it and the machine's margin still fit under the cap.
    minutes = 60 * 4.0 / (P.DEAREST + s.price_per_hour - 1.48)
    assert cfg["training"]["end_by"] + J.AFTER / 60 + float(s.values["BUDGET_MARGIN_MINUTES"]) <= minutes
    assert "already exists" in P.settings("1.48", "a page", conf)


@pytest.mark.parametrize("chair, seen, words", [
    ("plain=0,p1=9,p2=9,p3=9", True, ["over `five`; at `formula`", "DONE. The file: stack-50-408750000.bps", "NO SMALL FORM", "`five` never practised at 50 blinds"]),
    ("plain=0,p1=9,p2=9,p3=9", False, ["TRAINED, BUT NOT DONE: stack-50-102250000.bps"]),
    ("plain=0,p1=0,p2=9,p3=9", True, ["STOPPED EARLY at p1: among five of `five` it reads", "something is broken"])])
def test_the_result_says_what_the_training_wrote(tmp_path, conf, monkeypatch, chair, seen, words):
    P, m = steps(), Machine(str(tmp_path))
    assert m.run(FAKE_CHAIR=chair).returncode == 0 and P.settings("1.45", "a page", conf).startswith("ready")
    monkeypatch.setattr(P.STEPS, "holds", lambda *a: seen)
    said = P.result(m.dir, conf)
    assert not [w for w in words if w not in said], said
    assert "big-tree" not in said and ("DONE. The" in said) == (words[0].startswith("over"))


# --- the run -----------------------------------------------------------------------------------

def test_the_whole_run(machine):
    at, kind, stack = machine.cfg["training"]["at"], machine.cfg["kind"], str(machine.stack)
    r = machine.run(FAKE_CHAIR="plain=-1,p1=9,p2=9.5,p3=10", FAKE_WEAK="plain=10,p3=5")
    assert r.returncode == 0, r.err
    s = machine.read("summary")
    assert s["points"]["at"] == at and s["complete"] and s["outcome"] == {"end": "trained", "exam": f"{kind}-{at[-1]}.bps"}
    chairs = [["strong:plain", "1316601", str(MC.AT[machine.stack]["seeds"][1]), "100", stack, f"{p},plain"] for p in J.LABELS]
    weak = [[k, "1316696", str(i), "100", stack, "p3,plain"] for i, k in enumerate(S.S.KINDS)]
    assert sorted(machine.calls("exam")) == sorted(chairs + weak)
    last = s["curve"][-1]
    assert last["chair"]["more"]["bb100"] == pytest.approx(11) and last["learned"]["more"]["bb100"] == pytest.approx(-5)
    assert not machine.calls("table-match") and not machine.calls("lbr6")


@pytest.mark.parametrize("p1, p2, end", [(1, 9, "p1"), (9, 1, "p2")])
def test_an_early_file_that_isnt_clearly_ahead_at_its_own_stack_ends_the_run(machine, p1, p2, end):
    r = machine.run(FAKE_CHAIR=f"plain=0,p1={p1},p2={p2},p3=9")
    o = machine.read("summary")["outcome"]
    assert r.returncode == 0 and o["end"] == "stopped early" and (o["at"], o["seat"]) == (end, "chair")


def test_a_program_that_doesnt_know_the_stacks_is_seen_at_the_first_file(machine):
    r = machine.run(FAKE_CHAIR="plain=0,p1=9,p2=9,p3=9", FAKE_DEAF="1")
    assert r.returncode != 0 and "was played with 100 blinds" in r.err


def test_what_fails_after_the_last_file_is_named_and_costs_nothing_else(machine):
    r = machine.run(FAKE_CHAIR="plain=0,p1=9,p2=9,p3=9", FAKE_WEAK_FAILS="amateur")
    s = machine.read("summary")
    assert r.returncode == 0 and s["complete"] and s["outcome"]["end"] == "trained"
    assert "amateur_failed" in s["curve"][-1] and "learned" in s["curve"][-1]


def test_another_tree_is_killed_at_the_first_line(machine):
    r = machine.run(FAKE_PLACES=MC.places(100))
    assert r.returncode != 0 and "the trainer's tree isn't the one that was asked for" in r.err


def test_only_the_edges_of_the_memory_may_be_missing():
    paid, dry = MC.places(50), MC.places(50, 5)
    assert J.whole_tree(65900904448, MC.places(100)) and J.whole_tree(2023751680, dry)      # what `five`'s training and this kit's dry run said
    assert J.whole_tree(12 * paid - 63e6, paid) and not J.whole_tree(12 * paid + 12, paid) and not J.whole_tree(0.98 * 12 * paid, paid)
    assert not any(J.whole_tree(12 * MC.places(x), paid) for x in (100, 150, 200)) and not J.whole_tree(12 * MC.places(100, 5), dry)


@pytest.mark.parametrize("change", [lambda c: c.update(stacks=100), lambda c: c["training"]["trainer"]["spec"].update(stack_bb=100), lambda c: c["weak"].update(seed=1316701),
                                    lambda c: c["chair"].pop("least"), lambda c: c["chair"].update(seed=1320782)])
def test_a_config_that_isnt_this_kits_is_refused(change):
    cfg = MC.launch(50)
    change(cfg)
    with pytest.raises(T.J.Refused):
        S.check_config(cfg)


@pytest.mark.parametrize("name", sorted(MC.FREE))
def test_a_free_book_is_the_one_on_the_shelfs_page(name, tmp_path):
    """Its settings are the committed ones; the recipe is `five`'s but for the depth, the players, the seed and the four cores."""
    out, x = str(tmp_path / "x.json"), MC.FREE[name]
    assert MC.main([name, out, "--cards", "K200"]) == 0
    with open(out, encoding="utf-8") as f, open(os.path.join(K.RUNS, "stack_sizes", "shelf", f"{name}.json"), encoding="utf-8") as g:
        got = json.load(f)
        assert got == json.load(g)
    spec, five = got["spec"], O.plan({"form": "five", "reading": ""})["training"]["trainer"]["spec"]
    assert (spec["players"], spec["stack_bb"], spec["abstraction"]) == (x["players"], x["stack"], "K200")
    assert {k: v for k, v in spec["training"].items() if k not in ("seed", "threads", "linear")} == {k: v for k, v in five["training"].items() if k not in ("seed", "threads", "linear")}
    first, last = spec["training"]["linear"]
    assert last == 40 * first and abs(last / got["until"] - 260 / 817.75) < 0.001 and got["strategies"]["at"][-1] < got["until"]
    if x["players"] == 6:
        assert (spec["menu"], spec["share"]) == (five["menu"], five["share"])
    else:                                                                  # nobody shares: everything fits. The menu is the one of the first book for two
        with open(os.path.join(K.RUNS, "two_players", "menus.txt"), encoding="utf-8") as f:
            wide = next(line.split("\t")[1] for line in f if line.startswith("wide\t"))
        assert "share" not in spec and spec["menu"].split() == f"spec:{wide}".split()
    assert 12 * x["places"] < 8e9                                          # half of a free machine's memory
    small = MC.free(name, "K200", small=True)
    assert small["until"] == 400000 and small["spec"]["training"]["seed"] == MC.TRY_SEED != x["seed"]
    with open(os.path.join(K.RUNS, "..", "seeds.json"), encoding="utf-8") as f:
        low, high = next(a["seeds"] for a in json.load(f)["allocations"] if a["name"] == "shelf")
    assert low <= x["seed"] <= high and low <= MC.TRY_SEED <= high


def test_a_free_book_needs_its_card_groups():
    with pytest.raises(SystemExit):
        MC.main(["six-25", "out.json"])

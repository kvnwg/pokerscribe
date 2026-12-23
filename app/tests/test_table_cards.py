"""Each table of a run has its own cards (tools/compare.py, tools/battery.py; the engineering audit
of 23 Dec 2026). Until then a hand's seed was made from the deal's number only, so every table of a
run on one seed played the same cards, and the tables were pooled as if they were independent: the
gate of 1 Dec 2026 printed an error 31% too small. --shared-cards plays a finished run again."""
import json
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")
VARIANT = {"bet_size": 0.3, "stab": 0.9, "semibluff": False, "value_bet_hu": 0.4}
# "replayed 2 times" of this command on the code before the change (commit f9d61e1), the hands
# that aren't 0: compare.py VARIANT 36 --tables stations,fish247 --seed 31 --resample 2
BEFORE = {"stations": {8: -3.375, 23: 1.375, 34: 11.162882169674177}, "fish247": {8: -23.75, 34: 1.25}}


@pytest.fixture(scope="module")
def tools():
    sys.path.insert(0, TOOLS)
    try:
        import battery
        import compare
        import shards
    finally:
        sys.path.remove(TOOLS)
    return compare, battery, shards


def seeds_dealt(compare, monkeypatch, **kw):
    """The seeds of the hands that compare.run_paired deals at two tables, deck by deck."""
    real, out = compare.sim.play_hand, {}
    for table in ("stations", "fish247"):
        got = out[table] = []

        def play(styles, button, seed, *args, **kwargs):
            got.append(seed)
            return real(styles, button, seed, *args, **kwargs)
        monkeypatch.setattr(compare.sim, "play_hand", play)
        compare.run_paired({}, {}, 12, table, 31, method="duplicate", adjust=False, **kw)
        monkeypatch.setattr(compare.sim, "play_hand", real)
    return out


def test_two_tables_on_one_seed_get_different_cards(tools, monkeypatch):
    """The cards of a hand come from its seed: six hands a deck, and no deck at both tables."""
    got = seeds_dealt(tools[0], monkeypatch)
    for seeds in got.values():
        assert len(seeds) == 12 and len(set(seeds)) == 2
    assert not set(got["stations"]) & set(got["fish247"])


def test_shared_cards_deals_the_old_seeds(tools, monkeypatch):
    got = seeds_dealt(tools[0], monkeypatch, shared_cards=True)
    assert got["stations"] == got["fish247"] == [31 * 100003 + d for d in (0, 1) for _ in range(6)]


def _compare(tmp_path, *extra):
    save = tmp_path / "save.json"
    out = subprocess.run([sys.executable, os.path.join(TOOLS, "compare.py"), json.dumps(VARIANT), "36", "--tables",
                          "stations,fish247", "--seed", "31", "--resample", "2", "--jobs", "2", "--save", str(save),
                          *extra], cwd=ROOT, capture_output=True, text=True)
    assert out.returncode == 0, out.stderr
    return json.loads(save.read_text()), str(save), out.stdout


def test_a_finished_run_replays_to_the_same_numbers_and_its_pooled_se_is_by_deck(tools, tmp_path):
    compare, battery, shards = tools
    save, path, text = _compare(tmp_path, "--shared-cards")
    for table, want in BEFORE.items():
        got = {k: x for k, x in enumerate(save["tables"][table]["resampled"]) if x}
        assert got == pytest.approx(want, abs=1e-9), table
    line = next(x for x in text.splitlines() if x.startswith("ALL"))
    assert "difference  +35.1 ± 22.0  luck-adjusted  +35.1 ± 22.0  replayed 2 times  -18.5 ± 38.1" in line

    # The tables share their cards, so the pooled SE is the one with each deck one unit.
    values = [x for t in BEFORE for x in save["tables"][t]["resampled"]]
    decks = [d for t in BEFORE for d in save["tables"][t]["decks"]]
    se = compare.summary(values, decks)[1]
    printed = re.search(r"each deck one unit across the tables, replayed 2 times ± (\d+\.\d)", text)
    assert abs(float(printed.group(1)) - se) <= 0.05 + 1e-9
    assert shards.merge_tables([path])["all_by_deck"]["replayed"]["se"] == pytest.approx(se)
    assert battery.heldout_reading(save)["pooled_by_deck"]["se"] == pytest.approx(se)
    # A save from before the option is read as one with shared cards.
    del save["args"]["shared_cards"]
    with open(path, "w") as f:
        json.dump(save, f)
    assert shards.merge_tables([path])["all_by_deck"]["replayed"]["se"] == pytest.approx(se)
    assert battery.heldout_reading(save)["pooled_by_deck"]["se"] == pytest.approx(se)


def test_a_new_run_is_not_the_old_one_and_pools_its_tables_as_independent(tools, tmp_path):
    _, battery, shards = tools
    save, path, text = _compare(tmp_path)
    assert save["args"]["shared_cards"] is False and "share their cards" not in text
    assert any({k: x for k, x in enumerate(save["tables"][t]["resampled"]) if x} != pytest.approx(BEFORE[t])
               for t in BEFORE)
    assert "all_by_deck" not in shards.merge_tables([path])
    assert "pooled_by_deck" not in battery.heldout_reading(save)


def test_the_battery_hands_the_option_on(tools, tmp_path, monkeypatch):
    battery = tools[1]
    for extra in ([], ["--shared-cards"]):
        a = battery.parser().parse_args(["b0", "--version", "v", "--variant", "{}", *extra])
        seen = []

        def run(cmd, log):
            seen.append(cmd)
            raise KeyboardInterrupt
        monkeypatch.setattr(battery, "run", run)
        with pytest.raises(KeyboardInterrupt):
            battery.heldout_slot(a, str(tmp_path), "battery-heldout")
        assert ("--shared-cards" in seen[0]) == bool(extra)


# Scripts of finished runs that run a checkout of their own commit (SP/wt..., or tools pinned by
# sha256): its compare.py deals the old cards and doesn't know the option.
OWN_CHECKOUT = ("phase8b/s1a/free_check/eval.sh", "phase8b/s1a/free_check/eval3.sh",
                "phase8b/leaf_load/run_judged.sh", "phase8b/leaf_load/run_pilot.sh",
                "s1b/b_lab/pilot_n/n_alone/pilot.sh", "s1b/b_lab/pilot_n/near_all_in/runpilot.sh",
                "s1b/b_lab/timing_pilot/pilot.sh", "s1b/b_lab/timing_pilot/pilot2.sh",
                "s1b/blueprint2/route_l/free_check/readings.sh")


def test_every_finished_runs_script_asks_for_the_old_cards():
    runs = os.path.join(ROOT, "docs", "research", "runs")
    seen, missing = 0, set()
    for folder, _, files in os.walk(runs):
        for name in files:
            path = os.path.join(folder, name)
            if not name.endswith(".sh"):
                continue
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for line in text.replace("\\\n", " ").splitlines():
                if re.search(r"(PY|python)\S* \S*/compare\.py", line) and not line.lstrip().startswith("#"):
                    seen += 1
                    if "--shared-cards" not in line:
                        missing.add(os.path.relpath(path, runs).replace(os.sep, "/"))
    assert missing == set(OWN_CHECKOUT) and seen > 30

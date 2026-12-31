"""The one list of agent names (engine/crates/arena/agents.json, tools/agents.py): every Python program reads it, and
what it says is what the programs do."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "tools"))

import agents  # noqa: E402
import battery  # noqa: E402
import simulate as sim  # noqa: E402

pe = pytest.importorskip("pokerscribe_engine")
PLAIN = {"sim:": "sim:wildcard#3", "overfold:": "overfold:0.5", "no-own-limp:": "no-own-limp:lbr-call",
         "force:": "force:limp-utg:lbr-call", "cut:": "cut:0.1:lbr-call", "over:": "over:streets=river@lbr-call",
         "ask:": "ask:on:lbr-call"}
OTHER_FILES = {"route:": "route:/no/such.bps;/no/patch.bps", "plcp:": "plcp:/no/such.plcp?tables=/no/such",
               "borrow:": "borrow:blueprint:/no/such.bps|lbr-call&when=river",
               "depth:": "depth:50+100@blueprint:/no/such.bps|blueprint:/no/other.bps",
               "shelf:": "shelf:/no/such.shelf",
               "nearer:": "nearer:blueprint:/no/such.bps|blueprint:/no/other.bps",
               "both:": "both:council:/no/such.bps?salt=1|over:streets=river@blueprint:/no/such.bps",
               "yardstick:": "yardstick:many=9/9/9@blueprint:/no/such.bps",
                "patched:": "patched:blueprint:/no/such.bps|/no/such.patch",
                "quick:": "quick:/no/such.bin?groups=/no/such"}
FILE = {"blueprint:", "search:", "pfsearch:", "search6:", "council:", "think:"}


def example(entry):
    name = entry["name"]
    return PLAIN.get(name) or OTHER_FILES.get(name) or (f"{name}/no/such.bps" if name in FILE else name)


@pytest.mark.parametrize("entry", agents.AGENTS, ids=lambda e: e["name"])
def test_each_name_does_what_the_list_says(entry):
    name, file = example(entry), entry["name"] in FILE | OTHER_FILES.keys()
    assert agents.entry(name) is entry
    if entry["match"] == "engine" and not file:
        report = pe.run_match([name, "call"], 20, seed=1)
        assert [r["illegal_actions"] for r in report.to_dict()["results"]] == [0, 0]
    else:  # a file that isn't there is an error about the file; B0 plays in Python
        with pytest.raises(ValueError, match="Python" if name == "b0" else "such"):
            pe.run_match([name, "call"], 20, seed=1)
    if entry["strategy"]:
        assert sim.parse_variant(name) == {"agent": name} and battery.compare_can_seat(name)
        if not file:
            assert pe.Strategy(name).name == name
    else:
        assert battery.compare_can_seat(name) == (name == "b0")  # B0 plays there as a variant
        with pytest.raises(ValueError, match="chances"):
            sim.strategy(sim.parse_variant(name)["agent"])
    spec, why = battery.lbr6_opponent(name)
    assert (spec is not None) == (entry["lbr6"] == "lbr6") and (spec or why)


def test_the_engine_and_the_tools_read_the_same_list():
    plain = [a["name"] for a in agents.AGENTS if a["match"] == "engine" and not a["name"].endswith(":")]
    assert pe.agents() == plain
    assert tuple(plain[:10]) == sim.ARENA_BOTS
    with pytest.raises(ValueError, match="no agent is called"):
        sim.strategy(sim.parse_variant("nobody")["agent"])
    with pytest.raises(ValueError):
        sim.parse_variant('{"bet_size": 0.5')  # broken JSON isn't a name
    # LBR6's short names keep their first meaning: its "random" isn't the arena's.
    assert agents.lbr6_name("lbr-random") == "random" and agents.lbr6_name("random") == "agent:random"


def test_the_simulators_bots_play_from_python_too():
    report = pe.run_match(["call", *(f"sim:maniac#{k}" for k in range(5))], 2000, seed=1, players=6, lineup=[0, 1, 2, 3, 4, 5])
    call = report.to_dict()["results"][0]
    assert abs(call["bb_per_100"] + 1389) < 3 * (38 ** 2 + call["se"] ** 2) ** 0.5

"""docs/research/runs/phase9/phase9.json against the plan it registers (README.md in the same
folder): section 10's seeds row by row, section 1's sizes, and the counts, targets, bounds and
rules of sections 2, 5, 6 and 7, read from the README's own text. If either file changes alone,
this fails. Section 12 (the quality safeguards for Stages 2 and 3, not in phase9.json until
Stage 1 is read): its seeds are new, and its free versions and O5 meet only the tuning tables and
the arena's own bots."""
from __future__ import annotations

import json
import os
import re

import pytest

from tools.valuenet.netfile import INPUTS, OUTPUTS

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
FOLDER = os.path.join(REPO, "docs", "research", "runs", "phase9")


@pytest.fixture(scope="module")
def plan():
    with open(os.path.join(FOLDER, "phase9.json"), encoding="utf-8") as f:
        return json.load(f)


@pytest.fixture(scope="module")
def readme():
    with open(os.path.join(FOLDER, "README.md"), encoding="utf-8") as f:
        return f.read()


def section(text: str, number: int) -> str:
    m = re.search(rf"^## {number}\. .*?(?=^## )", text, re.S | re.M)
    assert m, f"section {number}"
    return m.group(0)


def flat(text: str) -> str:
    return " ".join(text.split())


def n(x: int) -> str:
    """A count as the README writes it (1,000 and up with commas)."""
    return f"{x:,}"


def table(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if line.startswith("|") and not line.startswith("| ---"):
            rows.append([c.strip() for c in line.strip().strip("|").split("|")])
    return rows[1:]  # without the header


def seeds_in(cell: str) -> list[int]:
    """The seeds of a cell such as "9801; 9811 to 9830; 9851 to 9870", in order."""
    assert re.fullmatch(r"\d+( to \d+)?([,;] \d+( to \d+)?)*", cell), cell
    out = []
    for m in re.finditer(r"(\d+)(?: to (\d+))?", cell):
        a = int(m.group(1))
        out += list(range(a, int(m.group(2) or a) + 1))
    return out


def chunk_seeds(base: int, k: int) -> list[int]:
    return list(range(base + 1, base + k + 1))


def lbr_seeds(plan_lbr: list[dict], k: int) -> list[int]:
    return [s for x in plan_lbr for s in chunk_seeds(x["seed"], k)]


def test_section_10_seeds_are_the_plans(plan):
    with open(os.path.join(FOLDER, "README.md"), encoding="utf-8") as f:
        rows = table(section(f.read(), 10))
    d, net, s1p, s2, s3 = plan["data"], plan["networks"], plan["stage1_plus"], plan["stage2"], plan["stage3"]
    solved = [r for r in d["random"] if r.get("solve", True)]
    f_random = [r for r in d["random"] if not r.get("solve", True)]
    train_h = [h for h in d["harvest"] if h["set"] == "train"]
    test_h = [h for h in d["harvest"] if h["set"] == "test"]
    gate_chunks = s2["size"]["max"] // s2["gate"]["chunk"]
    s3_chunks = s3["size"]["max"] // s3["gate"]["chunk"]
    k = s2["lbr"]["chunks"]
    expected = {
        "random flop-end PBSs: training; test": [r["seed"] for r in solved],
        "harvest, S against it512M (2,000, 2,000 and 1,000 deals): training": [h["seed"] for h in train_h],
        "harvest, S against it512M, 1,000 deals: test": [h["seed"] for h in test_h],
        "Stage 1+: V's harvest (6 x 2,000 deals); random PBSs": s1p["harvest"] + [s1p["random_seed"]],
        "training (initial weights and order) for sizes S, M and L": [net["seeds"][x] for x in "SML"],
        "random flop-end PBSs for F's labels": [r["seed"] for r in f_random],
        "Stage 3: random river PBSs (training, test); harvest from C's turn solves":
            [s3["river"]["train_seed"], s3["river"]["test_seed"]] + s3["river"]["harvest"],
        "benches (O2, O4)": [plan["bench"]["seed"]],
        "LBR `fcpa14`, `b56_14` (G2, and Stage 3's first reading)": lbr_seeds(s2["lbr"]["settings"], k),
        "Stage 2: pilot; gate chunks (seed 9610 + k)":
            [s2["pilot"]["seed"]] + chunk_seeds(s2["gate"]["seed"], gate_chunks),
        "Stage 2: repeat chunks (9650 + k)": chunk_seeds(s2["repeat"]["seed"], gate_chunks),
        "Stage 2: fresh LBR seeds, `fcpa14`, `b56_14`": lbr_seeds(s2["repeat"]["lbr"], k),
        "Stage 2: V against it512M (reported)":
            chunk_seeds(s2["reported"]["against_blueprint"]["seed"], s2["reported"]["against_blueprint"]["chunks"]),
        "Stage 3: pilot; chunks (9810 + k); repeat chunks (9850 + k)":
            [s3["pilot"]["seed"]] + chunk_seeds(s3["gate"]["seed"], s3_chunks)
            + chunk_seeds(s3["repeat"]["seed"], s3_chunks),
        "Stage 3: fresh LBR seeds": lbr_seeds(s3["repeat"]["lbr"], k),
    }
    seen = {}
    for cells in rows:
        assert len(cells) == 2, cells
        use = cells[1]
        assert use in expected, f"section 10 has a row phase9.json doesn't: {use!r}"
        seen[use] = seeds_in(cells[0])
    assert seen.keys() == expected.keys()
    for use, got in seen.items():
        assert got == expected[use], use
    # The deals in the rows are the harvest's.
    assert [h["deals"] for h in train_h] == [2000, 2000, 1000]
    assert [h["deals"] for h in test_h] == [1000]
    assert (len(s1p["harvest"]), s1p["harvest_deals"]) == (6, 2000)
    # The texts that name a base seed name the plan's.
    assert f"seed {s2['gate']['seed']} + k" in " ".join(expected)
    assert f"{s3['gate']['seed']} + k" in " ".join(expected)


def test_section_1_sizes_are_the_plans(plan, readme):
    rows = {r[0]: r for r in table(section(readme, 1)) if r[0] in ("S", "M", "L")}
    net = plan["networks"]
    assert list(rows) == net["order"] == ["S", "M", "L"]
    for name, (_, hidden, params, size) in rows.items():
        h = net["sizes"][name]
        m = re.match(r"(\d) x ([\d,]+)", hidden)
        assert h == [int(m.group(2).replace(",", ""))] * int(m.group(1)), name
        dims = [INPUTS, *h, OUTPUTS]
        count = sum(a * b + b for a, b in zip(dims, dims[1:]))
        assert params == f"{count / 1e6:.1f}M", name
        assert size == f"{round(count * 4 / 1e6)} MB", name
    text = flat(section(readme, 1))
    assert f"a size within {net['within']:.0%} of the best loses to a smaller one" in text
    assert net["t_sizes"] == ["S", "M", "L"]                 # "T in three sizes" (section 2)
    assert len(net["f_sizes"]) == 2                          # "F in two sizes"
    assert set(net["f_sizes"]) <= set(net["order"])
    assert "T in three sizes on 40,000 examples, F's labels and F in two sizes on 1M" in flat(section(readme, 2))


def test_section_2_counts_and_solves_are_the_plans(plan, readme):
    d, text = plan["data"], flat(section(readme, 2))
    solved = {r["set"]: r["count"] for r in d["random"] if r.get("solve", True)}
    train = d["select"]["train"] + solved["train"]
    test = d["select"]["test"] + solved["test"]
    assert (f"Stage 1 makes {n(train)} ({n(d['select']['train'])} harvested, "
            f"{n(solved['train'])} random) and a test set of {n(test)} "
            f"({n(d['select']['test'])} of each)") in text
    assert d["select"]["test"] == solved["test"]
    s = d["solve"]
    assert (f"to {s['target']:.1%} of the pot or at most {n(s['iterations'])} iterations, hands "
            f"under {s['prune']:.1%} of the largest weight left out") in text
    assert s["prune"] == d["agent"]["prune"]                 # "as the search leaves them out"
    first = plan["networks"]["learning_curve_first"]
    assert f"T trained on the first {n(first)} and on all {n(train)}" in text
    f_random = [r for r in d["random"] if not r.get("solve", True)]
    assert len(f_random) == 1 and f_random[0]["set"] == "train"
    # "all the harvested leaves (about 100,000) and random ones, 1M in all"
    assert "all the harvested leaves (about 100,000) and random ones, 1M in all" in text
    assert f_random[0]["count"] + 100_000 == 1_000_000
    assert plan["networks"]["f_states"] == {"harvested": "pool-train", "random_seed": f_random[0]["seed"]}
    # Section 9, item 5: Adam, Huber, batch 1,024.
    t = plan["networks"]["training"]
    assert f"batch {n(t['batch'])}" in flat(section(readme, 9))
    assert t["huber_delta"] == 1.0 and t["epochs"] >= 100


def test_the_data_job_is_phase_7s_agent_on_phase_7s_tables(plan):
    with open(os.path.join(REPO, "docs", "research", "runs", "phase7", "phase7.json"), encoding="utf-8") as f:
        p7 = json.load(f)
    d = plan["data"]
    assert d["strategy"] == p7["strategy"] and d["tables"] == p7["tables"]
    assert d["leaf"] == p7["leaf"]          # the bucket's 34 parts serve (section 6)
    assert d["agent"] == p7["agent"]        # S (section 4)
    assert d["valuedata"] == 1 and plan["phase9"] == 1


def test_section_5_is_the_plans(plan, readme):
    text = flat(section(readme, 5))
    s2, b = plan["stage2"], plan["bench"]
    d = plan["data"]
    # O1 and its reports.
    assert f"z <= {plan['o1']['pass_z']}" in text
    tests = [h for h in d["harvest"] if h["set"] == "test"]
    assert f"On the {n(d['select']['test'])} harvested test PBSs" in text and tests
    assert (f"the label noise ({d['noise']['count']} test PBSs solved again to "
            f"{d['noise']['target']:.1%} of the pot)") in text
    # O2.
    bound = b["bound_ms"]
    assert (f"{b['hands']} hands against the blueprint on {b['threads']} threads, seed {b['seed']}") in text
    assert (f"(flop {bound['flop'] // 1000} s, turn {bound['turn'] // 1000} s, river "
            f"{bound['river'] // 1000} s)") in text
    # The match and N.
    m, sz = s2["match"], s2["size"]
    assert f"`--shared-randomness {m['shared_randomness']}`), {m['threads']} threads" in text
    assert f"**Pilot**: {n(s2['pilot']['deals'])} deals on seed {s2['pilot']['seed']}" in text
    assert (f"**N** = ({sz['z']} x sd / {sz['edge_bb_per_100']})^2 deals, sd the pilot's AIVAT sd a "
            f"deal in bb/100, rounded up to a multiple of {n(sz['step'])}, at least {n(sz['min'])} and "
            f"at most {n(sz['max'])}") in text
    assert s2["gate"]["measure"] == "aivat"
    g = s2["gate"]
    assert (f"N deals in chunks of {n(g['chunk'])}, chunk k on seed {g['seed']} + k. **Passes when the "
            f"pooled AIVAT figure has z = bb/100 / SE >= {g['pass_z']}**") in text
    lbr = s2["lbr"]
    names = [x["name"] for x in lbr["settings"]]
    assert names == ["fcpa14", "b56_14"]
    assert f"LBR `fcpa14` and `b56_14`, {lbr['chunks']} runs of {n(lbr['hands'])} hands each" in text
    assert f"**Passes if it is below {s2['g2']['below']:g} on both settings.**" in text
    rp = s2["repeat"]
    assert f"N deals on chunk seeds {rp['seed']} + k" in text
    fresh = {x["name"]: x["seed"] for x in rp["lbr"]}
    assert (f"`fcpa14` on {fresh['fcpa14'] + 1} to {fresh['fcpa14'] + lbr['chunks']}, `b56_14` on "
            f"{fresh['b56_14'] + 1} to {fresh['b56_14'] + lbr['chunks']}") in text
    ab = s2["reported"]["against_blueprint"]
    assert (f"{n(ab['chunks'] * g['chunk'])} deals in {ab['chunks']} chunks (seeds {ab['seed'] + 1} to "
            f"{ab['seed'] + ab['chunks']})") in text
    # Stage 3.
    s3 = plan["stage3"]
    r, sz3, g3 = s3["river"], s3["size"], s3["gate"]
    assert (f"on {n(r['o3_states'])} test river PBSs (seed {r['test_seed']})") in text
    assert f"(R minus 075) has z < +{r['o3_fail_z']}" in text
    assert (f"pilot seed {s3['pilot']['seed']}, N = ({sz3['z']} x sd / {sz3['edge_bb_per_100']})^2 from "
            f"{n(sz3['min'])} to {n(sz3['max'])}") in text
    assert s3["pilot"]["deals"] == s2["pilot"]["deals"]          # "as above"
    assert f"chunk k on seed {g3['seed']} + k. **Passes if bb/100 - {g3['z']} SE > {g3['bar_bb_per_100']}.**" in text
    assert f"fails if LBR wins more against C_R at z >= +{s3['lbr']['fail_z']} on either setting" in text
    f3 = {x["name"]: x["seed"] for x in s3["repeat"]["lbr"]}
    assert (f"chunk seeds {s3['repeat']['seed']} + k and LBR seeds {f3['fcpa14'] + 1} to "
            f"{f3['fcpa14'] + lbr['chunks']} (`fcpa14`) and {f3['b56_14'] + 1} to "
            f"{f3['b56_14'] + lbr['chunks']} (`b56_14`)") in text


def test_sections_6_and_7_caps_and_rules_are_the_plans(plan, readme):
    text6, text7 = flat(section(readme, 6)), flat(section(readme, 7))
    caps, s1p = plan["caps_usd"], plan["stage1_plus"]
    decided = text7[text7.index("**Decided**"):]
    assert (f"Caps approved: Stage 1 ${caps['stage1']}, Stage 2 ${caps['stage2']}, Stage 3 "
            f"${caps['stage3']}. Stage 1+ (${caps['stage1_plus_proposed']}) was not discussed") in decided
    assert f"Stage 3's cap on N: {n(plan['stage3']['size']['max'])}." in decided
    assert "LBR's paired difference below 0 on both settings" in decided
    assert (f"T's validation loss on all 40,000 examples was at least {s1p['loss_drop']:.0%} below its "
            f"loss on the first {n(plan['networks']['learning_curve_first'])}") in text6
    assert f"V's own harvest ({n(len(s1p['harvest']) * s1p['harvest_deals'])} deals" in text6
    assert f"{n(s1p['solves'])} more solves" in text6
    # Section 6's table: 42,000 solves in Stage 1, 5,000 harvested deals.
    d = plan["data"]
    solves = d["select"]["train"] + d["select"]["test"] + sum(
        r["count"] for r in d["random"] if r.get("solve", True))
    deals = sum(h["deals"] for h in d["harvest"] if h["set"] == "train")
    assert f"harvest {n(deals)} deals" in text6 and f"{n(solves)} solves" in text6


def test_section_12_seeds_are_new_and_its_opponents_are_tuning_ones(readme):
    """Section 12's seeds are none of section 10's, O5's and O6's are one an opponent, and rule
    2's free versions and O5 name only tuning tables (never the held-out ones, which only the
    held-out option names) and bots the arena has."""
    from tools import simulate

    s12 = section(readme, 12)
    rows = table(s12[s12.index("**Seeds**"):])
    ours = {}
    for cells in rows:
        assert len(cells) == 2, cells
        ours[cells[1]] = seeds_in(cells[0])
    registered = {s for cells in table(section(readme, 10)) for s in seeds_in(cells[0])}
    every = [s for seeds in ours.values() for s in seeds]
    assert len(every) == len(set(every)), "a seed used twice in section 12"
    assert not set(every) & registered, sorted(set(every) & registered)

    # O5 and O6: twelve opponents, opponent k on base + k.
    o5 = s12[s12.index("- **O5 (Stage 2), after O2.**"):]
    o5 = o5[:o5.index("\n- **")]
    names = re.findall(r"`([a-z0-9-]+)`", o5)
    with open(os.path.join(REPO, "engine", "crates", "arena", "src", "bots.rs"), encoding="utf-8") as f:
        builtin = re.findall(r'"([a-z-]+)"', re.search(r"pub const BUILTIN: \[&str; \d+\] = \[(.*?)\];",
                                                       f.read(), re.S).group(1))
    bots = [x for x in names if x in builtin]
    assert "six one-style tuning tables" in flat(o5)               # `mixed` here is the arena's bot
    assert bots == ["random", "minraise", "raise", "mixed", "tag"]
    assert "4 times larger" in flat(o5)                            # the twelfth
    assert "500 deals an opponent, opponent k on seed 9580 + k in that order (9581 to 9592)" in flat(o5)
    assert ours["Stage 2: O5, opponent k on 9580 + k"] == chunk_seeds(9580, 6 + 5 + 1)
    assert "opponent k on seed 9780 + k (9781 to 9792)" in flat(s12)
    assert ours["Stage 3: O6, opponent k on 9780 + k"] == chunk_seeds(9780, 6 + 5 + 1)

    # Rule 2's tables are tuning ones, and its bots are seeded one a bot.
    rule2 = s12[s12.index("### Rule 2"):s12.index("### Rule 3")]
    named = [x for x in re.findall(r"`([a-z0-9-]+)`", rule2) if x in simulate.TABLES]
    assert named and set(named) <= set(simulate.TUNING_TABLES), named
    step4 = rule2[rule2.index("4. **Bets off the menu**"):rule2.index("5. **O5's rehearsal**")]
    free_bots = [x for x in re.findall(r"`([a-z0-9-]+)`", step4) if x in builtin]
    assert free_bots == ["random", "minraise", "raise", "mixed", "tag"]
    assert "bot k on seed 9561 + k (9562 to 9566" in flat(rule2)
    assert ours["Stage 2's free version: the tuning tables; the arena's bots"] == [9561] + chunk_seeds(9561, 5)

    # The held-out tables appear only in the held-out option.
    option = s12[s12.index("- **Optional, for Kevin: a held-out reading.**"):]
    option = option[:option.index("\n\n")]
    rest = s12.replace(option, "")
    held = [x for x in re.findall(r"`([a-z0-9-]+)`", rest) if x in simulate.HELD_OUT_TABLES]
    assert not held, held
    assert {"heldout", "regulars", "switchers", "wildcards"} == set(simulate.HELD_OUT_TABLES)
    assert all(f"`{x}`" in option for x in simulate.HELD_OUT_TABLES)

    # Section 6's estimates include O5 and O6.
    text6 = flat(section(readme, 6))
    assert "O5 (2 h, section 12)" in text6 and "O6 (2 h, section 12)" in text6

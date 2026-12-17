"""The frozen reader's rules (tools/s1b_bp2/read.py, PLAN.md sections 6 and 7) on figures built
by hand: every branch of M4, the doublings, the last stage, A0 and the final reading, with the
per-dollar part kept and waived; and its refusals (unpaired exploiter rows, decks that differ)."""
import pytest

from tools.s1b_bp2 import read as R

RULES = {"te": {"fcpa6": 10.0, "wide-t": 20.0}, "z": 2.5, "z95": 1.96, "no_worse": -2.0,
         "ratio": 0.53, "per_dollar": 0.025, "per_dollar_waived": False,
         "next_cost": {"s4096": 13.0, "s8192": 24.8, "s16384": 48.6}}
TABLES = ("mixed", "stations")
DECKS = 200


def cmp(other, base, bb100, spread=1.0, salt=0):
    """A compare figure: every deck's six hands sum to the mean, give or take ``spread`` bb/100
    a hand, alternately, so the SE is small and known."""
    decks = {}
    got = {"tables": {}, "off_tree": {}}
    for i, tb in enumerate(TABLES):
        decks = {u: [6 * (bb100 + (spread if (u + salt + i) % 2 else -spread)) / 100, 6]
                 for u in range(DECKS)}
        got["tables"][tb] = {"decks": decks, "counts": {}}
    f = R.single(got)
    f.update(kind="compare", other=other, base=base, _got=got)
    return f


def ex(settings, against, chips, spread=2.0, sig="s"):
    """An lbr6 figure: per deal, ``chips`` a hand give or take ``spread``."""
    rows = [{"hands": 6, "all_in_equity": 6 * (chips + (spread if d % 2 else -spread))}
            for d in range(400)]
    return {"kind": "lbr6", "settings": settings, "against": against, "_rows": rows,
            "_sig": sig}


def cond(f):
    keys = ("kind", "other", "base", "settings", "against")
    return {k: f[k] for k in keys if k in f}


def cfg(waived=False):
    r = dict(RULES, per_dollar_waived=waived)
    return {"rules": r, "reference": "R", "matched": "M4096", "candidates": ["M4096", "M2048"]}


def m4(d2=2.0, d4=6.0, x4=1.0, fcpa=0.0, wide=0.0, waived=False):
    now = {"d": cmp("L4096", "R", d4), "x": cmp("L4096", "M4096", x4),
           "f": ex("fcpa6", "L4096", fcpa), "w": ex("wide-t", "L4096", wide),
           "fr": ex("fcpa6", "R", 0.0), "wr": ex("wide-t", "R", 0.0)}
    prev = {"d": cmp("L2048", "R", d2)}
    st = {"label": "s4096", "agent": "L4096", "conditions": {k: cond(v) for k, v in now.items()}}
    pst = {"label": "s2048", "agent": "L2048", "conditions": {"d": cond(prev["d"])}}
    return R.rule_m4(cfg(waived), st, now, pst, prev)


def test_m4_continues_when_all_three_hold():
    o = m4()
    assert o["decision"] == "continue" and o["result"] is None
    assert [c["holds"] for c in o["conditions"]] == [True, True, True, True]
    assert o["g0"]["bb100"] == pytest.approx(4.0)
    assert o["x4_reading"] == "ahead"


@pytest.mark.parametrize("kw,which", [({"x4": -2.5}, 0), ({"fcpa": 12.0}, 1),
                                      ({"wide": 25.0}, 2), ({"d4": 2.5}, 3)])
def test_m4_stops_on_any_condition_with_l4096_and_no_br6(kw, which):
    o = m4(**kw)
    assert o["decision"] == "stop" and o["result"] == "L4096" and o["br6"] is False
    assert [i for i, c in enumerate(o["conditions"]) if not c["holds"]] == [which]


def test_m4s_per_dollar_bar_and_its_waiver():
    # 0.53 g0 >= 0.025 x $13.0: g0 >= 0.613.
    assert m4(d4=2.5)["conditions"][3]["bar"] == pytest.approx(0.025 * 13.0 / 0.53)
    assert m4(d4=2.65)["decision"] == "continue"
    assert m4(d4=2.55)["decision"] == "stop"
    o = m4(d4=2.1, waived=True)
    assert o["decision"] == "continue" and o["conditions"][3]["name"].startswith("g0 > 0")
    assert m4(d4=1.9, waived=True)["decision"] == "stop"


def test_x4_is_no_clear_difference_below_2_5_se():
    o = m4(x4=0.05)
    assert o["x4_reading"] == "no clear difference" and o["decision"] == "continue"


def doubling(s, d_half, d_s, de_half=(0.0, 0.0), de_s=(0.0, 0.0), last=False, waived=False):
    me, half = f"L{s}", f"L{s // 2}"
    now = {"d": cmp(me, "R", d_s), "f": ex("fcpa6", me, de_s[0]), "w": ex("wide-t", me, de_s[1])}
    prev = {"d": cmp(half, "R", d_half), "f": ex("fcpa6", half, de_half[0]),
            "w": ex("wide-t", half, de_half[1])}
    st = {"label": f"s{s}", "agent": me, "conditions": {k: cond(v) for k, v in now.items()}}
    pst = {"label": f"s{s // 2}", "agent": half,
           "conditions": {k: cond(v) for k, v in prev.items()}}
    return R.rule_doubling(cfg(waived), st, now, pst, prev, last)


def test_d1_continues_when_the_gain_pays_for_d2():
    # D1 at 8,192M: 0.53 g >= 0.025 x $24.8, g >= 1.17.
    o = doubling(8192, 6.0, 7.3)
    assert o["decision"] == "continue" and o["result"] is None and o["br6"] is None
    o = doubling(8192, 6.0, 7.0)
    assert o["decision"] == "stop" and o["result"] == "L8192" and o["br6"] is True


def test_d2_needs_more_for_d3():
    # D2 at 16,384M: g >= 2.29.
    assert doubling(16384, 9.0, 11.4)["decision"] == "continue"
    o = doubling(16384, 9.0, 11.2)
    assert o["decision"] == "stop" and o["result"] == "L16384"


def test_a_doubling_that_loses_keeps_the_half():
    o = doubling(8192, 6.0, 5.5)
    assert o["decision"] == "stop" and o["result"] == "L4096" and o["br6"] is True


def test_an_exploiter_that_gains_stops_and_keeps_the_half():
    o = doubling(8192, 6.0, 9.0, de_half=(1.0, 2.0), de_s=(1.0, 25.0))
    assert o["decision"] == "stop" and o["result"] == "L4096"
    assert [c["holds"] for c in o["conditions"]] == [True, False, True]


def test_the_waiver_keeps_only_g_above_0():
    assert doubling(16384, 9.0, 9.5, waived=True)["decision"] == "continue"
    assert doubling(16384, 9.0, 8.9, waived=True)["result"] == "L8192"


@pytest.mark.parametrize("d_s,result", [(12.0, "L32768"), (10.0, "L16384")])
def test_the_last_stage_always_stops(d_s, result):
    o = doubling(32768, 11.0, d_s, last=True)
    assert o["decision"] == "stop" and o["result"] == result and o["rule"] == "last"
    assert len(o["conditions"]) == 2          # the exploiters only: no next doubling


def a0(d4=4.0, d4r=4.0, d2=3.0, f4=0.0, w2=0.0):
    now = {"d4": cmp("M4096", "R", d4), "d4r": cmp("M4096", "R", d4r, salt=1),
           "d2": cmp("M2048", "R", d2),
           "f4": ex("fcpa6", "M4096", f4), "f2": ex("fcpa6", "M2048", 0.0),
           "fr": ex("fcpa6", "R", 0.0), "w4": ex("wide-t", "M4096", 0.0),
           "w2": ex("wide-t", "M2048", w2), "wr": ex("wide-t", "R", 0.0)}
    conds = {k: cond(v) for k, v in now.items()}
    conds["d4"]["seed"], conds["d4r"]["seed"], conds["d2"]["seed"] = 1302961, 1302971, 1302961
    return R.rule_a0(cfg(), {"label": "r", "conditions": conds}, now)


def test_a0_reads_4096_then_2048_then_neither():
    o = a0()
    assert o["base"]["candidate"] == "M4096" and not o["to_kevin"]
    assert o["g"]["bb100"] == pytest.approx(1.0)
    o = a0(d4r=0.05)
    assert o["base"]["candidate"] == "M2048" and "pending a repeat" in o["base"]["note"]
    o = a0(f4=11.0)
    assert o["base"]["candidate"] == "M2048"
    o = a0(d4r=0.05, w2=25.0)
    assert o["base"]["candidate"] is None
    o = a0(d4=0.05, d2=0.05)
    assert o["base"]["candidate"] is None and o["not_shown_stronger"] and o["to_kevin"]


def final(y=4.0, y2=4.0, ff=0.0):
    now = {"y": cmp("F", "R", y), "y2": cmp("F", "R", y2, salt=1),
           "ff": ex("fcpa6", "F", ff), "fb": ex("fcpa6", "R", 0.0),
           "wf": ex("wide-t", "F", 0.0), "wb": ex("wide-t", "R", 0.0)}
    conds = {k: cond(v) for k, v in now.items()}
    conds["y"]["seed"], conds["y2"]["seed"] = 1302922, 1302929
    c = cfg()
    c["candidates"] = ["F"]
    return R.rule_final(c, {"label": "r", "conditions": conds}, now)


def test_the_final_reading():
    assert final()["base_candidate"] == "F"
    assert final(y2=0.05)["base_candidate"] is None
    assert final(ff=12.0)["base_candidate"] is None


def test_unpaired_exploiter_rows_are_refused():
    with pytest.raises(R.ReadError):
        R.de(ex("fcpa6", "L4096", 0.0, sig="a"), ex("fcpa6", "R", 0.0, sig="b"))
    short = ex("fcpa6", "R", 0.0)
    short["_rows"] = short["_rows"][:-1]
    with pytest.raises(R.ReadError):
        R.de(ex("fcpa6", "L4096", 0.0), short)


def test_comparisons_on_other_decks_are_refused():
    a, b = cmp("L4096", "R", 6.0), cmp("L2048", "R", 2.0)
    del b["_got"]["tables"]["mixed"]["decks"][0]
    with pytest.raises(R.ReadError):
        R.paired(a["_got"], b["_got"])


def test_the_cluster_se_is_a_decks():
    f = R.cluster([(6 * 0.01, 6), (6 * 0.03, 6)])
    assert f["bb100"] == pytest.approx(2.0) and f["decks"] == 2
    assert f["se"] == pytest.approx(1.0)

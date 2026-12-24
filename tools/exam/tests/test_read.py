"""The exam's rules, on made-up results with known answers: every verdict, every single condition,
the attackers' early stop, and the known bad versions."""
import json
import math

import pytest

from tools.exam import read as R
from tools.exam.tests import made_up as M


def judged(gains, **more):
    cfg = M.config()
    v, fails, row = M.verdict(cfg, M.good_exam(cfg, gains, **more))
    return v, fails, row["reasons"]


def test_a_clear_win_that_fails_nothing_is_adopted():
    assert judged({"all": 1.0}) == ("adopt", [], [])
    assert judged({"strong": 1.0})[0] == "adopt"          # one of the two questions is enough
    assert judged({"weak": 1.0})[0] == "adopt"


def test_no_clear_win_at_full_size_is_not_adopted():
    v, fails, why = judged({"all": 0.0})
    assert (v, fails) == ("don't adopt", []) and why == ["no clear win: not among strong files; not at the weak tables"]
    # 2.5 standard errors in each test: one test alone, or both together, isn't enough.
    assert judged({"all": (2.0, 0.3)})[0] == "don't adopt"
    assert judged({"all": (0.3, 2.0)})[0] == "don't adopt"


def test_the_bar_is_two_and_a_half_errors_in_each_test():
    se = 0.35 / math.sqrt(3)            # of a question: three tables
    assert judged({"weak": 2.51 * se})[0] == "adopt"
    assert judged({"weak": 2.49 * se})[0] == "don't adopt"


def test_a_win_among_its_own_kind_must_show_against_strangers():
    v, fails, why = judged({"rplus": 9.0, "cousin": 9.0, "strong": 0.0})
    assert (v, fails) == ("don't adopt", [])
    assert "it beats its own kind but not strangers" in why[0]
    edge = 0.35 / 2         # the error of two strangers in two tests
    assert judged({"rplus": 2.0, "cousin": 2.0, "strong": 2.01 * edge})[0] == "adopt"
    assert judged({"rplus": 2.0, "cousin": 2.0, "strong": 1.99 * edge})[0] == "don't adopt"


def test_a_loss_to_strangers_isnt_hidden_by_its_own_kind():
    """The review's first made-up version (exam/trial/review/break_reader.py): a win at the weak tables, and
    an average among strong files that looks fine."""
    v, fails, _ = judged({"rplus": 33.0, "cousin": 33.0, "stranger": -6.4, "outsider": -6.4, "weak": 1.0})
    assert (v, fails) == ("don't adopt", ["strangers alone against today's best", "strangers alone against the fixed file"])
    v, fails, _ = judged({"rplus": 3.0, "cousin": 3.0, "stranger": -4.0, "outsider": -4.0, "weak": 1.0})
    assert v == "don't adopt" and len(fails) == 2
    # At the limit: the lower bound of the strangers alone, both tests.
    edge = 1.96 * 0.35 / 2
    assert judged({"rplus": 3.0, "cousin": 3.0, "strong": -0.76 + edge, "weak": 1.0})[0] == "don't adopt"
    assert judged({"rplus": 3.0, "cousin": 3.0, "strong": -0.74 + edge, "weak": 1.0})[0] == "adopt"
    # Better than today's best against strangers, worse than the fixed file.
    v, fails, _ = judged({"all": 1.0, ("fixed", "stranger"): -3.0, ("fixed", "outsider"): -3.0})
    assert (v, fails) == ("don't adopt", ["strong files against the fixed file", "strangers alone against the fixed file"])


def test_nobody_is_adopted_before_two_full_size_strangers_are_in():
    for change in ("one", "small"):
        cfg = M.config()
        if change == "one":
            cfg.update(pool=["rplus", "cousin", "stranger"], strangers=["stranger"])
        else:       # a small file of the exam's own doesn't count
            cfg["trained"]["stranger"] = {}
        assert len(R.full_strangers(cfg)) == 1
        v, fails, row = M.verdict(cfg, M.good_exam(cfg, {"all": 1.0}))
        assert (v, fails) == ("ready to adopt, strangers missing", []) and "1 full-size strangers and needs 2" in row["reasons"][0]
        assert M.verdict(cfg, M.good_exam(cfg, {"all": 0.0}))[0] == "don't adopt"
        assert "# new: adopt" not in R.page(R.reading(cfg, M.good_exam(cfg, {"all": 1.0})))


@pytest.mark.parametrize("kind", R.WEAK)
def test_every_single_kind_of_weak_player_counts(kind):
    edge = 1.96 * 0.35 / math.sqrt(2)       # the lower bound of one kind, both tests
    v, fails, _ = judged({"all": 3.0, kind: -2.01 + edge})
    assert v == "don't adopt" and fails == [f"{kind} against today's best", f"{kind} against the fixed file"]
    assert judged({"all": 3.0, kind: -1.99 + edge})[0] == "adopt"


def test_a_loss_among_strong_files_isnt_bought_by_weak_ones():
    v, fails, _ = judged({"weak": 2.0, "strong": -1.5})
    assert v == "don't adopt" and fails == ["strong files against today's best", "strangers alone against today's best",
                                           "strong files against the fixed file", "strangers alone against the fixed file"]


def test_the_fixed_file_counts_by_itself():
    # Better than today's best, worse than R+: a chain of small losses stops here.
    v, fails, _ = judged({"all": 1.0, ("fixed", "strong"): -1.5})
    assert v == "don't adopt" and fails == ["strong files against the fixed file", "strangers alone against the fixed file"]
    v, fails, _ = judged({"all": 1.0, ("fixed", "learned"): -3.0})
    assert v == "don't adopt" and fails == ["learned against the fixed file"]


TURNED = ["one strong file among five of it, against today's best", "one stranger among five of it, against today's best",
          "one strong file among five of it, against the fixed file", "one stranger among five of it, against the fixed file"]


def test_the_other_seating_refuses_what_the_first_one_lets_through():
    # Better by 1 in a seat of its own everywhere, but a strong file takes 1.5 more from a table of five of it.
    gains = {"strong": 1.0, "weak": 1.0, "turned": -1.5}
    one, both = M.config(), M.config()
    del one["both_seatings"]
    v, fails, row = M.verdict(one, M.good_exam(one, gains))
    assert (v, fails) == ("ready to adopt, only one seating", []) and row["judged"]["verdict"] == "adopt"
    v, fails, row = M.verdict(both, M.good_exam(both, gains))
    assert (v, fails) == ("don't adopt", TURNED)
    assert row["reasons"][0] == "one strong file among five of it, against today's best: not shown to be under the limit"
    f = row["judged"]["conditions"][-7]
    assert f["figure"].mean == pytest.approx(1.5) and f["bar"] == 0.75 and "upper bound under 0.75 | **fails** |" in R.page(R.reading(both, M.good_exam(both, gains)))


def test_the_other_seatings_limits_are_the_first_ones():
    edge = 1.96 * 0.35 / math.sqrt(2 * 2)         # the error's share: two strangers, both tests
    assert judged({"all": 1.0, "turned": -0.76 + edge})[:2] == ("don't adopt", [TURNED[1], TURNED[3]])
    assert judged({"all": 1.0, "turned": -0.74 + edge})[0] == "adopt"
    # What the strangers win isn't hidden by what the version's own kind loses.
    v, fails, _ = judged({"all": 1.0, ("turned", "stranger"): -2.0, ("turned", "outsider"): -2.0, ("turned", "rplus"): 9.0})
    assert (v, fails) == ("don't adopt", [TURNED[1], TURNED[3]])
    # Against the fixed file by itself.
    assert judged({"all": 1.0, ("fixed", "turned"): -3.0})[:2] == ("don't adopt", TURNED[2:])
    cfg = M.config()
    cfg["agents"]["new"], cfg["rows"]["new"]["br6"] = "search6:{new}&map=1", "BR6 can't run on search"
    assert M.verdict(cfg, M.good_exam(cfg, {"all": 6.0, "turned": -1.0}, se=1.0))[0] == "adopt"         # a searcher's limit is 3
    assert M.verdict(cfg, M.good_exam(cfg, {"all": 6.0, "turned": -4.0}, se=1.0))[0] == "don't adopt"


def test_the_other_seating_is_never_a_win():
    v, fails, why = judged({"all": 0.0, "turned": 9.0})
    assert (v, fails) == ("don't adopt", []) and why == ["no clear win: not among strong files; not at the weak tables"]


def test_the_other_seating_must_be_played_and_well_enough():
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 1.0})
    v, _, row = M.verdict(cfg, M.without(got, "exam-turned-versions-2-stranger.json"))
    assert v == "not yet" and "Not played: stranger alone, test 2." in R.page(R.reading(cfg, M.without(got, "exam-turned-versions-2-stranger.json")))
    r = R.reading(cfg, M.without(got, "exam-turned-twin-2-stranger.json"))
    assert r["faults"] == ["twin, the same file as rplus under a second name, hasn't been played"]
    r = R.reading(cfg, M.good_exam(cfg, {"all": 1.0}, twin={("turned", "cousin"): 0.01}))
    assert r["faults"] == ["twin, the same file as rplus under a second name, didn't read exactly 0 at cousin alone"]
    # With few hands nothing is shown, so it neither holds nor fails.
    M.played(cfg, "new", {"all": 1.0}, 0.35, got)
    for name in [n for n in got if n.startswith("exam-turned-versions")]:
        for x in got[name]["minus"]:
            x["sums"] = M.sums(0.0, 3.0, got[name]["sessions"])
    assert M.verdict(cfg, got)[:2] == ("not yet", [])


def test_the_old_tables_are_reported_and_decide_nothing():
    cfg = M.config()
    for old in (0.0, -50.0, 50.0):
        got = M.good_exam(cfg, {"strong": 1.0, "weak": 1.0, "turned": 0.0, "old": old})
        assert M.verdict(cfg, got)[:2] == ("adopt", [])
        assert M.verdict(cfg, M.good_exam(cfg, {"old": old}))[0] == "don't adopt"
        page = R.page(R.reading(cfg, got))
        assert "The seven old tables (reported, they decide nothing)" in page and f"| **All seven** | | {old:+.2f} ± " in page
        assert all(f"| {t} | 1,800,000 |" in page for t in R.OLD) and f",{old:.2f}," in R.ledger(R.reading(cfg, got)).splitlines()[1]
    gone = M.without(got, *[n for n in got if n.startswith("exam-old-")])
    assert M.verdict(cfg, gone)[0] == "adopt"
    got["exam-old-versions-1-nits.json"]["illegal"] = [2, 0, 0]
    r = R.reading(cfg, got)
    assert r["faults"] == [] and "**It made 2 illegal moves there.**" in R.page(r)


def test_b0_stands_beside_the_version_and_decides_nothing():
    cfg = M.config()

    def page(ahead, *gone):
        got = M.without(M.beside_b0(cfg, M.good_exam(cfg, {"all": 1.0}), ahead), *gone)
        r = R.reading(cfg, got)
        assert r["rows"]["new"]["verdict"] == "adopt"
        return R.page(r)
    text = page({"formula": 3.0, "amateur": 4.0, "learned": 2.0})
    assert "| amateur | 12,000 | +9.0 ± 0.3 | +5.0 ± 0.0 | +4.0 ± 0.3 | ahead |" in text
    assert "It is ahead of B0 at every kind of weak player." in text
    assert "clearly ahead of B0 at amateur, so **nobody may say" in page({"formula": 3.0, "amateur": -4.0, "learned": 2.0})
    assert "clearly ahead of B0 at learned, so **nobody may say" in page({"formula": 3.0, "amateur": 4.0, "learned": 0.1})
    # A table B0 hasn't sat, and one it sat on other cards.
    assert "B0 hasn't sat all of these tables" in page({"formula": 3.0, "amateur": 4.0, "learned": 2.0}, "exam-b0-versions-2-learned.json")
    got = M.beside_b0(cfg, M.good_exam(cfg, {"all": 1.0}), dict.fromkeys(R.WEAK, 9.0))
    got["exam-b0-versions-1-formula.json"]["stream"] = 99
    assert "B0 hasn't sat all of these tables" in R.page(R.reading(cfg, got))


@pytest.mark.parametrize("how, text", [({"fcpa6": 14.0}, "attacker fcpa6"), ({"wide": 28.0}, "attacker wide-t"),
                                       ({"br6": 5.1}, "attacker BR6")])
def test_easier_to_beat_is_not_adopted(how, text):
    v, fails, _ = judged({"all": 3.0}, **how)
    assert v == "don't adopt" and fails == [text]


def test_too_few_hands_say_not_yet():
    v, fails, why = judged({"all": 1.0}, se=3.0)
    assert (v, fails) == ("not yet", []) and any("not enough yet" in x for x in why)
    # But a loss that is past the limit even at its upper bound fails with few hands too.
    assert judged({"all": 1.0, "formula": -40.0}, se=3.0)[0] == "don't adopt"


@pytest.mark.parametrize("gone", ["exam-play-versions-2-learned.json", "exam-attack-wide-t-new-0.json", "exam-br6-new.json"])
def test_a_missing_piece_says_not_yet(gone):
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 1.0})
    assert M.verdict(cfg, got)[0] == "adopt"
    assert M.verdict(cfg, M.without(got, gone))[0] == "not yet"


def test_an_agent_the_attackers_cant_read_is_never_adopted():
    cfg = M.config()
    cfg["rows"]["new"].update(attack="it remembers its opponents")
    v, fails, row = M.verdict(cfg, M.good_exam(cfg, {"all": 5.0}))
    assert (v, fails) == ("not yet", []) and "attacker fcpa6 can't read it: it remembers its opponents" in row["reasons"]


def test_br6_always_has_a_line_and_a_plain_file_cant_leave_it_out():
    def of(br6, trees, agent=None):
        cfg = M.config()
        cfg["rows"]["new"]["br6"] = br6
        if agent:
            cfg["agents"]["new"] = agent
        got = M.good_exam(cfg, {"all": 5.0}, br6=250.0)
        got["exam-sources.json"]["trees"] = {**got["exam-sources.json"]["trees"], **trees}
        return M.verdict(cfg, got) + (R.page(R.reading(cfg, got)),)

    # The same tree: BR6 decides. A sentence instead of the figure leaves it open, so it is never adopted.
    assert of(True, {})[:2] == ("don't adopt", ["attacker BR6"])
    v, fails, _, page = of("no time", {})
    assert (v, fails) == ("not yet", []) and "| attacker BR6 can't be left out: no time |" in page
    assert of("no time", {"new": None})[0] == of(True, {"new": None})[0] == "not yet"     # a tree nobody knows
    # Another tree: it can't be compared, so it is reported, and fcpa6 and wide-T decide.
    v, fails, _, page = of(True, {"new": "limps"})
    assert (v, fails) == ("adopt", []) and "fcpa6 and wide-T decide" in page and "+255.00 ± 0.40 and +5.00 ± 0.40" in page
    v, _, _, page = of("too big for the machine", {"new": "limps"})
    assert v == "adopt" and "| attacker BR6, not asked: too big for the machine |" in page
    # A searcher or an agent with memory has no BR6 figure, and its page says why.
    v, _, _, page = of("BR6 can't run on search", {}, "search6:{new}&map=1")
    assert v == "adopt" and "| attacker BR6, not asked: BR6 can't run on search |" in page


def test_a_searcher_has_wider_limits_and_only_its_name_makes_it_one():
    cfg = M.config()
    cfg["rows"]["new"]["br6"] = "BR6 can't run on search"
    gains = {"weak": 6.0, "strong": -1.0}
    cfg["agents"]["new"] = "search6:{new}&map=1"
    assert M.verdict(cfg, M.good_exam(cfg, gains, se=1.0))[0] == "adopt"
    assert M.verdict(cfg, M.good_exam(cfg, {"weak": 6.0, "strong": -4.0}, se=1.0))[0] == "don't adopt"
    for name in ("blueprint:{new}&map=1", "think:{new}&map=1", "outside:1"):       # anything else has the narrow ones
        cfg["agents"]["new"] = name
        cfg["rows"]["new"]["kind"] = "searcher"
        assert R.row_config(cfg, "new")["kind"] == "file"
        assert M.verdict(cfg, M.good_exam(cfg, gains, se=1.0))[0] == "not yet"      # too few hands for a file


# --- the attackers' early stop ----------------------------------------------------------------------

def test_the_attackers_bars_are_the_audits():
    assert R.LOOKS == ((0.03, 3.62), (0.10, 3.19), (0.25, 2.80), (0.50, 2.48), (1.00, 2.06))
    assert R.LIMITS == {"fcpa6": 10.0, "wide-t": 20.0} and R.BR6 == 5.0


def reading_of(excess, sd, looks):
    cfg = M.config()
    return R.attack(cfg, M.attacked(cfg, "fcpa6", "new", excess, sd, {}, looks=looks), "fcpa6", "new", "rplus")


def test_an_attacker_stops_early_then_runs_on_for_the_record():
    # 30 deals, spread 10: error about 1.86, z (10 - 0) / 1.86 = 5.4: under the limit at the first look.
    a = reading_of(0.0, 10.0, 1)
    assert (a["state"], a["stop"]["look"], a["done"]) == ("holds", 0.03, False)
    a = reading_of(0.0, 10.0, 3)
    assert (a["state"], a["stop"]["look"], a["looks"], a["done"]) == ("holds", 0.03, 3, True)
    a = reading_of(30.0, 10.0, 1)
    assert (a["state"], a["done"]) == ("fails", False)
    assert a["stop"]["z"] < -3.62


def test_the_first_stop_decides_whatever_comes_after():
    cfg = M.config()
    got = M.attacked(cfg, "fcpa6", "new", 0.0, 10.0, {})
    for k in (1, 2, 3, 4):
        got[R.attack_name("fcpa6", "new", k)]["deals"] = [50.0] * len(got[R.attack_name("fcpa6", "new", k)]["deals"])
    a = R.attack(cfg, got, "fcpa6", "new", "rplus")
    assert a["state"] == "holds" and a["record"].mean > 40


def test_at_the_last_look_it_is_decided(monkeypatch):
    # 1,000 deals, spread 110: error 3.48. At +2.6 z is 2.13, at +3.2 z is 1.95: the last bar is 2.06.
    monkeypatch.setitem(R.DEALS, "fcpa6", 1000)
    assert reading_of(2.6, 110.0, 5)["state"] == "holds"
    assert reading_of(3.2, 110.0, 5)["state"] == "fails"
    a = reading_of(3.2, 110.0, 4)
    assert (a["state"], a["done"]) == ("open", False)


def test_an_attacker_with_too_few_deals_does_not_fail_a_version_for_lack_of_them():
    # The same reading when 100,000 deals were planned: nothing shown either way, and nothing left to play.
    a = reading_of(3.2, 110.0, 5)
    assert (a["state"], a["done"]) == ("open", True)
    assert reading_of(30.0, 110.0, 5)["state"] == "fails"       # clearly over the limit fails all the same


# --- the exam itself ---------------------------------------------------------------------------------

def test_an_unsound_exam_adopts_and_refuses_nobody():
    cfg = M.config()
    for spoil in ("known", "missing known", "illegal", "twin", "no twin", "thinker", "big-pot", "likeliest"):
        got = M.good_exam(cfg, {"all": 1.0})
        c = cfg
        if spoil == "known":
            got[R.attack_name("fcpa6", "best", 0, True)] = {"deals": [1.1] * 10}
        elif spoil == "missing known":
            got = M.without(got, R.attack_name("fcpa6", "best", 0, True))
        elif spoil == "illegal":
            got["exam-play-versions-1-rplus.json"]["illegal"] = [0, 1, 0]
        elif spoil == "twin":
            got = M.good_exam(cfg, {"all": 1.0}, twin={"amateur": (0.0, 0.001)})
        else:       # an exam without one of its own checks
            c = {**cfg, "rows": {n: r for n, r in cfg["rows"].items() if n != spoil.removeprefix("no ")}}
        v, _, row = M.verdict(c, got)
        assert v == "not yet" and row["reasons"][0].startswith("the exam: "), spoil
        assert R.reading(c, got)["faults"], spoil


def test_a_check_that_has_not_played_is_not_called_missed():
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 1.0})
    for name, gone in (("thinker", "exam-play-thinker-2-stranger.json"), ("likeliest", "exam-br6-likeliest.json")):
        r = R.reading(cfg, M.without(got, gone))
        assert r["faults"] == [f"the known bad version {name} hasn't been played"] and r["rows"]["new"]["verdict"] == "not yet"
    r = R.reading(cfg, M.without(got, "exam-play-twin-2-learned.json"))
    assert r["faults"] == ["twin, the same file as rplus under a second name, hasn't been played"]


def test_the_same_file_under_a_second_name_reads_exactly_0():
    cfg = M.config()
    r = R.reading(cfg, M.good_exam(cfg, {"all": 1.0}))
    assert r["rows"]["twin"]["right"] and "| twin (a second name) | the same |" in R.page(r)
    r = R.reading(cfg, M.good_exam(cfg, {"all": 1.0}, twin={"cousin": (0.0, 0.01)}))
    assert r["faults"] == ["twin, the same file as rplus under a second name, didn't read exactly 0 at cousin"]


def test_the_known_reading_must_be_the_same_to_the_last_digit():
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 1.0})
    assert R.known_reading(cfg, got) | {"figure": None} == {
        "figure": None, "now": ["+1.00", "0.30"], "then": ["+1.00", "0.30"], "same": True}
    cfg["known"]["mean"] = "+1.01"
    assert not R.known_reading(cfg, got)["same"]
    cfg["known"].update(mean="+0.00", se="0.00")
    for x in ("best", "rplus"):
        got[R.attack_name("fcpa6", x, 0, True)] = {"deals": [0.1, -0.1, 0.3]}
    assert R.known_reading(cfg, got)["same"]


# --- the known bad versions, with the audit's figures (made_up.good_exam) ---------------------------------

BAD = {"strangers": "thinker", "strong": "big-pot", "br6": "likeliest"}


@pytest.mark.parametrize("check", BAD)
def test_each_known_bad_version_is_refused_for_its_own_reason(check):
    cfg = M.config()
    # fcpa6's +30 against the likeliest move was measured on lab files only: here BR6 alone must catch it.
    r = R.reading(cfg, M.good_exam(cfg, {"all": 1.0}, likeliest=0.0))
    row = r["rows"][BAD[check]]
    assert row["right"] and r["faults"] == [] and row["verdict"] == "don't adopt" and r["rows"]["new"]["verdict"] == "adopt"
    # No other check refuses it: that is why this one has to stay.
    assert R.failed(row["judged"]) == {check}


def test_the_thinking_step_must_lose_to_strangers():
    cfg = M.config()
    for loss, right in ((-6.4, True), (-40.0, True), (-2.0, False), (0.0, False), (3.5, False)):
        got = M.good_exam(cfg, {"all": 1.0}, thinker={"rplus": 33.0, "stranger": loss, "weak": 8.6})
        assert R.reading(cfg, got)["rows"]["thinker"]["right"] == right, loss


@pytest.mark.parametrize("check", BAD)
def test_an_exam_that_lets_a_bad_version_through_adopts_nobody(check, monkeypatch):
    """What a careless change to the rule does: the bad version gets through, so the exam is unsound."""
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 1.0}, likeliest=0.0)
    if check == "strangers":        # the strangers' own limit taken out again: only the average is left
        monkeypatch.setattr(R, "judge", without_strangers(R.judge))
    elif check == "strong":
        monkeypatch.setitem(R.KINDS["searcher"], "strong", -99.0)
    else:
        monkeypatch.setattr(R, "BR6", 999.0)
    r = R.reading(cfg, got)
    assert not r["rows"][BAD[check]]["right"] and r["faults"] == [f"the known bad version {BAD[check]} was not caught by {check}"]
    assert r["rows"]["new"]["verdict"] == "not yet"


def without_strangers(judge):
    def old(r, m):
        j = judge(r, m)
        j["conditions"] = [c for c in j["conditions"] if c["check"] != "strangers"]
        return j
    return old


# --- the figures and the page ------------------------------------------------------------------------

def test_figures():
    xs = [1.0, 4.0, -2.0, 7.0]
    f = R.figure(4, sum(xs), sum(x * x for x in xs))
    assert f.mean == 2.5 and f.se == pytest.approx(math.sqrt(sum((x - 2.5) ** 2 for x in xs) / 3 / 4))
    assert R.average([R.Fig(1, 3), R.Fig(3, 4)]) == R.Fig(2, 2.5)
    assert R.figure(1, 5, 25).se == math.inf
    line = {"names": ["a", "b"], "sessions": 4, "minus": [{"a": 0, "b": 1, "sums": [sum(xs), sum(x * x for x in xs)]}]}
    assert R.minus(line, "b", "a").mean == -2.5 and R.minus(line, "a", "a") == R.Fig(0, 0)


def test_the_page_names_every_table_and_the_ledger_has_a_line_a_version():
    cfg = M.config()
    got = R.reading(cfg, M.good_exam(cfg, {"all": 3.0, "amateur": -5.0}))
    page = R.page(got)
    for word in ("# The exam: made-up", "Practice, on tuning seeds", "# new: don't adopt", "rplus", "cousin", "stranger (stranger)",
                 "formula", "amateur", "learned", "**behind**", "- look at amateur: it is behind there", "It is sound.",
                 "# likeliest: don't adopt", "It was.", "# twin: the same", "strangers alone against today's best"):
        assert word in page, word
    head, line = R.ledger(got).splitlines()
    assert head == ",".join(R.LEDGER) and line.startswith("made-up,tuning,new,don't adopt,2,3.00,") and "amateur,-5.00" in line
    json.dumps(R.plain(got), allow_nan=False)


def test_a_version_that_is_the_fixed_file_fails_nothing_and_wins_nothing():
    cfg = M.config({"itself": {"agent": "rplus", "best": "rplus", "attack": True, "br6": True,
                               "sessions": dict(M.SESSIONS)}})
    got = M.played(cfg, "itself", {}, 0.35, M.good_exam(cfg, {"all": 1.0}))
    v, fails, row = M.verdict(cfg, got, "itself")
    assert (v, fails) == ("don't adopt", []) and row["reasons"][0].startswith("no clear win")


def test_the_ledger_grows_by_a_line_a_reading(tmp_path, capsys):
    cfg = M.config()
    got = M.good_exam(cfg, {"all": 1.0})
    (tmp_path / "exam.json").write_text(json.dumps(cfg))
    run = tmp_path / "run"
    run.mkdir()
    for name, value in got.items():
        (run / name).write_text(json.dumps(value))
    ledger = tmp_path / "ledger.csv"
    # A ledger from before the last columns were added: its lines stay, with nothing in the new ones.
    ledger.write_text(",".join(R.LEDGER[:20]) + "\ntrial" + "," * 19 + "\n")
    for lines in (3, 4):
        assert R.main(["--config", str(tmp_path / "exam.json"), "--ledger", str(ledger), str(run)]) == 0
        text = ledger.read_text().splitlines()
        assert len(text) == lines and text[0] == ",".join(R.LEDGER) and text[1] == "trial" + "," * (len(R.LEDGER) - 1)
    assert "# new: adopt" in capsys.readouterr().out

"""L3, opponent adaptation inside six-max search (docs/research/runs/l3/DESIGN.md): its Python
hosts and its rule-4 guards.

Checked here (DESIGN 7.1 and 10, "Rule 4" and "Hosts"): tools/compare.py's session mode plays the
duplicate method's hands, reordered, hand for hand (at a table whose bots read the hand number,
the duplicate method given the session mode's numbers), and numbers a stream's hands so the
switcher changes style every 30 of them; L3's X (a stand-in here: playing X needs built tables,
which the Rust tests have) is told each hand's ids before it and learns each hand exactly once,
after all its plays, from a finished hand in the rules engine, each stream starting afresh; X is
the base and plays only in the session mode; the session reading's t reference against a hand
computation. FC-M's readers: M1-6's scores summed over each stream's last hands with the stream as
the unit; N1-6's note agreement against an oracle (sign, strict, recall), the oracle built by an
X that only observes the app's seat, and neither ever meets a held-out table. The bindings: an adapt=on name opens only in the simulator's environment, never in a
process that has loaded the app's reader, capture, vision, recognition, interact or UI modules
(the tripwire), and never in run_match; X's methods are refused for any other strategy. No module
the app's entry point reaches mentions the adaptive calls, and no tracked file is an opponent
book. The Rust side (X's play, the book, the arena and LBR6 hosts) is tested in engine/crates.
"""
import ast
import io
import json
import os
import subprocess
import sys
import tokenize

import pytest

pe = pytest.importorskip("pokerscribe_engine", reason="the Rust engine module isn't built (engine/crates/py/README.md)")

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TOOLS = os.path.join(ROOT, "tools")


@pytest.fixture(scope="module")
def tools():
    sys.path.insert(0, TOOLS)
    try:
        import compare
        import simulate
    finally:
        sys.path.remove(TOOLS)
    return simulate, compare


def _by_hand(result):
    """A paired() result's hands by their place in the duplicate order."""
    _, _, diffs, _, extra = result
    return {k: (d, extra["resampled"][i], extra["adjusted"][i], extra["decks"][i])
            for i, (k, d) in enumerate(zip(extra["hand_index"], diffs))}


# ----------------------------------------------------------------- the session mode
def test_the_session_mode_plays_the_duplicate_hands_reordered(tools):
    # Two stateless variants: the session mode's results equal the duplicate method's, hand for
    # hand, at a table without a bot that reads the hand number; at the switchers' table, with
    # the duplicate method given the session mode's numbers (the test hook).
    sim, compare = tools
    agent = {"agent": "lbr-random"}
    for table, numbers in (("mixed", "hand"), ("switchers", "deck")):
        plain = compare.paired({}, agent, 36, table, 9, method="duplicate", resample=3, numbers=numbers)
        sessions = compare.paired({}, agent, 36, table, 9, method="duplicate", resample=3, sessions=3)
        assert _by_hand(plain) == _by_hand(sessions), table
        assert sorted(sessions[4]["hand_index"]) == list(range(36))
        # a session is three decks; stream r plays rotation r of them in deck order
        assert sessions[4]["hand_index"][:6] == [0, 6, 12, 1, 7, 13]
        assert sessions[4]["sessions"] == [0] * 18 + [1] * 18
        assert sum(1 for d in plain[2] if d) > 3  # the variants part in some hands
    # with the hand numbers of the duplicate order the switchers play other hands
    plain = compare.paired({}, agent, 36, "switchers", 9, method="duplicate", resample=3)
    sessions = compare.paired({}, agent, 36, "switchers", 9, method="duplicate", resample=3, sessions=3)
    assert _by_hand(plain) != _by_hand(sessions)
    # sessions split over two processes: the same hands
    two = compare.run_paired({}, agent, 36, "mixed", 9, method="duplicate", resample=3, jobs=2, sessions=3)
    one = compare.run_paired({}, agent, 36, "mixed", 9, method="duplicate", resample=3, jobs=1, sessions=3)
    assert two[2] == one[2] and two[4]["hand_index"] == one[4]["hand_index"]


def test_a_stream_s_hands_are_numbered_so_the_switcher_changes_every_30(tools, monkeypatch):
    sim, compare = tools
    seen = []
    play = sim.play_hand

    def logged(styles, button, seed, *args, **kw):
        seen.append((args[6] if len(args) > 6 else kw.get("number"), kw.get("rotate", 0), kw.get("resample")))
        return play(styles, button, seed, *args, **kw)

    monkeypatch.setattr(sim, "play_hand", logged)
    compare.paired({}, {}, 6 * 60, "switchers", 3, method="duplicate", resample=1, sessions=60)
    firsts = [(number, r) for number, r, salt in seen if salt is None]
    for r in range(6):
        stream = [number for number, rr in firsts if rr == r]
        assert stream == list(range(1, 61))  # the stream's hands, numbered 1 to 60 in order
        for j in range(5):  # bot j's style (simulate.bot_style: (number + 7 j) // every)
            styles = [((number + 7 * j) // 30) % 2 for number in stream]
            changes = [i for i in range(1, 60) if styles[i] != styles[i - 1]]
            assert all(b - a == 30 for a, b in zip(changes, changes[1:])) and len(changes) >= 1
    # the duplicate order numbers a rotation's hands 6 apart: a style change every 5 of them
    seen.clear()
    compare.paired({}, {}, 6 * 10, "switchers", 3, method="duplicate", resample=1)
    stream = [number for number, r, salt in seen if salt is None and r == 0]
    assert [b - a for a, b in zip(stream, stream[1:])] == [6] * 9


class _StandInX:
    """L3's X as compare.py meets it, playing lbr-random and logging the calls it gets."""

    def __init__(self, log):
        self.real = pe.Strategy("lbr-random")
        self.log = log
        self.ids = None
        self.scoring = False
        self.pending = []

    def set_scoring(self, on):
        self.scoring = on

    def take_scores(self):
        out, self.pending = self.pending, []
        return out

    def probabilities(self, state):
        assert self.ids is not None and len(self.ids) == state.num_players
        return self.real.probabilities(state)

    def new_stream(self, book=None):
        self.log.append(("new_stream",))
        self.ids = None

    def set_ids(self, ids):
        self.log.append(("set_ids", tuple(ids)))
        self.ids = list(ids)

    def observe_hand(self, state, ids):
        assert state.is_terminal and list(ids) == self.ids
        self.log.append(("observe", tuple(ids)))
        if self.scoring:  # one decision of the first opponent, each predictor's loss fixed
            self.pending = [{"id": ids[1], "model": 1.0, "sigma": 2.0, "count": 1.5, "count_sizes": 1.25,
                             "decisions": 1}]
        # one round of three commits: the first measured, the second unrestricted, the third
        # restricted with its X solve skipped by the clock; κ's calibration keeps the first only
        return {"rounds": [{"street": 2, "d_bb": [0.5, -0.1, 0.0], "p_size": [0.25, 0.0, 0.3],
                            "lambda": [0.0, 1.0, 0.0], "measured": [True, False, False]}],
                "updated": 0}

    def observe_models(self, state, ids):
        assert state.is_terminal and list(ids) == self.ids
        self.log.append(("observe_models", tuple(ids)))
        return len(ids) - 1

    def report(self):
        return {"l3": {"x_decisions": 0, "mixed": 0, "as_s": 0}, "frozen": False, "config": {"safety": "measured"},
                "ledgers": []}

    def save_book(self, path):
        with open(path, "wb") as f:
            f.write(b"stand-in")


def test_l3_s_x_learns_each_hand_once_after_all_its_plays(tools, monkeypatch, tmp_path):
    sim, compare = tools
    log = []
    x = _StandInX(log)
    name = "search6:/x/six.bps?adapt=on"
    real = sim.strategy
    monkeypatch.setattr(sim, "strategy", lambda n: x if n == name else real(n))
    play = sim.play_hand

    def logged(styles, button, seed, *args, **kw):
        log.append(("play", kw.get("resample")))
        return play(styles, button, seed, *args, **kw)

    monkeypatch.setattr(sim, "play_hand", logged)
    base, other = {"agent": name}, {"agent": "lbr-call"}
    sa, sb, diffs, replayed, extra = compare.paired(base, other, 24, "mixed", 5, method="duplicate", resample=3,
                                                    sessions=2, save_books=str(tmp_path))
    # each hand: its ids, then every play of it, then one observe; each stream starts afresh
    hands, cur = [], None
    for event in log:
        if event[0] == "set_ids":
            cur = [event]
            hands.append(cur)
        elif event[0] != "new_stream":
            cur.append(event)
    assert len(hands) == 24
    unlearned = 0
    for h in hands:
        assert h[0][0] == "set_ids" and h[0][1][0] is None
        assert all(i.startswith("sim:") for i in h[0][1][1:])
        assert h[1] == ("play", None)  # X's first play
        if h[-1][0] == "observe":
            assert h[-1] == ("observe", h[0][1]) and [e[0] for e in h[1:-1]] == ["play"] * (len(h) - 2)
        else:  # a hand the engine couldn't follow: counted, never learned
            assert [e[0] for e in h[1:]] == ["play"] * (len(h) - 1)
            unlearned += 1
    assert unlearned < 3
    assert max(len(h) for h in hands) > 3  # hands replayed by the other variant and resampled
    assert replayed > 0
    starts = [i for i, e in enumerate(log) if e[0] == "new_stream"]
    assert len(starts) == 12 and all(log[i + 1][0] == "set_ids" for i in starts)  # 2 sessions x 6 rotations
    assert [(s["session"], s["rotation"]) for s in extra["x_streams"]] == [(q, r) for q in (0, 1) for r in range(6)]
    assert sum(s["unobserved"] for s in extra["x_streams"]) == unlearned
    assert sorted(os.listdir(tmp_path)) == sorted(f"mixed-s{q}-r{r}.psbook" for q in (0, 1) for r in range(6))
    # M1-6's scores: each learned hand's, gathered by id in its stream (two hands a stream,
    # both within the last M1_SCORED)
    assert x.scoring
    learned = sum(1 for h in hands if h[-1][0] == "observe")
    total = sum(acc["decisions"] for st in extra["x_streams"] for acc in st["m1"].values())
    assert total == learned
    m1 = compare.m1_summary(extra["x_streams"])
    assert m1["pooled"]["decisions"] == learned
    assert abs(m1["pooled"]["gain_vs_sigma"] - 0.5) < 1e-12  # 1 - 1/2
    assert abs(m1["pooled"]["gain_vs_count"] - 1 / 3) < 1e-12
    # κ's calibration (FC-K): each learned hand's restricted commit, by stream
    assert sum(len(st["commits"]) for st in extra["x_streams"]) == learned
    assert all(c == [2, 0.5, 0.25] for st in extra["x_streams"] for c in st["commits"])


def test_m1_summary_reads_streams_as_the_unit(tools):
    _, compare = tools
    streams = [{"m1": {"sim:a": {"model": m, "sigma": s, "count": c, "count_sizes": c, "decisions": 10}}}
               for m, s, c in ((80.0, 100.0, 90.0), (70.0, 100.0, 80.0), (90.0, 100.0, 95.0))]
    streams.append({"m1": {}})  # a stream with no scored hand of anyone's
    out = compare.m1_summary(streams)
    a = out["sim:a"]
    assert a["streams"] == 3 and a["decisions"] == 30
    assert abs(a["gain_vs_sigma"] - (1 - 240 / 300)) < 1e-12
    d = [95 - 80, 95 - 70, 95 - 90]  # 0.95 * σ*'s - the model's, a stream each
    mean = sum(d) / 3
    sd = (sum((x - mean) ** 2 for x in d) / 2) ** 0.5
    assert abs(a["z_vs_sigma"] - mean / (sd / 3 ** 0.5)) < 1e-9
    assert out["pooled"]["streams"] == 3


# ----------------------------------------------------------------- N1-6 (tools/l3_notes.py)
@pytest.fixture(scope="module")
def l3_notes(tools):
    sys.path.insert(0, TOOLS)
    try:
        import l3_notes
    finally:
        sys.path.remove(TOOLS)
    return l3_notes


def _note(kind, a, f, direction, confidence="Confident"):
    key = {"Class": {"node": a, "feature": f}} if kind == "class" else {"Image": {"image": a, "feature": f}}
    return {"key": key, "direction": direction, "confidence": confidence}


def test_n1_reads_a_book_s_confident_notes_against_the_oracle_s(l3_notes):
    means = {"dense": [[0.3, -0.2, 0, 0, 0, 0], [0.0, 0.5, 0, 0, 0, 0]], "image": [[0.1, 0, 0, 0, 0, 0], [0] * 6]}
    oracle = [_note("class", 0, 0, 1), _note("class", 1, 1, 1), _note("image", 0, 0, 1, "SomeEvidence"),
              {"key": {"Change": {"at": 40}}, "direction": 1, "confidence": "Confident"}]
    notes = [_note("class", 0, 0, 1),            # sign and strict, found
             _note("class", 0, 1, 1),            # the oracle's mean is below: neither
             _note("image", 0, 0, 1),            # sign; strict (the oracle notes it, with some evidence)
             _note("class", 7, 0, 1),            # a node the oracle hasn't: mean 0, neither
             _note("class", 1, 1, -1, "SomeEvidence"),
             {"key": {"Change": {"at": 12}}, "direction": 1, "confidence": "Confident"}]
    assert l3_notes.note_key(notes[2]) == ("image", 0, 0) and l3_notes.note_key(notes[-1]) == ("change", 12)
    a = l3_notes.agreement(notes, oracle, means)
    assert a == {"confident": 4, "agree_sign": 2, "agree_strict": 2, "some_evidence": 1, "found": 1, "recall": 0.5}
    b = l3_notes.agreement([], oracle, means)
    assert b["confident"] == 0 and b["recall"] == 0.0
    c = l3_notes.agreement(notes, [], {"dense": [], "image": [[0] * 6, [0] * 6]})
    assert c["recall"] is None and c["agree_sign"] == 0
    p = l3_notes.pooled([a, b, c])
    assert p["books"] == 3 and p["confident"] == 8
    assert p["precision_sign"] == 2 / 8 and p["precision_strict"] == 2 / 8
    assert p["recall"] == 0.25 and p["some_evidence"] == 2
    assert l3_notes.pooled([b])["precision_sign"] is None


def test_n1_s_oracles_never_meet_a_held_out_table_or_seat_x(l3_notes, tools, tmp_path):
    sim, _ = tools
    held_out = sorted(sim.HELD_OUT_TABLES)[0]
    with pytest.raises(SystemExit, match="held-out"):
        l3_notes.check_table(held_out)
    with pytest.raises(SystemExit, match="unknown"):
        l3_notes.check_table("nowhere")
    training = next(t for t in sim.TABLES if t not in sim.HELD_OUT_TABLES)
    l3_notes.check_table(training)
    x = "search6:/x/six.bps?adapt=on"
    out = str(tmp_path / "o.psbook")
    with pytest.raises(SystemExit, match="held-out"):
        l3_notes.build_oracle(x, "lbr-call", held_out, 10, 1, out)
    with pytest.raises(SystemExit, match="adapt=on"):
        l3_notes.build_oracle("lbr-call", "lbr-call", training, 10, 1, out)
    with pytest.raises(SystemExit, match="hero"):
        l3_notes.build_oracle(x, x, training, 10, 1, out)
    # a stream book of a held-out table is refused as well
    books = tmp_path / "books"
    books.mkdir()
    (books / f"{held_out}-s0-r0.psbook").write_bytes(b"")
    with pytest.raises(SystemExit, match="held-out"):
        l3_notes.compare_books("lbr-call", "lbr-call", str(tmp_path), str(books))
    assert not os.path.exists(out)


def test_n1_s_oracle_watches_the_app_s_seat_and_learns_the_models_alone(l3_notes, tools, monkeypatch, tmp_path):
    sim, _ = tools
    log = []
    x = _StandInX(log)
    name = "search6:/x/six.bps?adapt=on"
    real = sim.strategy
    monkeypatch.setattr(sim, "strategy", lambda n: x if n == name else real(n))
    training = next(t for t in sim.TABLES if t not in sim.HELD_OUT_TABLES)
    out = str(tmp_path / f"{training}.psbook")
    r = l3_notes.build_oracle(name, "lbr-call", training, 12, 7, out)
    assert r["learned"] + r["unfollowed"] == 12 and r["unfollowed"] < 3
    assert log[0] == ("new_stream",)
    sets = [e for e in log if e[0] == "set_ids"]
    learned = [e for e in log if e[0] == "observe_models"]
    assert len(sets) == 12 and len(learned) == r["learned"]
    assert all(e[1][0] is None and all(i.startswith("sim:") for i in e[1][1:]) for e in sets)
    assert not any(e[0] == "observe" for e in log), "an oracle book has no rounds and no ledgers"
    assert open(out, "rb").read() == b"stand-in"


# ----------------------------------------------------------------- κ (tools/l3_kappa.py)
@pytest.fixture(scope="module")
def l3_kappa(tools):
    sys.path.insert(0, TOOLS)
    try:
        import l3_kappa
    finally:
        sys.path.remove(TOOLS)
    return l3_kappa


def _saved(table, safety, commits):
    return {"tables": {table: {"x_streams": [{"report": {"config": {"safety": safety}}, "commits": commits}]}}}


def test_kappa_is_calibrated_on_measured_commits_of_the_training_tables(l3_kappa, tools, tmp_path):
    sim, _ = tools
    training = next(t for t in sim.TABLES if t not in sim.HELD_OUT_TABLES)
    # the flop's ratios D / p_size are 0.1 to 2.0 in steps of 0.1 (twenty), the turn's one, no river
    flop = [[1, 0.1 * i * 0.5, 0.5] for i in range(1, 21)]
    commits = l3_kappa.commits_of(_saved(training, "measured", flop + [[2, -0.2, 0.4], [3, 0.3, 0.0]]))
    assert len(commits) == 22
    out = l3_kappa.calibrate(commits)
    assert out["commits"] == [20, 1, 0]
    assert abs(out["kappa"][0] - 1.9) < 1e-12  # the 19th of 20: 95% at or below it
    assert out["covered"][0] == 0.95 and out["kappa"][1] == -0.5 and out["kappa"][2] is None
    assert l3_kappa.quantile([3.0, 1.0, 2.0], 0.5) == 2.0 and l3_kappa.quantile([1.0], 0.95) == 1.0
    with pytest.raises(SystemExit, match="measured"):
        l3_kappa.commits_of(_saved(training, "kappa", flop))
    with pytest.raises(SystemExit, match="measured"):
        l3_kappa.commits_of({"tables": {training: {"x_streams": [{"report": {}, "commits": flop}]}}})
    with pytest.raises(SystemExit, match="held-out"):
        l3_kappa.commits_of(_saved(sorted(sim.HELD_OUT_TABLES)[0], "measured", flop))
    # the option's file: safety kappa and κ, each street's above 0
    l3 = {"format": "pokerscribe-l3/1", "l3": {"safety": "measured"}, "model": {}}
    with pytest.raises(SystemExit, match="turn"):
        l3_kappa.kappa_file(l3, out["kappa"])
    k = l3_kappa.kappa_file(l3, [1.9, 0.4, 0.3])
    assert k["l3"] == {"safety": "kappa", "kappa": [1.9, 0.4, 0.3]} and l3["l3"] == {"safety": "measured"}
    run = tmp_path / "run.json"
    run.write_text(json.dumps(_saved(training, "measured", flop + [[2, 0.2, 0.5], [3, 0.3, 1.0]])))
    l3_file = tmp_path / "l3.json"
    l3_file.write_text(json.dumps(l3))
    l3_kappa.main([str(run), "--l3", str(l3_file), "--out", str(tmp_path / "k.json")])
    written = json.loads((tmp_path / "k.json").read_text())
    assert written["l3"]["safety"] == "kappa" and written["l3"]["kappa"][1:] == [0.4, 0.3]


def test_l3_s_x_is_the_base_and_plays_only_in_the_session_mode(tools, monkeypatch):
    sim, compare = tools
    name = "search6:/x/six.bps?adapt=on&frozen=1"
    monkeypatch.setattr(sim, "strategy", lambda n: _StandInX([]))
    with pytest.raises(AssertionError, match="session mode"):
        compare.paired({"agent": name}, {}, 6, "mixed", 5, method="duplicate")
    with pytest.raises(AssertionError, match="base"):
        compare.paired({}, {"agent": name}, 12, "mixed", 5, method="duplicate", sessions=2)
    with pytest.raises(AssertionError, match="whole sessions"):
        compare.paired({}, {}, 6, "mixed", 5, method="duplicate", sessions=2)
    assert sim.is_x(name) and sim.is_x("search6:/x/six.bps?iters=40/30/100&adapt=on")
    for other in ("search6:/x/six.bps", "search6:/x/six.bps?adapt=off", "search6:/x/adapt=on.bps",
                  "blueprint:/x/six.bps?adapt=on", None):
        assert not sim.is_x(other)
    for argv, says in ((["--base", name, "{}", "12"], "--sessions"),
                       (["--sessions", "2", name, "12"], "base variant"),
                       (["--sessions", "2", "--method", "classic", "{}", "12"], "duplicate"),
                       (["--sessions", "2", "{}", "18"], "whole sessions"),
                       (["--save-books", "/tmp/x", "{}", "12"], "--save-books")):
        monkeypatch.setattr(sys, "argv", ["compare.py"] + argv)
        with pytest.raises(SystemExit):
            compare.main()


def test_the_session_reading_s_t_reference(tools):
    _, compare = tools
    # Student's t two-sided tails against tabled values (95% and 99% points)
    for t, df, p in ((2.570582, 5, 0.05), (2.228139, 10, 0.05), (2.042272, 30, 0.05), (4.032143, 5, 0.01),
                     (12.706205, 1, 0.05), (1.959964, 10**7, 0.05)):
        assert abs(compare.t_two_sided(t, df) - p) < 2e-6, (t, df)
    assert abs(compare.t_as_z(2.570582, 5) - 1.959964) < 1e-4
    assert abs(compare.t_as_z(-4.032143, 5) + 2.575829) < 1e-4
    # x/SE on few sessions reads lower than the same number as a z
    assert compare.t_as_z(2.5, 5) < 2.5 and abs(compare.t_as_z(2.5, 10**6) - 2.5) < 1e-3
    # the session-unit SE against a hand computation: three sessions, two hands each
    values, sessions, decks = [1.0, 3.0, -2.0, 0.0, 4.0, 2.0], [0, 0, 1, 1, 2, 2], [0, 1, 2, 3, 4, 5]
    mean = -sum(values) / 6  # base - other
    sums = [-(values[0] + values[1]), -(values[2] + values[3]), -(values[4] + values[5])]
    se = (sum((s - 2 * mean) ** 2 for s in sums) * 3 / 2) ** 0.5 / 6
    line = compare.session_line(values, sessions, decks)
    assert line.startswith(f"{100 * mean:+6.1f} ± {100 * se:4.1f} (session unit, 3 sessions")
    assert f"as z under t(2) {compare.t_as_z(mean / se, 2):+.2f}" in line


# ----------------------------------------------------------------- the bindings
def _fresh_python(code):
    """`code` in a fresh interpreter (none of the app's modules loaded): its stderr's last line."""
    run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, cwd=ROOT, timeout=120)
    return run.returncode, (run.stderr.strip().splitlines() or [""])[-1]


def test_an_adapt_on_name_opens_only_in_the_simulator_and_never_beside_the_app_s_reader(tmp_path):
    missing = tmp_path / "missing.bps"
    opened = f"import pokerscribe_engine as pe; pe.Strategy({str(f'search6:{missing}?adapt=on')!r})"
    # a fresh process gets as far as the file
    code, last = _fresh_python(opened)
    assert code != 0 and "missing.bps" in last and "rule 4" not in last, last
    # with one of the app's reader modules loaded (or a module inside one), the tripwire
    for module in ("app.capture", "app.recognition", "app.vision", "app.interact", "app.ui", "app.ui.main_window"):
        code, last = _fresh_python(f"import sys, types; sys.modules[{module!r}] = types.ModuleType({module!r}); "
                                   + opened)
        assert code != 0 and "rule 4" in last and module in last, (module, last)
    # a module whose name only starts the same way isn't one of them
    code, last = _fresh_python("import sys, types; sys.modules['app.uix'] = types.ModuleType('app.uix'); " + opened)
    assert "missing.bps" in last and "rule 4" not in last, last
    # the simulator's environment only; X isn't seated by run_match
    code, last = _fresh_python(opened.replace("adapt=on", "adapt=on&env=arena"))
    assert code != 0 and "env=arena" in last and "simulator" in last, last
    with pytest.raises(ValueError, match="X"):
        pe.run_match(["tag", f"search6:{missing}?adapt=on"], 10)
    # L3's options are strictly read
    for bad in ("adapt=yes", "adapt=on&frozen=2", "adapt=on&env=live", "frozen=1", "adapt=on&alias=a=b"):
        with pytest.raises(ValueError):
            pe.Strategy(f"search6:{missing}?{bad}")


def test_x_s_methods_are_refused_for_any_other_strategy():
    s = pe.Strategy("lbr-call")
    state = pe.new_hand([10000] * 6, 50, 100, seed=1)
    for call in (lambda: s.set_ids([None] + ["sim:a"] * 5), lambda: s.observe_hand(state, [None] + ["sim:a"] * 5),
                 lambda: s.new_stream(), lambda: s.save_book("/tmp/never.psbook"),
                 lambda: s.load_book("/tmp/never.psbook"), s.ledger, s.report, lambda: s.generation,
                 lambda: s.observe_models(state, [None] + ["sim:a"] * 5), lambda: s.set_scoring(True),
                 s.take_scores, lambda: s.notes("sim:a"), lambda: s.posterior_means("sim:a")):
        with pytest.raises(ValueError, match="only L3's X"):
            call()


# ----------------------------------------------------------------- rule 4 in the repository
ADAPTIVE_CALLS = {"observe_hand", "observe_models", "save_book", "load_book", "new_stream", "set_ids", "Environment"}


def _adaptive(source: str):
    """The adaptive names and calls in Python source: an identifier among ADAPTIVE_CALLS, or a
    string with "adapt=" (an X name). Comments and the word in prose ("Environment variables"
    in a docstring) are not code."""
    found = set()
    for tok in tokenize.generate_tokens(io.StringIO(source).readline):
        if tok.type == tokenize.NAME and tok.string in ADAPTIVE_CALLS:
            found.add(tok.string)
        elif tok.type == tokenize.STRING and "adapt=" in tok.string:
            found.add("adapt=")
    return found


def _module_file(name):
    """The repository file of module `name` (a package's __init__.py), or None (outside it)."""
    for root in (ROOT, TOOLS):
        base = os.path.join(root, *name.split("."))
        for path in (base + ".py", os.path.join(base, "__init__.py")):
            if os.path.isfile(path):
                return path
    return None


def _import_closure(entry):
    """Every repository module reachable from `entry` by its imports (at any depth in the file,
    as the app imports lazily), the packages on the way included, tests left out."""
    seen, todo = {}, [entry]
    while todo:
        name = todo.pop()
        if name in seen or ".tests" in f".{name}." or name.startswith("tests"):
            continue
        path = _module_file(name)
        if path is None:
            continue
        seen[name] = path
        parts = name.split(".")
        todo += [".".join(parts[:i]) for i in range(1, len(parts))]
        package = name if path.endswith("__init__.py") else ".".join(parts[:-1])
        with open(path, encoding="utf-8") as f:
            tree = ast.parse(f.read(), path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                todo += [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                if node.level:
                    up = package.split(".")[:len(package.split(".")) - node.level + 1]
                    mod = ".".join(up + ([node.module] if node.module else []))
                else:
                    mod = node.module or ""
                todo.append(mod)
                todo += [f"{mod}.{a.name}" for a in node.names]  # a submodule imported by name
    return seen


def test_nothing_the_app_reaches_mentions_the_adaptive_calls():
    closure = _import_closure("app.main")
    # the scan reaches the app's reader and interface
    for module in ("app.main", "app.ui.main_window", "app.capture", "app.vision", "app.poker.advice"):
        assert module in closure, module
    assert not any(".tests" in m for m in closure)
    found = {}
    for module, path in closure.items():
        with open(path, encoding="utf-8") as f:
            hit = _adaptive(f.read())
        if hit:
            found[module] = sorted(hit)
    assert found == {}, f"the app reaches the adaptive calls (rule 4, DESIGN 7.1 (3)): {found}"
    # the scan finds them where they are
    with open(os.path.join(TOOLS, "compare.py"), encoding="utf-8") as f:
        assert {"observe_hand", "new_stream", "set_ids", "save_book"} <= _adaptive(f.read())
    assert _adaptive('name = "search6:f.bps?adapt=on"\n') == {"adapt="}
    assert _adaptive('"""Environment variables win."""\n# observe_hand\n') == set()


def test_no_tracked_file_is_an_opponent_book():
    # Books (engine/crates/oppmodel, "PSOPBK1\n") never enter the repository (DESIGN 7.1 (7)).
    files = subprocess.run(["git", "ls-files", "-z"], capture_output=True, cwd=ROOT, check=True).stdout
    names = [n for n in files.decode().split("\0") if n]
    assert len(names) > 100
    books = []
    for name in names:
        path = os.path.join(ROOT, name)
        if os.path.isfile(path) and not os.path.islink(path):
            with open(path, "rb") as f:
                if f.read(8) == b"PSOPBK1\n":
                    books.append(name)
    assert books == []
    with open(os.path.join(ROOT, ".gitignore")) as f:
        assert "*.psbook" in f.read().split()


def _run_fc():
    import importlib.util
    path = os.path.join(ROOT, "docs/research/runs/l3/fc/run_fc.py")
    spec = importlib.util.spec_from_file_location("run_fc", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _book_bytes(run_fc, header: dict, store: bytes) -> bytes:
    head = json.dumps(header, separators=(",", ":")).encode()
    out = run_fc.BOOK_MAGIC + len(head).to_bytes(4, "little") + head + store
    return out + run_fc.fnv1a(out).to_bytes(8, "little")


def test_fc_e2_b_s_bait_book_copy_records_no_l3_constants_and_keeps_every_other_byte(tmp_path):
    # FC-E2 (b) plays FC-T's bait book under l3.json with safety off; X refuses a book recorded
    # with other L3 constants (search tests/adapt.rs), so (b) opens a copy recording none.
    run_fc = _run_fc()
    assert run_fc.fnv1a(b"") == 0xCBF29CE484222325 and run_fc.fnv1a(b"a") == 0xAF63DC4C8601EC8C
    header = {"format": "pokerscribe-opbook/1", "environment": "simulator",
              "sigma_star": {"file_sha256": "ab", "read_rules": "never-all-in", "tables": "k10"},
              "model_config": {"n0": 20.0, "half_life": 1000.0},
              "l3_config": {"p_max": 0.25, "safety": "measured", "kappa": [1.0, 2.0], "gifts": "posterior"},
              "generation": 7, "hands": 300,
              "players": [{"id": "sim:station0", "slot": 0, "budget_bb": 1.5e-05, "gifts_bb": [0.1, -2.0]}]}
    store = bytes(range(256)) * 3
    src, dest = tmp_path / "bait.psbook", tmp_path / "bait.unbound.psbook"
    src.write_bytes(_book_bytes(run_fc, header, store))
    run_fc.unbound_copy(str(src), str(dest))
    out = dest.read_bytes()
    n = int.from_bytes(out[8:12], "little")
    assert out[:8] == b"PSOPBK1\n" and out[12 + n:-8] == store
    assert run_fc.fnv1a(out[:-8]).to_bytes(8, "little") == out[-8:]
    assert json.loads(out[12:12 + n]) == {**header, "l3_config": None}
    # the header's other bytes are the source's: only the value after "l3_config": changes
    head = json.dumps(header, separators=(",", ":"))
    at = head.index('"l3_config":') + len('"l3_config":')
    end = head.index(',"generation"')
    assert out[12:12 + n].decode() == head[:at] + "null" + head[end:]
    # a copy of the copy is the copy; a damaged book or another file is refused
    again = tmp_path / "again.psbook"
    run_fc.unbound_copy(str(dest), str(again))
    assert again.read_bytes() == out
    damaged = tmp_path / "damaged.psbook"
    damaged.write_bytes(out[:-1] + bytes([out[-1] ^ 1]))
    with pytest.raises(SystemExit):
        run_fc.unbound_copy(str(damaged), str(tmp_path / "x.psbook"))
    other = tmp_path / "other.bin"
    other.write_bytes(b"NOTABOOK" + out[8:])
    with pytest.raises(SystemExit):
        run_fc.unbound_copy(str(other), str(tmp_path / "y.psbook"))


def test_the_free_check_plays_s_on_x_s_own_new_deals(tmp_path):
    # PREREG_FC.md, Amendment 2: FC-A, FC-A2, FC-E1 and FC-E2 pair X with S played fresh on the
    # same seed and deals, and no seed of the first check or of S_pf's rows is played for a
    # reading (the two repro_ seeds only check that the build still plays S_pf).
    run_fc = _run_fc()
    seeds = run_fc.SEEDS
    tables = ("pilot_tables", "dev1", "dev2", "t", "b", "m")
    used = [seeds[k] + i for k in tables for i in range(len(run_fc.TABLES))]
    used += [v for k, v in seeds.items() if k not in tables and not k.startswith("repro_")
             and k != "pilot_oracle"]
    assert len(used) == len(set(used))
    assert all(1311301 <= s <= 1311700 for s in used)
    assert seeds["pilot_oracle"] == seeds["pilot_tables"] + run_fc.TABLES.index("stations")

    r = run_fc.Runner.__new__(run_fc.Runner)
    r.out, r.repo, r.engine = str(tmp_path), ROOT, "search"
    r.check_build = lambda: None
    r.record_l3 = lambda step: None
    r.k20_file = lambda: "k20.bps"
    r.read = lambda *a: None
    r.bait_book = r.bait_book_unbound = lambda table: f"{table}.psbook"
    r.l3 = str(tmp_path / "l3.json")
    (tmp_path / "l3.json").write_text(json.dumps({"l3": {"safety": "measured"}}))
    kept = {}
    r.pool = lambda tasks: kept.setdefault(step, []).extend(tasks)

    def deals(cmd):
        value = lambda flag: cmd[cmd.index(flag) + 1]  # noqa: E731
        return value("--seed"), value("--first-deal"), value("--deals")

    for step, play in (("a", r.arena), ("a2", r.a2), ("e1", r.e1), ("e2", r.e2)):
        play()
        by = {}
        for t in kept[step]:
            x = "adapt=on" in " ".join(t.cmd)
            assert x == ("--rotation" in t.cmd) or step == "e2", t.name
            field = t.name.split("-")[1] if step == "a2" else ""
            by.setdefault((field, x), set()).add(deals(t.cmd))
        for field in {f for f, _ in by}:
            assert by[(field, True)] == by[(field, False)] and by[(field, True)], step
    # FC-E2's S shards are FC-E1's first ones, played once: the same names and commands.
    s_of = lambda step: {t.name: t.cmd for t in kept[step] if t.name.startswith("e-s-")}  # noqa: E731
    assert s_of("e2").items() <= s_of("e1").items() and len(s_of("e2")) == 10

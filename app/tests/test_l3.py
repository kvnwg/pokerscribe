"""L3, opponent adaptation inside six-max search (docs/research/runs/l3/DESIGN.md): its Python
hosts and its rule-4 guards.

Checked here (DESIGN 7.1 and 10, "Rule 4" and "Hosts"): tools/compare.py's session mode plays the
duplicate method's hands, reordered, hand for hand (at a table whose bots read the hand number,
the duplicate method given the session mode's numbers), and numbers a stream's hands so the
switcher changes style every 30 of them; L3's X (a stand-in here: playing X needs built tables,
which the Rust tests have) is told each hand's ids before it and learns each hand exactly once,
after all its plays, from a finished hand in the rules engine, each stream starting afresh; X is
the base and plays only in the session mode; the session reading's t reference against a hand
computation. The bindings: an adapt=on name opens only in the simulator's environment, never in a
process that has loaded the app's reader, capture, vision, recognition, interact or UI modules
(the tripwire), and never in run_match; X's methods are refused for any other strategy. No module
the app's entry point reaches mentions the adaptive calls, and no tracked file is an opponent
book. The Rust side (X's play, the book, the arena and LBR6 hosts) is tested in engine/crates.
"""
import ast
import io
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
        return {"rounds": [], "updated": 0}

    def report(self):
        return {"l3": {"x_decisions": 0, "mixed": 0, "as_s": 0}, "frozen": False, "ledgers": []}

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
                 lambda: s.load_book("/tmp/never.psbook"), s.ledger, s.report, lambda: s.generation):
        with pytest.raises(ValueError, match="only L3's X"):
            call()


# ----------------------------------------------------------------- rule 4 in the repository
ADAPTIVE_CALLS = {"observe_hand", "save_book", "load_book", "new_stream", "set_ids", "Environment"}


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

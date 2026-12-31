"""The table against our bots (app/play). The window itself is driven in processes of its own (play_window_probe.py):
the engine refuses the table beside the app's screen reader, and other tests here load it."""
import json
import os
import random
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from app.play import bots, hands, screen, words
from app.play.prefs import Prefs
from app.play.score import Score, error, per_100, signed, with_error

ROOT = Path(__file__).resolve().parents[2]
WINDOWS = sys.platform.startswith("win")
MISSING = "the Rust engine module isn't built (engine/crates/py/README.md)"


def probe(what, *more):
    run = subprocess.run([sys.executable, str(ROOT / "app" / "tests" / "play_window_probe.py"), what, *more],
                         cwd=ROOT, capture_output=True, text=True, timeout=600)
    assert run.returncode == 0, run.stdout[-2000:] + run.stderr[-4000:]
    return json.loads(run.stdout.splitlines()[-1])


# ----- the window -----

def test_a_robot_plays_300_hands_with_the_windows_own_buttons():
    """Buttons, quick sizes, the slider, the field and the keys; the chips add up in every picture (the probe checks);
    and the hands it saved are read by our own reader and played again by PokerKit, to the same chips."""
    pytest.importorskip("pokerscribe_engine", reason=MISSING)
    out = probe("robot", "--hands", "300")
    assert out["hands"] == 300 and out["moves"] > 300
    assert 10 <= out["asked"] == out["marked"] <= 30
    read_back(Path(out["file"]), 300, out["marked"])


def read_back(path, count, marked):
    pytest.importorskip("pokerkit")
    from pokerkit import HandHistory

    from tools.phh.reader import iter_file
    from tools.phh.replay import hand_decisions

    raws = list(iter_file(str(path), str(path.parent)))
    assert len(raws) == count and sum(raw.data["_asked_our_bot"] for raw in raws) == marked
    for raw in raws:
        assert raw.error is None
        moves = sum(bool(re.match(r"p\d (f|cc|cbr)", a)) for a in raw.data["actions"])
        records, info = hand_decisions(raw)
        assert info["status"] == "ok" and len(records) == moves, info
        *_, last = HandHistory(**HandHistory._filter_non_fields(**raw.data))
        assert not last.status and list(last.stacks) == raw.data["finishing_stacks"]
        assert set(raw.data["players"]) == {"You", "Bot 1", "Bot 2", "Bot 3", "Bot 4", "Bot 5"}


@pytest.mark.parametrize("font", [None, *(("Verdana", "Courier New") if WINDOWS else ("DejaVu Sans", "DejaVu Sans Mono"))])
def test_nothing_is_cut_off_and_nothing_overlaps(font):
    """With this computer's own letters and with two much wider ones: every computer draws with others."""
    pytest.importorskip("pokerscribe_engine", reason=MISSING)
    out = probe("layout", *(["--font", font] if font else []))
    assert out["checked"] > 1000 and out["font"] == (font or out["font"])


def test_the_window_fits_the_screen():
    """On Windows the smallest table can be higher than the screen; then everything is drawn smaller. Elsewhere it opens as ever."""
    assert screen.smaller(1920, 1032, 96) is None and screen.smaller(2560, 1392, 144) is None
    assert screen.smaller(1920, 1032, 144) == 0.9  # a laptop at 150%
    assert screen.smaller(1366, 728, 96) == 0.95   # a small one at 100%
    pytest.importorskip("pokerscribe_engine", reason=MISSING)
    out = probe("screen")
    if WINDOWS:
        (left, top, right, bottom), room = out["window"], out["room"]
        assert room[0] - 10 <= left and room[1] <= top and right <= room[2] + 10 and bottom <= room[3] + 10, out  # its frame has unseen edges
    else:
        assert out["size"] == [1280, 800] and out["scale"] is None


def test_without_a_strategy_file_the_window_says_how_to_get_one():
    pytest.importorskip("pokerscribe_engine", reason=MISSING)
    out = probe("no-file")
    assert out["lineup"] in bots.WEAK and out["shown"] and not out["problems"]
    assert out["enabled"] == [not x.needs_file for x in bots.LINEUPS]
    assert bots.MAKE in out["says"] and str(Path("/nowhere/x.bps")) in out["wrong file"] and bots.MAKE in out["wrong file"]
    assert (ROOT / bots.MAKE.split()[0]).is_file()


@pytest.mark.parametrize("engine", ["no-engine", "old-engine"])
def test_without_the_engine_the_window_says_how_to_build_it(engine):
    """An engine from before the last word in our bots' names is as good as none."""
    out = probe(engine)
    assert out["game"] and not out["button"]
    assert out["says"].endswith("  " + bots.ENGINE) and (ROOT / bots.ENGINE).is_file()


def test_everybody_asks_for_the_same_engine():
    """The table, the module and the two scripts that build it: else an old module is taken for good and the table never opens."""
    needed = int(re.search(r"^ENGINE = (\d+)$", (ROOT / "app/play/game.py").read_text(encoding="utf-8"), re.M)[1])
    module = (ROOT / "engine/crates/py/src/lib.rs").read_text(encoding="utf-8")
    assert f"const PLAY_TABLE: u32 = {needed};" in module
    for script, places in (("setup_engine.sh", 2), ("windows.ps1", 3)):
        text = (ROOT / "tools/play" / script).read_text(encoding="utf-8")
        assert text.count(f"import pokerscribe_engine as p; assert p.PLAY_TABLE >= {needed}") == places, script


def test_the_table_never_runs_beside_the_screen_reader():
    """Rule 4: bots that remember a player and a program that reads the screen are never one process."""
    pytest.importorskip("pokerscribe_engine", reason=MISSING)
    out = probe("rule4")
    assert out["loaded"] == [] and len(out["refused"]) == 5


def test_the_main_windows_button_starts_a_program_of_its_own(qapp, tmp_home, monkeypatch):
    from PySide6.QtWidgets import QPushButton

    from app.config import Settings
    from app.ui import main_window

    started = []
    monkeypatch.setattr(main_window.QProcess, "startDetached", staticmethod(lambda *a: (started.append(a) or True, 1)))
    w = main_window.MainWindow(Settings())
    buttons = [b for b in w.findChildren(QPushButton) if b.text() == "Play our bots"]
    assert len(buttons) == 2  # the simple view's and the toolbar's
    for b in buttons:
        b.click()
    assert started == [(sys.executable, ["-m", "app.play"], str(ROOT))] * 2
    w.simple.watch_btn.blockSignals(True)
    w.simple.watch_btn.setCheckable(True)
    w.simple.watch_btn.setChecked(True)
    buttons[0].click()
    assert len(started) == 2 and "Stop watching" in w.status_label.text()
    w.simple.watch_btn.setChecked(False)
    w.close()


def test_play_starts_without_the_rest_of_the_app():
    """./run_mac.sh --play: the reader is never loaded, not even for a moment."""
    code = ("import sys, app.main as m\n"
            "try: m.main(['--play', '--help'])\n"
            "except SystemExit as e: assert not e.code\n"
            "bad = [x for x in sys.modules if x.startswith(('app.ui', 'app.capture', 'app.vision', 'app.recognition', 'app.interact'))]\n"
            "assert not bad, bad")
    run = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=120)
    assert run.returncode == 0 and "--against" in run.stdout, run.stderr


def test_what_the_start_line_names_is_remembered_even_if_the_window_is_never_closed(tmp_path):
    code = ("import os, sys\n"
            "from PySide6.QtWidgets import QApplication\n"
            "QApplication.exec = staticmethod(lambda *a: os._exit(0))\n"  # as if the Terminal were ended
            "from app.play.__main__ import main\n"
            "main(sys.argv[1:])")
    env = {**os.environ, "POKERSCRIBE_HOME": str(tmp_path)}
    for line, now in ((["--against", "amateur", "--bot", "/x/s.bps", "--speed", "at-once"], ("amateur", "/x/s.bps", "at once")),
                      ([], ("amateur", "/x/s.bps", "at once")), (["--bot", ""], ("amateur", "", "at once"))):
        run = subprocess.run([sys.executable, "-c", code, *line], cwd=ROOT, env=env, capture_output=True, text=True, timeout=120)
        assert run.returncode == 0, run.stderr
        kept = json.loads((tmp_path / "play_table.json").read_text(encoding="utf-8"))
        assert (kept["lineup"], kept["strategy"], kept["speed"]) == now


def test_the_windows_scripts_drive_no_other_program():
    """Rule 4. The guard over the whole repository (test_interact.py) reads no .ps1 and no .cmd, so its list is asked here."""
    from app.tests.test_interact import DRIVES_OTHER_PROGRAMS

    for path in (ROOT / "play_windows.cmd", ROOT / "tools" / "play" / "windows.ps1"):
        text = path.read_text(encoding="ascii")
        assert not [x for x in (*DRIVES_OTHER_PROGRAMS, "(?i)SendKeys|WScript|AppActivate|UIAutomation") if re.search(x, text)]
        assert re.findall(r"extern \w+ (\w+)", text) in ([], ["SetThreadExecutionState"])  # keeps the PC awake while the bot is made


def test_the_tables_code_reaches_for_no_network_and_no_other_window():
    for path in (ROOT / "app" / "play").glob("*.py"):
        text = path.read_text(encoding="utf-8")
        for word in ("import socket", "urllib", "requests", "http", "QtNetwork", "grabWindow", "pyautogui", "Quartz", "app.vision",
                     "app.capture", "app.interact", "app.ui"):
            assert word not in text or path.name == "__init__.py", f"{path.name}: {word}"


# ----- who sits there -----

# The council of our best bot from 24 to 30 December 2026: `pays first`, as its frozen pages and the exams of those days hold it.
SAFER = "kinds=GTDR&notes=on&gate=on&hedge=0.3&salt=1&asked=12&set=0&home=seat&pays=0.06&credit=7.5"


def test_the_council_of_the_days_before_is_the_frozen_one():
    """The council itself is the one of 24 December; since the 26th its file reads tiny bets as the owner decided, and there is a mend for big raises."""
    page = lambda name: (ROOT / "docs/research/runs/council" / name).read_text(encoding="utf-8")
    ours = f"council:FILE?tables=DIR&{bots.READ}&map=1&{SAFER}\n"
    assert ours in page("FROZEN_TINY_FIRST.md")
    assert "+tiny-first" in ours and ours.replace("+tiny-first", "") in page("FROZEN_PAYS.md")
    mended = bots.Strategy.of(f"patched:FILE?tables=DIR|MEND?{bots.MEND_FROM}").council.replace(bots.COUNCIL, SAFER) + "\n"
    assert mended in page("FROZEN_BIG_RAISES.md") and mended.replace(f"&patch=MEND?{bots.MEND_FROM}", "") == ours


@pytest.mark.parametrize("text, council, alone", [
    ("/x/s.bps?tables=/t", f"council:/x/s.bps?tables=/t&{bots.READ}&map=1&{bots.COUNCIL}", f"blueprint:/x/s.bps?tables=/t&{bots.READ}&map=1"),
    ("blueprint:/x/s.bps?tables=/t&read=exact", f"council:/x/s.bps?tables=/t&read=exact&map=1&{bots.COUNCIL}", "blueprint:/x/s.bps?tables=/t&read=exact&map=1"),
    ("plcp:/x/o.plcp?tables=/t", f"council:plcp:/x/o.plcp?tables=/t&map=1&{bots.COUNCIL}", "plcp:/x/o.plcp?tables=/t"),
    ("council:/x/s.bps?tables=/t&read=exact&salt=1", "council:/x/s.bps?tables=/t&read=exact&salt=1", "blueprint:/x/s.bps?tables=/t&read=exact&map=1"),
])
def test_a_strategy_is_named_as_everywhere_in_the_engine(text, council, alone):
    s = bots.Strategy.of(text)
    if WINDOWS:  # the same names, with the paths as Windows writes them; a whole council's name stays as it was given
        slashes = lambda name: re.sub(r"/(x/[so]\.\w+|t\b)", lambda m: str(Path(m[0])), name)
        council, alone = council if text.startswith("council:") else slashes(council), slashes(alone)
    assert (s.council, s.alone) == (council, alone)
    assert str(Path("/x/_"))[:-1] in s.problem()


def test_the_mend_for_big_raises_is_played_when_it_lies_beside_the_file(tmp_path):
    """One small file more in the bot's folder: then every form of our bot has it, the council and the search the very same."""
    file, mend = tmp_path / "strategy.bps", tmp_path / bots.MEND
    file.write_bytes(b"")
    plain = bots.Strategy.of(str(file))
    assert plain.mend is None and "patch" not in plain.council + plain.alone + plain.both and plain.problem() is None
    mend.write_bytes(b"")
    s = bots.Strategy.of(str(file))
    with_it = f"{mend}?{bots.MEND_FROM}"
    assert s.alone == f"patched:{plain.alone}|{with_it}" and s.council == plain.council.replace("&map=1", f"&map=1&patch={with_it}")
    assert s.both == f"both:{s.council}|over:{bots.SEARCH}@{s.alone}"
    assert (s.file, s.mend, s.problem()) == (file, mend, None)
    # A whole name is taken as it is, and what was once named is found again.
    assert bots.Strategy.of(plain.council).mend is None and bots.Strategy.of(s.alone).council == bots.Strategy.of(s.council).council == s.council
    assert bots.Strategy.of(s.both).both == s.both and bots.Strategy.of(s.both).alone == s.alone
    mend.unlink()
    assert str(mend) in s.problem()
    # The outside bot's file isn't ours: it never plays with a mend that was made for ours.
    mend.write_bytes(b"")
    assert bots.Strategy.of(f"plcp:{tmp_path / 'o.plcp'}").mend is None


def test_our_best_bot_of_the_26th_passed_the_exam():
    """The candidate of the exam for bots that think: the same council, the same reading and the same thinking; and the frozen page."""
    kit = json.loads((ROOT / "docs/research/runs/exam/thinker/kit/settings-D.json").read_text(encoding="utf-8"))
    passed = kit["searchers"][kit["candidate"]]
    assert (kit["file"], kit["council"], f"read={kit['read']}", passed["search"]) == ("big-tree", SAFER, bots.READ, bots.SEARCH) and "rest" not in passed
    page = (ROOT / "docs/research/runs/exam/thinker/FROZEN_EVERY_STREET.md").read_text(encoding="utf-8")
    ours = f"{bots.READ}&map=1"
    assert f"both:council:FILE?tables=DIR&{ours}&{SAFER}|over:{bots.SEARCH}@blueprint:FILE?tables=DIR&{ours}\n" in page
    assert bots.Strategy.of(f"patched:FILE?tables=DIR|MEND?{bots.MEND_FROM}").both.replace(bots.COUNCIL, SAFER) + "\n" in page
    s = bots.Strategy.of("/x/s.bps?tables=/t")
    assert s.best == s.both and bots.LINEUPS[0].key == "both" == Prefs().lineup and bots.adviser("learned", s) == s.told
    assert s.both == f"both:{s.council}|over:{bots.SEARCH}@{s.alone}"
    assert {c.name for c in bots.table("both", s, random.Random(1))} == {s.both} and bots.adviser("both", s) == s.both
    whole = "both:council:/x/s.bps?read=exact&salt=1|over:streets=river&iters=100@blueprint:/x/s.bps?read=exact"
    s = bots.Strategy.of(whole)
    assert (s.both, s.council) == (whole, "council:/x/s.bps?read=exact&salt=1") and s.alone.endswith("s.bps?read=exact&map=1")
    outside = bots.Strategy.of("plcp:/x/o.plcp?tables=/t")
    assert [bots.can_sit("both", x) for x in (outside, s, None)] == [False, True, False] and bots.can_sit("learned", None)
    assert outside.both == "" and outside.best == bots.adviser("both", outside) == bots.adviser("learned", outside) == outside.council
    with pytest.raises(ValueError, match="ours"):
        bots.table("both", outside, random.Random(1))


def test_our_best_bot_of_the_27th_was_the_new_file_with_the_same_council_and_thinking():
    """The exam it passed, its frozen page and the app hold the same bot; the mend is in the page's first name and wasn't in the exam."""
    kit = json.loads((ROOT / "docs/research/runs/exam/thinker/kit/settings-FIVE.json").read_text(encoding="utf-8"))
    passed = kit["searchers"][kit["candidate"]]
    assert (kit["file"], kit["patch"], kit["council"], f"read={kit['read']}", passed["search"]) == ("five", None, SAFER, bots.READ, bots.SEARCH) and "rest" not in passed
    page = (ROOT / "docs/research/runs/exam/thinker/FROZEN_FIVE.md").read_text(encoding="utf-8")
    ours = f"{bots.READ}&map=1"
    assert f"both:council:FILE?tables=DIR&{ours}&{SAFER}|over:{bots.SEARCH}@blueprint:FILE?tables=DIR&{ours}\n" in page
    assert bots.Strategy.of(f"patched:FILE?tables=DIR|MEND?{bots.MEND_FROM}").both.replace(bots.COUNCIL, SAFER) + "\n" in page
    assert kit["files"]["five"]["sha256"] in page and kit["files"]["five"]["made from"] in page


def test_our_best_bot_since_the_30th_is_the_same_bot_with_the_braver_council():
    """The exam it passed, its frozen page and the app hold the same bot, the mend included; and the exam held it against the one before."""
    kit = json.loads((ROOT / "docs/research/runs/exam/braver/settings.json").read_text(encoding="utf-8"))
    passed = kit["searchers"][kit["candidate"]]
    assert (kit["file"], f"{kit['council']}&{kit['words B']}", f"read={kit['read']}", passed["search"]) == ("five", bots.COUNCIL, bots.READ, bots.SEARCH)
    assert (kit["patch"], f"from={kit['patch from']}", kit["council"]) == ("everybody", bots.MEND_FROM, SAFER.partition("&pays=")[0])
    page = (ROOT / "docs/research/runs/exam/braver/FROZEN_BRAVER.md").read_text(encoding="utf-8")
    assert bots.Strategy.of(f"patched:FILE?tables=DIR|MEND?{bots.MEND_FROM}").both + "\n" in page
    assert kit["files"]["five"]["sha256"] in page and kit["files"]["patch"]["sha256"] in page


def test_where_it_is_the_only_one_of_ours_our_best_bot_is_told_so():
    """The exam it passed, its frozen page and the app hold the same bot. Only the adviser at a table of weak players is told: no chair at any table is, because there it wouldn't be the only one."""
    kit = json.loads((ROOT / "docs/research/runs/exam/told/settings.json").read_text(encoding="utf-8"))
    assert kit["who sits"] == ["next"] and kit["file"] == "five" and kit["patch"] == "everybody"
    s = bots.Strategy.of(f"patched:FILE?tables=DIR|MEND?{bots.MEND_FROM}")
    ours = f"FILE?tables=DIR&read={kit['read']}&map=1"
    name = kit["typed"]["next"]["name"].replace("&{COUNCIL}", "&" + kit["council"]).replace("{SEARCH}", kit["searchers"][kit["candidate"]]["search"])
    name = name.replace("|{MEND}", "|MEND?" + bots.MEND_FROM).replace("&patch={MEND}", f"&patch=MEND?{bots.MEND_FROM}").replace("{FILE}", ours)
    assert s.told == name
    page = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text(encoding="utf-8")
    assert s.told + "\n" in page and kit["files"]["five"]["sha256"] in page and kit["files"]["patch"]["sha256"] in page
    assert "shared=off" in s.told and "shared=off" not in s.both + s.council + s.alone
    for key in bots.BY_KEY:
        assert not any("shared=off" in c.name for k in range(20) for c in bots.table(key, s, random.Random(k)))
        assert (bots.adviser(key, s) == s.told) == (key in bots.WEAK)
    for text in (s.both, s.council, "plcp:/x/o.plcp?tables=/t"):
        assert bots.Strategy.of(text).told == ""


def test_the_home_made_bot_is_found_with_its_card_groups(tmp_path, monkeypatch):
    monkeypatch.setenv("POKERSCRIBE_HOME", str(tmp_path / "Application Support"))
    assert bots.find()[0] is None
    home = bots.home_made().parent
    (home / "tables").mkdir(parents=True)
    bots.home_made().write_bytes(b"")
    strategy, problem = bots.find()
    assert problem == "" and strategy.alone.startswith(f"blueprint:{home / 'strategy.bps'}?tables={home / 'tables'}&")
    assert bots.find(str(tmp_path / "other.bps"))[0] is None


def test_weak_players_come_from_the_tuning_tables_only():
    strategy = bots.Strategy.of("/x/s.bps?tables=/t")
    for key in bots.BY_KEY:
        for k in range(200):
            chairs = bots.table(key, strategy, random.Random(k))
            assert len(chairs) == 5
            weak = [m for c in chairs if (m := re.fullmatch(r"(formula|amateur|learned):(\d+)/\d+#[0-5]", c.name))]
            assert len(weak) == (5 if key in bots.WEAK else 3 if key == "mix" else 0)
            assert all(1_316_601 <= int(m[2]) <= 1_316_700 for m in weak)
    assert bots.adviser("learned", None) is None


# ----- words and numbers -----

@pytest.mark.parametrize("category, seven, said", [
    ("high card", "Ah Kd 9c 7s 5d 3c 2h", "ace high"),
    ("pair", "6h 6d 9c 7s Kd 3c 2h", "a pair of sixes"),
    ("two pair", "Kh Kd Tc Ts 5d 5c 2h", "two pair, kings and tens"),
    ("three of a kind", "Kh Kd Kc Ts 5d 4c 2h", "three kings"),
    ("straight", "Ah 2d 3c 4s 5d Kc Kh", "a straight, five high"),
    ("flush", "Ah 9h 3h 4h 5h 6c 7d", "a flush, ace high"),
    ("full house", "Kh Kd Kc Ts Td Tc 2h", "a full house, kings over tens"),
    ("four of a kind", "Kh Kd Kc Ks Td Tc 2h", "four kings"),
    ("straight flush", "9h 8h 7h 6h 5h Ah Tc", "a straight flush, nine high"),
    ("straight flush", "Ah Kh Qh Jh Th 9c 9d", "a royal flush"),
])
def test_hands_in_plain_words(category, seven, said):
    assert words.made(category, seven.split()) == said


def test_advice_in_plain_words():
    rows = words.advice([("call", None, 0.3), ("raise", 300, 0.698), ("raise", 10_000, 0.002)], bet=100, most=10_000)
    assert words.sentence(rows) == "Raise to 300: 70%, call: 30%, all in, 10,000: under 1%"
    many = words.advice([("raise", 200 + k, 0.1) for k in range(10)], bet=100, most=10_000)
    assert len(many) == 6 and many[-1] == ("something else", pytest.approx(0.5))
    assert words.advice([("raise", 300, 1.0)], bet=0, most=10_000) == [("bet 300", 1.0)]


def test_who_won_what_with_side_pots():
    """Everybody starts with the same chips here, but the words are ready for a table where they don't."""
    seen = {"board": "Ah 9h 3c 4s 5d".split(), "places": [{"cards": ["As", "Kd"]}, {"cards": ["9s", "9d"]}, {"cards": ["Ks", "Qd"]}],
            "result": {"pots": [{"amount": 900, "winners": [1]}, {"amount": 400, "winners": [0, 2]}],
                       "made": ["pair", "three of a kind", "pair"]}}
    assert words.ending(seen, ["You", "Bot 1", "Bot 2"]) == [
        "Bot 1 wins the main pot of 900 with three nines", "You and Bot 2 share the side pot of 400 with a pair of aces"]


def test_the_score():
    s = Score()
    assert with_error(s.won) == "\u2013"
    for won, fair, asked in ((3.0, 1.0, True), (-1.0, 1.0, False), (0.0, 1.0, False), (-1.0, 1.0, False)):
        s.add(won, fair, asked)
    assert (s.hands, s.total, s.asked) == (4, 1.0, 1)
    assert per_100(s.won) == 25.0 and error(s.won) == pytest.approx(100 * (10.75 / 3 / 4) ** 0.5)
    assert with_error(s.fair) == "+100.0 ± 0.0"
    assert with_error([500.0, 0.0]) == "+25,000 ± 25,000"  # no decimals from a thousand on
    assert (signed(-1234.56), signed(0.04), signed(-0.04)) == ("\u22121,234.6", "0", "0")


def test_two_sessions_in_one_second_keep_two_files(tmp_path):
    now = datetime(2026, 12, 24, 20, 0, 0)
    first = hands.HandFile(tmp_path, now)
    first.path.write_text("")
    assert hands.HandFile(tmp_path, now).path != first.path

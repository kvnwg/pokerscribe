"""The truth test with our best bot's file, as a rented job's last steps (docs/research/runs/search_next/river/truth/BIG_TREE.md): its player on a stand-in, its reader on made-up rows."""
import importlib.util
import json
import os
import random
import subprocess
import sys

import pytest

from tools.exam import job as J
from tools.exam import steps as S

FOLDER = os.path.join(J.ROOT, "docs", "research", "runs", "search_next", "river", "truth")
PLAY = os.path.join(FOLDER, "big_tree", "play.py")
STAND_IN = f"""#!{sys.executable}
import json, os, sys
seat, others, seed, first, count, hands, threads = sys.argv[1:]
with open(os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), "calls.log"), "a") as f:
    f.write(json.dumps(sys.argv[1:]) + "\\n")
for n in range(int(count) - (others == os.environ.get("SHORT"))):
    print(json.dumps({{"number": n, "hands": int(hands), "failed": 0, "seconds": 0.1, "rivers": []}}))
sys.exit(others == os.environ.get("BROKEN"))
"""


@pytest.fixture()
def read():
    spec = importlib.util.spec_from_file_location("big_tree_read", os.path.join(FOLDER, "big_tree_read.py"))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


@pytest.fixture()
def play(tmp_path):
    program, out = tmp_path / "truth", tmp_path / "out"
    program.write_text(STAND_IN)
    program.chmod(0o755)
    out.mkdir()

    def go(*tables, **env):
        done = subprocess.run([sys.executable, PLAY, "--truth", str(program), "--file", "big.bps?tables=k&map=1", "--out", str(out), "--threads", "4", *(x for t in tables for x in ("--table", t))],
                              capture_output=True, text=True, env={**os.environ, **env})
        log = tmp_path / "calls.log"
        return done, [json.loads(x) for x in log.read_text().splitlines()] if log.exists() else [], out
    return go


def test_it_plays_the_pages_seat_and_seed_and_what_is_there_isnt_played_again(play):
    tables = ("learned=learned:1316700=5", "second=strong:blueprint:s.bps?tables=k&map=1=3")
    done, calls, out = play(*tables)
    assert done.returncode == 0, done.stderr
    seat = "over:streets=river&blind=0.2@blueprint:big.bps?tables=k&map=1"
    assert calls == [[seat, "learned:1316700", "1318641", "0", "5", "30", "4"], [seat, "strong:blueprint:s.bps?tables=k&map=1", "1318641", "0", "3", "30", "4"]]
    assert sorted(os.listdir(out)) == ["learned.jsonl", "second.jsonl"]
    (out / "second.jsonl").unlink()
    assert play(*tables)[1][2:] == [calls[1]]


@pytest.mark.parametrize("how", ["SHORT", "BROKEN"])
def test_a_table_that_isnt_whole_keeps_the_ending_part(play, how):
    done, _, out = play("learned=learned:1316700=5", "formula=formula:1316700=5", **{how: "formula:1316700"})
    assert done.returncode != 0 and sorted(os.listdir(out)) == ["formula.jsonl.part", "learned.jsonl"]


# --- the reader ---

def made_up(read, folder, truth=1.0, guess=0.0, failed=0, but=None, skip=()):
    """Rows with these gains over the plain file, in bb/100, a river in every table number."""
    for name, (step, numbers, _) in read.TABLES.items():
        if name in skip:
            continue
        rng, t, g = random.Random(name), *(but or {}).get(name, (truth, guess))
        with open(os.path.join(folder, f"after-{step}--{name}.jsonl"), "w", encoding="utf-8") as f:
            for n in range(numbers):
                values = [0.0, 30 * g + rng.gauss(0, 200), 30 * t + rng.gauss(0, 200)]      # hundredths of a big blind in 30 hands
                f.write(json.dumps({"number": n, "hands": 30, "failed": failed if n == 0 else 0, "seconds": 1.0, "rivers": [{"values": values, "silent": 0}]}) + "\n")


@pytest.mark.parametrize("how, says", [
    ({"truth": 3.0, "guess": 2.0}, "**YES, and today's search gets some of it.**"),
    ({"truth": 3.0, "guess": 0.0}, "**YES, but today's guess doesn't get it.**"),
    ({"truth": 3.0, "guess": 2.0, "but": {"b": (3.0, 0.0)}}, "**YES, but today's guess doesn't get it.**"),
    ({"truth": 3.0, "but": {"formula": (0.0, 0.0)}}, "**NO: search on the river stops here"),
    ({"truth": 3.0, "but": {"b": (-3.0, 0.0)}}, "**NO: search on the river stops here"),
    ({"truth": 3.0, "but": {"amateur": (-3.0, 0.0), "itself": (0.0, 0.0)}}, "**YES"),       # they explain, they don't decide
    ({"truth": 3.0, "failed": 25}, "**Nothing is concluded.**"),
    ({"truth": 3.0, "skip": ("b",)}, "**The river has no answer yet.** Missing: five of B"),
    ({"truth": 3.0, "skip": ("b",), "but": {"learned": (0.0, 0.0)}}, "so five of B can't change it")])
def test_the_rule_is_the_pages(read, tmp_path, how, says):
    made_up(read, tmp_path, **how)
    said = read.page(str(tmp_path))
    assert says in said and said.count("\n| ") == 2 + 6 - len(how.get("skip", ()))


def test_a_figure_at_two_errors_and_no_further(read):
    """The bar itself: at least 2 errors, and a gain of nothing without any error isn't one."""
    def table(gains):
        return [{"number": i, "hands": 30, "failed": 0, "rivers": [{"values": [0.0, 0.0, g]}]} for i, g in enumerate(gains)]
    for gains, yes in (([1.0, 3.0], True), ([0.9, 3.1], False), ([0.0, 0.0], False)):
        got = table(gains)
        assert (read.T.per_100(got, read.T.difference(read.TRUTH_FILE)) == pytest.approx((0, 0))) == (not any(gains))
        assert read.answer({n: got for n in read.DECIDE}, {}).startswith("**YES") is yes


def test_a_cut_or_doubled_file_isnt_read(read, tmp_path):
    assert "Nothing to read yet" in read.page(str(tmp_path))
    made_up(read, tmp_path, truth=3.0)
    path = tmp_path / "after-river-truth--learned.jsonl"
    lines = path.read_text().splitlines(keepends=True)
    for bad in (lines[:-1], [*lines[:-1], lines[0]], [*lines[:-1], lines[-1][:20]]):
        path.write_text("".join(bad))
        assert "**The river has no answer yet.** Missing: `learned`" in read.page(str(tmp_path))


def test_it_is_the_pages_plan(read):
    with open(os.path.join(FOLDER, "BIG_TREE.md"), encoding="utf-8") as f:
        page = f.read()
    for name, numbers in (("`learned`", "1,500"), ("`formula`", "2,000"), ("B, the outside bot's file", "2,000"), ("`amateur`", "750"), ("`big-tree` itself", "750")):
        assert f"| {name} | {numbers} |" in page
    assert [n for n, x in read.TABLES.items() if x[1] >= 1500] == list(read.DECIDE)
    assert "1318641" in open(PLAY, encoding="utf-8").read() and not S.sealed(open(PLAY, encoding="utf-8").read())

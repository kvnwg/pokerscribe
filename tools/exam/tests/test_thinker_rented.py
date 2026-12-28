"""The thinker's exam on one rented machine (docs/research/runs/exam/thinker/rented/): who plays which piece when, what a stop leaves, and that the plans ask for what the exam needs."""
import collections
import importlib.util
import json
import os
import tarfile
import threading
import time
import types

import pytest

from tools.exam import job as J

AT = os.path.join(J.ROOT, "docs", "research", "runs", "exam", "thinker")


def module(name, *path):
    spec = importlib.util.spec_from_file_location(name, os.path.join(*path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


R = module("rented_play", AT, "rented", "play.py")
PARTS = {"bot-1": 4, "small-1": 8, "five-1": 8, "again-five-1": 2, "tiny": 2}


@pytest.fixture
def kit(tmp_path, monkeypatch):
    """A kit that plays nothing: it writes a row a session, and says who played it."""
    for k, v in {"OUT": tmp_path, "T": "8", "EACH": "2", "NAMES": tmp_path / "names", "BOT": tmp_path / "bot.plcp", "BOT_CARDS": tmp_path, "MINUTES": "1"}.items():
        monkeypatch.setenv(k, str(v))
    for k in ("WITHOUT", "ALONE", "PRACTICE"):
        monkeypatch.delenv(k, raising=False)

    class Waits(SystemExit):
        pass

    k = types.SimpleNamespace(ROOT=str(tmp_path), Waits=Waits, said=[], played=[], by=collections.defaultdict(set), fails={}, missing=set(), lock=threading.Lock(), slow=0.0, order=[])
    k.work, k.rows_at, k.small = lambda: str(tmp_path), lambda: str(tmp_path / "rows-X"), lambda: None
    k.parts = lambda cfg, small: {p: {"name": p, "sessions": n, "hands": 10, **({"again": p[6:]} if p.startswith("again-") else {})} for p, n in PARTS.items()}
    k.needs = lambda cfg, x: ["new"] + [f for f in ("bot", "small") if x["name"].startswith(f)]
    k.in_pieces = lambda cfg, x, threads, seconds: [(a, min(2, x["sessions"] - a)) for a in range(0, x["sessions"], 2)]
    k.say = k.said.append

    def begin(cfg, which, bins):
        for p in which:
            if set(k.needs(cfg, {"name": p})) & k.missing:
                raise Waits(f"{p}'s file isn't there")
            os.makedirs(k.rows_at(), exist_ok=True)
            with open(os.path.join(k.rows_at(), p + ".json"), "w") as f:
                f.write('{"commit": "c"}')
    k.begin = begin

    def a_piece(cfg, part, first, count, bins, threads):
        with k.lock:
            k.order.append((part["name"], first))
            k.by[part["name"], first].add(threading.current_thread().name)
        time.sleep(k.slow)
        if k.fails.get((part["name"], first), 0):
            k.fails[part["name"], first] -= 1
            raise SystemExit("it broke")
        with open(os.path.join(k.rows_at(), f"{part['name']}.{first}-{count}.jsonl"), "w") as f:
            f.write("".join(f'{{"number": {i}}}\n' for i in range(first, first + count)))
        return types.SimpleNamespace(ru_utime=1.0, ru_stime=0.5, ru_maxrss=3e6)
    k.a_piece = a_piece
    monkeypatch.setattr(R, "lay_out", lambda *_: None)
    monkeypatch.setattr(R, "make_small", lambda *_: k.order.append("small"))
    return k


ALL = {(p, a) for p, n in PARTS.items() for a in range(0, n, 2)}


def there(kit):
    out = set()
    for f in os.listdir(os.path.join(kit.work(), "rows")):
        assert f.endswith(".tar.xz"), f
        part, first = f[:-len(".tar.xz")].split(".from-")
        out.add((part, int(first)))
    return out


def test_everything_is_played_once_in_its_order_and_lies_there_as_the_free_machines_hand_it_in(kit):
    R.play(kit, {}, ["bot-1", "small-1", "*"])
    assert there(kit) == ALL and kit.said[-1] == "ALL PLAYED"
    played = [x for x in kit.order if x != "small"]
    assert len(played) == len(set(played)) == len(ALL) and kit.order.index("small") < min(kit.order.index(x) for x in played if x[0] == "bot-1")
    with tarfile.open(R.archive_of(kit, "five-1", 2)) as tar:
        assert tar.getnames() == ["five-1.json", "five-1.2-2.jsonl"]
    assert "five-1 | 4 | 80 |" in R.times(kit)
    before = len(kit.order)
    R.play(kit, {}, ["*"])      # a machine that took over with everything there
    assert kit.order[before:] == []


def test_only_what_is_missing_is_played_after_a_stop(kit):
    R.play(kit, {}, ["*"])
    for x in (("small-1", 4), ("bot-1", 2)):
        os.remove(R.archive_of(kit, *x))
    open(R.archive_of(kit, "five-1", 0) + ".part", "w").close()     # half of an archive isn't one
    os.remove(R.archive_of(kit, "five-1", 0))
    kit.order.clear()
    R.play(kit, {}, ["*"])
    assert sorted(x for x in kit.order if x != "small") == [("bot-1", 2), ("five-1", 0), ("small-1", 4)] and there(kit) == ALL


def test_the_same_sessions_go_to_another_worker_the_second_time(kit):
    kit.slow = 0.01
    for _ in range(10):
        R.play(kit, {}, ["five-1", "again-five-1"])
        assert not kit.by["five-1", 0] & kit.by["again-five-1", 0]
        kit.by.clear()
        for x in there(kit):
            os.remove(R.archive_of(kit, *x))


def test_a_piece_that_breaks_comes_once_more_and_then_the_others_are_played_all_the_same(kit):
    kit.fails = {("small-1", 2): 1}
    R.play(kit, {}, ["*"])
    assert there(kit) == ALL and kit.order.count(("small-1", 2)) == 2
    for x in there(kit):
        os.remove(R.archive_of(kit, *x))
    kit.fails = {("small-1", 2): 2}
    with pytest.raises(SystemExit, match="NOT PLAYED: small-1. small-1 from 2: SystemExit: it broke"):
        R.play(kit, {}, ["*"])
    assert there(kit) == ALL - {("small-1", 2)}


@pytest.mark.parametrize("wrong", ["the bot's", "ours"])
def test_a_file_that_is_missing_costs_only_its_own_parts(kit, monkeypatch, wrong):
    lost = "bot-1" if wrong == "the bot's" else "small-1"
    if wrong == "ours":
        kit.missing = {"small"}
    else:
        monkeypatch.setattr(R, "make_small", lambda *_: 1 / 0)
    with pytest.raises(SystemExit, match=f"NOT PLAYED: {lost}"):
        R.play(kit, {}, ["*"])
    assert there(kit) == {x for x in ALL if x[0] != lost}
    monkeypatch.setenv("WITHOUT", "bot small")
    R.play(kit, {}, ["*"])      # left out knowingly isn't a failure
    assert kit.said[-1] == "ALL PLAYED BUT FOR WHAT WAS LEFT OUT"


def test_the_pieces_are_put_together_at_home_and_never_of_two_makings(kit, tmp_path):
    R.play(kit, {}, ["*"])
    R.gather(kit, tmp_path / "rows", tmp_path / "home")
    assert sorted(os.listdir(tmp_path / "home")) == sorted(f"{p}.from-0.tar.xz" for p in PARTS)
    with tarfile.open(tmp_path / "home" / "five-1.from-0.tar.xz") as tar:
        assert tar.getnames() == ["five-1.json"] + [f"five-1.{a}-2.jsonl" for a in (0, 2, 4, 6)]
        assert [json.loads(x)["number"] for m in tar.getnames()[1:] for x in tar.extractfile(m)] == list(range(8))
    with open(os.path.join(kit.rows_at(), "five-1.json"), "w") as f:
        f.write('{"commit": "d"}')
    R.put_away(kit, "five-1", 4, 2)
    with pytest.raises(SystemExit, match="Nothing is mixed"):
        R.gather(kit, tmp_path / "rows", tmp_path / "home")

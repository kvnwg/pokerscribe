"""The queue of the rented job for the braver council (docs/research/runs/council/bold/rented/play.py), with toy scripts in place of the two workers' own."""
import importlib.util
import json
import os
import tarfile

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
AT = os.path.join(HERE, "..", "..", "..", "docs", "research", "runs", "council", "bold", "rented")


@pytest.fixture
def play(tmp_path, monkeypatch):
    monkeypatch.setenv("OUT", str(tmp_path / "out"))
    monkeypatch.setenv("T", "8")
    monkeypatch.setenv("NAMES", str(tmp_path))
    monkeypatch.setenv("FILE_NAME", "file")
    monkeypatch.delenv("SMALL", raising=False)
    os.makedirs(tmp_path / "out")
    spec = importlib.util.spec_from_file_location("bold_rented", os.path.join(AT, "play.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    toy = tmp_path / "toy"
    toy.mkdir()
    (toy / "run.sh").write_text('echo "$1" >> "$NAMES/calls"; mkdir -p "$OUT/pay"; echo "$1: ${BAD:-0}" >> "$OUT/steps.txt"; printf "session,won\\n%s,1\\n" "$1" > "$OUT/pay/${TOY:-a}.csv"\n')
    monkeypatch.setattr(module, "SAFETY", str(toy))
    return module


def said(tmp_path):
    return (tmp_path / "out" / "steps.txt").read_text()


def test_every_seed_is_a_registered_one_and_no_name_comes_twice(play):
    names = [x["name"] for x in play.queue()]
    assert len(names) == len(set(names))
    assert all(1320361 <= s <= 1320410 for s in (play.SEARCH, play.PRICES, play.PAY, play.BESIDE, play.LIVE, play.LIVE_BESIDE))
    credit, forms = ([x for x in play.queue() if x["name"].startswith(p + "-")] for p in ("credit", "forms"))
    same = {(x["env"]["FIRST"], x["env"]["KINDS"]) for x in credit} & {(x["env"]["FIRST"], x["env"]["KINDS"]) for x in forms}
    assert (len(forms), len(credit), len(same)) == (100, 50, 50)


def test_what_is_there_is_not_played_again_and_a_failure_comes_twice(play, tmp_path, monkeypatch):
    pieces = [play.safety("pay-a", "one"), play.safety("pay-b", "two", env={"BAD": "1"}), play.safety("pay-c", "three", needs=["pay-a"], env={"TOY": "c"}), play.safety("pay-d", "four", needs=["pay-b"], env={"TOY": "d"})]
    monkeypatch.setattr(play, "queue", lambda: pieces)
    with pytest.raises(SystemExit, match="NOT PLAYED: pay-b, pay-d"):
        play.play()
    assert sorted((tmp_path / "calls").read_text().split()) == ["one", "three", "two", "two"]
    assert sorted(os.listdir(tmp_path / "out" / "rows")) == ["pay-a.tar.xz", "pay-c.tar.xz"]
    pieces[1]["env"] = {}
    play.play()
    assert sorted((tmp_path / "calls").read_text().split()) == ["four", "one", "three", "two", "two", "two"]
    assert "ALL PIECES ARE WHOLE" in said(tmp_path)
    assert {json.loads(x)["piece"] for x in (tmp_path / "out" / "times.txt").read_text().splitlines()} == {"pay-a", "pay-b", "pay-c", "pay-d"}
    play.gather(str(tmp_path / "out" / "rows"), str(tmp_path / "all"))
    assert (tmp_path / "all" / "safety" / "pay" / "a.csv").read_text().split() == ["session,won", "one,1", "two,1"]


def test_the_credits_stand_beside_the_forms_only_if_the_plain_file_did_the_same(play, tmp_path):
    for part, arms, plain in (("forms", "x", 1), ("credit", "y", 1)):
        os.makedirs(tmp_path / part)
        (tmp_path / part / "folk-00.csv").write_text(f"arm,session,priced\nplain,1,{plain}\n{arms},1,5\n")
    play.beside(str(tmp_path))
    assert (tmp_path / "together" / "folk-00.csv").read_text().split() == ["arm,session,priced", "plain,1,1", "x,1,5", "y,1,5"]
    (tmp_path / "credit" / "folk-00.csv").write_text("arm,session,priced\nplain,1,2\ny,1,5\n")
    with pytest.raises(SystemExit, match="plain file's rows differ"):
        play.beside(str(tmp_path))


def test_an_archive_holds_only_what_the_piece_made(play, tmp_path):
    play.a_piece(play.safety("pay-a", "one"), 4)
    play.a_piece(play.safety("pay-c", "three", needs=["pay-a"], env={"TOY": "c"}), 4)
    with tarfile.open(tmp_path / "out" / "rows" / "pay-c.tar.xz") as tar:
        assert tar.getnames() == ["pay/c.csv"]


def test_a_strike_plays_only_the_notes_that_are_there(play, tmp_path):
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "stabs6.slots").write_text("0 3 10\n1 5 5\n2 8 5\n")
    step = "strike:stabs6:agreed:trap6:1320362:100:2"
    assert [play.with_notes(step, str(tmp_path), k) for k in (0, 2, 4)] == [step, step[:-1] + "1", None]
    assert play.with_notes("pay:1320364:100 --first 0", str(tmp_path), 0) == "pay:1320364:100 --first 0"

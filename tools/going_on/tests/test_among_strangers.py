"""The small match before any money (docs/research/runs/trainer_hands/full_size/longer/among_strangers.py): its config, a whole run on the exam's stand-in programs, its answer."""
import importlib.util
import json
import os

import pytest

from tools.exam import job as J
from tools.exam import read as R
from tools.exam.tests.test_guest import Fetch
from tools.exam.tests.test_job import Lab

spec = importlib.util.spec_from_file_location("among", os.path.join(J.ROOT, "docs/research/runs/trainer_hands/full_size/longer/among_strangers.py"))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)
FILES = [{"file": f"hands-file-{n}.bps", "bytes": n, "sha256": str(i) * 64, "iterations": n} for i, n in enumerate((408, 817, 1128, 1438), 1)]


def test_the_first_second_and_last_file_meet_the_same_strangers():
    cfg = A.config(FILES)
    assert [cfg["files"][n]["file"] for n in ("first", "early", "last")] == [FILES[i]["file"] for i in (0, 1, 3)]
    tables = [x for x in J.plays(cfg) if x["part"] != "weak"]
    assert {(x["table"], x["part"]) for x in tables} == {(t, p) for t in ("stranger", "second", "bot") for p in ("strong", "turned")}
    assert len(tables) == 12 and all(sorted(x["arms"]) == ["early", "first", "last", "r4"] and x["sessions"] == 60000 for x in tables)
    assert all(R.RANGES["tuning"][0] <= s <= R.RANGES["tuning"][1] for s in A.SEEDS)


@pytest.mark.parametrize("gain, words", [(0.6, "BUY: "), (0.05, "DON'T BUY")])
def test_a_whole_run_and_its_answer(tmp_path, gain, words):
    lab = Lab(tmp_path, {"agents": {"hands-file-1438": {"all": gain, "turned": gain}, "hands-file-408": {"all": -0.4, "turned": -0.4}}})
    cfg = A.config(FILES, 40000)
    for n, f in cfg["files"].items():
        f["cards"] = "k200" if f["cards"] == "k200" else "second"
        lab.file(n, f, "mwi" if n in ("first", "early", "last") else "lean")
    second = tmp_path / "k200-second"
    second.mkdir()
    for x in J.ABS:
        (second / x).write_text("other " + x)
    cards = {k: {"dir": str(d), "files": {x: J.sha256_of(str(d / x)) for x in J.ABS}} for k, d in (("k200", tmp_path / "k200"), ("second", second))}
    small = {k: v for k, v in cfg["trained"]["stranger"].items() if k not in ("sha256", "cards")}
    cfg.update(cards=cards, engine={}, python={}, trainer=lab.cfg["trainer"], threads=2, cargo={"path": "cargo", "env": {}}, trained={"stranger": {**small, "seconds": 1, "threads": 2}})
    cfg["known"].update(mean="+0.00", se="0.00", deals=10)
    text = json.dumps(cfg)
    job = J.Job(json.loads(text), str(lab.dir), text=text, bins=str(lab.bins), tick=0.01, bot=Fetch)
    assert job.run() == 0
    got = R.load(str(lab.dir))
    last = A.over(cfg, got, "last")
    assert last.mean == pytest.approx(gain) and last.se == pytest.approx(40 / (12 * 40000) ** 0.5, rel=0.01)
    said = A.answer(cfg, got)
    assert words in said.splitlines()[0] and "-0.40" in said.splitlines()[1]
    assert not lab.calls("respond") and not lab.calls("wide-t")
    got = {k: v for k, v in got.items() if "turned" not in k}
    with pytest.raises(SystemExit, match="NOT FINISHED"):
        A.answer(cfg, got)

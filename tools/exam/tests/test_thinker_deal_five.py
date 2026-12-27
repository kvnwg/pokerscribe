"""Who plays what of the exam of `five` (docs/research/runs/exam/thinker/kit/deal_five.py and five.sh)."""
import json
import os
import subprocess

import pytest

import tools.exam.tests.test_thinker_kit as T

K = T.K
spec = T.importlib.util.spec_from_file_location("deal_five", os.path.join(T.KIT, "deal_five.py"))
D = T.importlib.util.module_from_spec(spec)
spec.loader.exec_module(D)


@pytest.fixture
def five(monkeypatch):
    monkeypatch.setenv("EXAM", "FIVE")
    return K.settings()


def test_every_session_is_dealt_once_to_a_machine_that_has_its_files(five):
    dealt, parts, files = json.load(open(D.OUT)), K.parts(five), {m: set(f) for m, f, _ in D.MACHINES}
    seen = {p: [] for p in parts}
    for m in dealt:
        for p, a, b in m["plays"]:
            seen[p] += range(a, b + 1)
            assert set(K.needs(five, parts[p])) <= files[m["machine"]] and set(K.needs(five, parts[p])) <= set(m["files"]), (m["machine"], p)
            assert a % 4 == 0 and (b + 1) % 4 == 0 or b == parts[p]["sessions"] - 1
    assert all(sorted(seen[p]) == list(range(parts[p]["sessions"])) for p in parts)
    assert [m["n"] for m in dealt] == list(range(1, len(D.MACHINES) + 1)) and [m["machine"] for m in dealt] == [m for m, _, _ in D.MACHINES]


def test_what_is_played_twice_is_played_on_two_machines(five):
    dealt, parts = json.load(open(D.OUT)), K.parts(five)
    who = lambda p, n: next(m["machine"] for m in dealt for q, a, b in m["plays"] if q == p and a <= n <= b)
    for p, x in parts.items():
        if "again" in x:
            assert all(who(p, n) != who(x["again"], n) for n in range(x["sessions"])), p


def test_the_table_is_the_one_that_the_program_deals(five):
    assert json.load(open(D.OUT)) == json.loads(json.dumps(D.table()))


def test_a_machine_plays_its_parts_in_order_and_names_what_failed(tmp_path):
    kit = tmp_path / "docs/research/runs/exam/thinker/kit"
    kit.mkdir(parents=True)
    for f in ("five.sh", "deal_five.py", "five_machines.json"):
        (kit / f).write_bytes(open(os.path.join(T.KIT, f), "rb").read())
    (kit / "kit.sh").write_text('echo "$PART $SHARE ${PRACTICE:-none}" >> played; read -r x; [ "$PART" != "${BAD:-}" ]\n')
    mine = next(m for m in json.load(open(D.OUT)) if len(m["plays"]) > 2)
    run = lambda **more: subprocess.run(["bash", str(kit / "five.sh"), str(mine["n"])], cwd=tmp_path, env={**os.environ, "EXAM": "FIVE", "PRACTICE": "1", **more}, capture_output=True, text=True)
    assert run().stdout.strip().endswith(f"MACHINE {mine['n']}: ALL DONE")
    want = [f"{p} {a}-{b} none" for p, a, b in mine["plays"]]
    assert (tmp_path / "played").read_text().splitlines() == want
    bad = mine["plays"][0][0]
    out = run(BAD=bad)
    assert out.returncode == 1 and f"DONE BUT FOR {bad}." in out.stdout and (tmp_path / "played").read_text().splitlines() == want * 2
    assert run(EXAM="D").returncode == 1

"""Who plays what of the exam of the next version (docs/research/runs/exam/thinker/kit/deal_next.py and next.sh), for every choice that can be made on the day."""
import json
import os
import subprocess

import pytest

import tools.exam.tests.test_thinker_kit as T

K = T.K


def load(name):
    spec = T.importlib.util.spec_from_file_location(name, os.path.join(T.KIT, f"{name}.py"))
    out = T.importlib.util.module_from_spec(spec)
    spec.loader.exec_module(out)
    return out


D, V = load("deal_next"), load("next_version")
MADE_UP = dict(known={k: [1.0, 0.5] for k in ("formula", "amateur", "learned", "strong", "strangers", "alone", "alone strangers", "wide-t")}, apart=V.OF_D)


@pytest.fixture
def cfg(monkeypatch):
    monkeypatch.setenv("EXAM", "NEXT")
    monkeypatch.delenv("LATE", raising=False)
    return K.settings()


@pytest.fixture
def raw(cfg):
    """The settings as they are before the choice, whatever has been chosen since."""
    return {**cfg, "open": ["base", "guess", "leaning", "mend", "plain"], "patch": None}


def is_whole(cfg, dealt, away=()):
    parts, them = K.parts(cfg), {m: set(files) for m, files, _ in D.machines(cfg)}
    seen = {p: {} for p in parts}
    for m in dealt:
        for p, a, b in m["plays"]:
            for n in range(a, b + 1):
                assert n not in seen[p], (p, n)
                seen[p][n] = m["machine"]
            assert set(K.needs(cfg, parts[p])) <= them[m["machine"]] and set(K.needs(cfg, parts[p])) <= set(m["files"]), (m["machine"], p)
            assert a % 4 == 0 and (b + 1) % 4 == 0 or b == parts[p]["sessions"] - 1
    assert all(sorted(seen[p]) == list(range(parts[p]["sessions"])) for p in parts)
    assert all(seen[p][n] != seen[x["again"]][n] for p, x in parts.items() if "again" in x for n in range(x["sessions"]))
    assert not {m["machine"] for m in dealt} & set(away)


def test_the_table_in_the_folder_is_the_one_that_the_program_deals(cfg):
    dealt = json.load(open(D.OUT))
    is_whole(cfg, dealt)
    assert dealt == json.loads(json.dumps(D.table(cfg)))


@pytest.mark.parametrize("base, guess, leaning, mend", [("five", "yes", "no", "no"), ("five", "yes", "river", "both:" + "a" * 64), ("five", "yes", "no", "both:" + "a" * 64), ("five", "no", "every", "no"), ("big-tree", "yes", "no", "no"), ("big-tree", "yes", "every", "no")])
def test_every_choice_can_be_dealt_out_at_once(raw, base, guess, leaning, mend):
    cfg = V.chosen(raw, base, guess, leaning, mend, **MADE_UP)
    dealt = D.table(cfg)
    is_whole(cfg, dealt)
    assert any("patch" in m["files"] for m in dealt) == (mend != "no")


def test_a_machine_that_is_still_busy_begins_later_or_not_at_all(cfg, monkeypatch):
    busy, gone = [m for m, _, _ in D.D.MACHINES][1:3]
    monkeypatch.setenv("LATE", f"{busy}=3 {gone}=99")
    dealt = D.table(cfg)
    is_whole(cfg, dealt, [gone])
    late = next(m for m in dealt if m["machine"] == busy)
    assert late["after"] == 3 and late["hours"] + 3 <= max(m["hours"] + m["after"] for m in dealt) + 0.1
    monkeypatch.setenv("LATE", "nobody=1")
    with pytest.raises(SystemExit):
        D.table(cfg)


def test_a_machine_plays_its_parts_in_order_and_names_what_failed(tmp_path):
    kit = tmp_path / "docs/research/runs/exam/thinker/kit"
    kit.mkdir(parents=True)
    for f in ("next.sh", "deal_next.py", "deal_five.py", "next_machines.json"):
        (kit / f).write_bytes(open(os.path.join(T.KIT, f), "rb").read())
    (kit / "kit.sh").write_text('echo "$PART $SHARE ${PRACTICE:-none}" >> played; read -r x; [ "$PART" != "${BAD:-}" ]\n')
    mine = max(json.load(open(D.OUT)), key=lambda m: len(m["plays"]))
    run = lambda **more: subprocess.run(["bash", str(kit / "next.sh"), str(mine["n"])], cwd=tmp_path, env={**os.environ, "EXAM": "NEXT", "PRACTICE": "1", **more}, capture_output=True, text=True)
    assert run().stdout.strip().endswith(f"MACHINE {mine['n']}: ALL DONE")
    want = [f"{p} {a}-{b} none" for p, a, b in mine["plays"]]
    assert (tmp_path / "played").read_text().splitlines() == want
    bad = mine["plays"][0][0]
    out = run(BAD=bad)
    assert out.returncode == 1 and f"DONE BUT FOR {bad}." in out.stdout and (tmp_path / "played").read_text().splitlines() == want * 2
    assert run(EXAM="FIVE").returncode == 1

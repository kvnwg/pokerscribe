"""The kit of docs/research/runs/council/latecomers: its three bots are the frozen ones to the letter, every evening goes to a machine that can play it, and its reader keeps to the rule."""
import json
import random
import re
import runpy
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HOME = ROOT / "docs/research/runs/council/latecomers"
R = runpy.run_path(str(HOME / "read.py"), run_name="read")
P = runpy.run_path(str(HOME / "share.py"), run_name="share")
KIT = (HOME / "play.sh").read_text()
WHERE = "bot=1,2,3 second=3,4,5 small=5,6,7 big-tree=7,8"


def names(mend="MEND"):
    """The bots as the kit's own lines spell them."""
    lines = [x for x in KIT.splitlines() if re.match(r'(FILE="\$FIVE|COUNCIL=|THINKS=|UNDER=|DOORS=|export PLAIN=|export CURE=|export THIRD=)', x)]
    said = "\n".join([f'FIVE=FILE FIVE_CARDS=DIR PATCH={mend}', *lines, 'printf "%s\\n" "$PLAIN" "$BEFORE" "$NEXT" "$CURE" "$THIRD" "$GREETS"'])
    out = subprocess.run(["bash", "-uc", said], capture_output=True, text=True, check=True).stdout.splitlines()
    return dict(zip(("plain", "before", "next", "cure", "third", "greets"), out, strict=True))


def test_the_bots_are_the_frozen_ones_to_the_letter():
    n = names()
    told = (ROOT / "docs/research/runs/exam/told/FROZEN_NEXT.md").read_text().splitlines()
    braver = (ROOT / "docs/research/runs/exam/braver/FROZEN_BRAVER.md").read_text().splitlines()
    whole = lambda page: next(x for x in page if x.startswith("both:"))
    assert n["next"] == whole(told) and n["before"] == whole(braver)
    assert n["cure"] == n["next"].replace("&shared=off|", "&shared=off&later=30|") != n["next"]
    # Whoever plays on in the prices is the council without its plan, and beside the word the one with the word.
    council = next(x for x in told if x.startswith("council:"))
    assert n["third"] == council.replace("&ahead=12:2&trust=10:0.2", "") != council and n["greets"] == n["third"] + "&later=30"
    assert n["next"].endswith(n["plain"] + "|MEND?from=1.6") and "patch" not in names("")["next"]


def test_the_three_questions():
    line = next(x for x in KIT.splitlines() if "ask come" in x)
    assert re.findall(r'ask (\w+) "(.*?) than (.*?)" "(.*?)"( --arrivals 0.01)?', line) == [
        ("come", "$NEXT", "$BEFORE", "$THIRD", " --arrivals 0.01"), ("stay", "$NEXT", "$BEFORE", "$THIRD", ""), ("cure", "$CURE", "$NEXT", "$GREETS", " --arrivals 0.01")]
    assert list(R["ASKED"]) == ["come", "stay", "cure"] and "DEALS=${DEALS:-100}" in KIT and "HANDS=${HANDS:-300}" in KIT


def test_every_evening_goes_to_one_machine_that_holds_its_file():
    all_, where = P["evenings"](), P["held"](WHERE)
    lists = P["shares"](17, where, all_)
    took = [x for m in lists for x in m]
    assert sorted(took) == sorted(all_) and len(set((x[5], x[6]) for x in all_)) == len(all_) == 192 + 192
    for m, mine in enumerate(lists, 1):
        assert all(m in where.get(x[3], [m]) for x in mine)
        assert mine == sorted(mine, key=lambda x: x[0].startswith("five"))      # the mixed ones first
    hours = [sum(P["MINUTES"][x[0].split("-")[0]] for x in m) / 60 / 4 for m in lists]
    assert max(hours) < 2.6 and max(hours) - min(hours) < 0.4
    assert {x[5] for x in all_} == {1322882, 1322883, 1322884, 1322885, 1322886, 1322887, 1322888}
    assert {(x[0], x[6] % 1000) for x in all_} == {(t, r) for t in R["CELLS"] for r in range(8)} | {(t, r) for t in R["FIVE"] for r in range(48)}
    assert {x[5] for x in P["evenings"](True)} == {1322881}
    said = subprocess.run([sys.executable, "-I", HOME / "share.py", "3/17", WHERE], capture_output=True, text=True, check=True).stdout.split()
    assert said == [":".join(map(str, x)) for x in lists[2]]


def write(folder, tables, seed=1, five=48):
    """Rows as the kit writes them. `tables`: come, stay and cure at the mixed tables and at five weak ones, and how far an evening is off."""
    dice = random.Random(seed)
    for t in R["CELLS"] + R["FIVE"]:
        (mean, off), n = tables[t.startswith("five")], five if t.startswith("five") else 8
        for r in range(n):
            place = (P["CELLS"].index(next(c for c in P["CELLS"] if t == f"mixed-{c[0]}-{c[1]}-{c[2]}")) % 8) * 1000 if t in R["CELLS"] else 0
            swing = [m + off * dice.choice((-1, 1)) for m in mean]
            (folder / f"{t}-{place + r}.jsonl").write_text("".join(json.dumps({"question": q, "arms": [{"ways": [0, x * 300, 0]}], "hands": 300}) + "\n" for q, x in zip(R["ASKED"], swing)))


def test_nothing_is_read_before_it_is_whole(tmp_path):
    write(tmp_path, (((5, 11, 4), 3), ((12, 30, 14), 8)), five=33)
    got = R["gather"](str(tmp_path))
    assert len(R["whole"](got)["five-folk"]) == 32 and len(R["whole"](got)["mixed-amateur-3-bot"]) == 8
    (tmp_path / "five-folk-31.jsonl").unlink()
    assert R["whole"](R["gather"](str(tmp_path))) is None
    write(tmp_path, (((5, 11, 4), 3), ((12, 30, 14), 8)), five=33)
    (tmp_path / "mixed-formula-2-bot-3000.jsonl").unlink()
    said = subprocess.run([sys.executable, "-I", HOME / "read.py", tmp_path], capture_output=True, text=True)
    assert said.returncode and "NOT YET" in said.stderr and "±" not in said.stdout


def answer(tmp_path, mixed, weak, off=(3, 8)):
    write(tmp_path, ((mixed, off[0]), (weak, off[1])))
    return subprocess.run([sys.executable, "-I", HOME / "read.py", tmp_path], capture_output=True, text=True, check=True).stdout


def test_the_rules(tmp_path):
    out = answer(tmp_path, (4, 12, 6), (12, 30, 14))
    assert "THE CLAIM IS NOT DECIDED" in out or "THE CLAIM FALLS" in out
    assert "THE WORD: GOES ON" in out
    assert "THE CLAIM STANDS" in answer(tmp_path, (11, 12, 6), (12, 30, 14))
    assert "THE CLAIM FALLS" in answer(tmp_path, (2, 12, 6), (12, 30, 14))
    assert "THE WORD: DOESN'T GO ON" in answer(tmp_path, (4, 12, 2), (12, 30, 5))
    assert "THE WORD: NOT DECIDED" in answer(tmp_path, (4, 12, 3), (12, 30, 14))       # too little at the mixed tables, however much at the others
    assert "THE WORD: NOT DECIDED" in answer(tmp_path, (4, 12, 4.2), (12, 30, 9.2), off=(3, 40))


def test_the_errors_are_right():
    """The error of a mean and that of the claim's two ways, against many made-up runs."""
    dice, ran = random.Random(2), []
    for _ in range(200):
        rows = {t: [(dice.gauss(5, 5), dice.gauss(11, 5), 0) for _ in range(8)] for t in R["CELLS"]}
        ran.append((R["mean"](R["CELLS"], rows, R["come"]), *R["claim"]({**rows, **{t: rows["mixed-formula-2-bot"] for t in R["FIVE"]}})))
    spread = lambda x: (sum((a - sum(x) / len(x)) ** 2 for a in x) / (len(x) - 1)) ** 0.5
    for k, known in ((0, 0), (1, R["OFF"]), (2, R["OFF"] * 5 / 11)):
        told = sum(x[k][1] for x in ran) / len(ran)
        assert abs((told ** 2 - known ** 2) ** 0.5 / spread([x[k][0] for x in ran]) - 1) < 0.2


def test_the_start_text_names_a_commit_that_holds_this_very_kit():
    text = (HOME / "START.md").read_text()
    commit, = set(re.findall(r"\b[0-9a-f]{40}\b", text))
    assert f'WHERE="{WHERE}"' in text and "MACHINE=NUMBER/17" in text
    for name in ("play.sh", "share.py", "read.py"):
        there = subprocess.run(["git", "show", f"{commit}:{(HOME / name).relative_to(ROOT)}"], capture_output=True, text=True, cwd=ROOT)
        assert there.returncode or there.stdout == (HOME / name).read_text()       # a shallow checkout doesn't have the commit

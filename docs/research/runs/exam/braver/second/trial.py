"""Made-up exams, read by second.py and by the exam's own reader. KIT=a checkout of the rows' commit, python3 trial.py FOLDER. The rows are made by ../check/made.py."""
import copy, json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "check")); import made as M
to = sys.argv[1]; os.makedirs(to, exist_ok=True); c = M.K.chosen({**M.raw, "open": []}); json.dump(M.raw, open(f"{to}/settings.json", "w"))
WIN = {"formula": 25, "amateur": 10, "learned": 25}
CASES = {"both win": (WIN, {"formula": 15, "amateur": 4, "learned": 10}, None), "level, and -1 at amateur": ({}, {"formula": 4, "amateur": -1, "learned": 4}, None),
         "strong -0.7; alone +0.7": ({**WIN, "strong": -.7}, {**WIN, "alone": .7}, None), "strong +1.2 alone": ({"strong": 1.2, "formula": 2, "amateur": 2, "learned": 2}, {"strong": 1.2, "small": -.2, "second": -.2, "bot": -.2, **{k: 2 for k in WIN}}, None),
         "fcpa6 +9; wide-T +60": ({**WIN, "fcpa6": 9}, {**WIN, "wide-t": 60}, None), "wide-T +250": ({**WIN, "wide-t": 250}, WIN, None),
         "a session missing": (WIN, WIN, lambda g: g["bot-2"][1].pop(7)), "played twice, not the same": (WIN, WIN, lambda g: g["again-formula-1"][1][3]["arms"][0].update(chips=1.)),
         "the second name isn't 0": (WIN, WIN, lambda g: g["small-1"][1][5]["arms"][2].update(forks=1)), "D's thinking isn't seen": ({**WIN, "check-direct": 0.}, WIN, None), "the bad bot is good": ({**WIN, "check-bad": 1.}, WIN, None),
         "B's chips are 9 off at weak tables": (WIN, WIN, lambda g: [r["arms"][1].update(chips=r["arms"][1]["chips"] + 9 * r["hands"]) for k in WIN for t in "12" for r in g[f"{k}-{t}"][1].values()]),
         "another stranger's file": (WIN, WIN, lambda g: g["second-1"][0][0]["files"].update(second="0" * 64)), "two commits": (WIN, WIN, lambda g: g["second-1"][0][0].update(commit="d" * 40))}
bad = 0
for i, (name, (a, b, spoil)) in enumerate(CASES.items()):
    got = copy.deepcopy(M.rows(c, a, seed=i + 3, b=b))
    if spoil: spoil(got)
    M.pack(c, got, f"{to}/rows")
    mine = subprocess.run([sys.executable, f"{HERE}/second.py", "read", f"{to}/rows", f"{to}/settings.json"], env={**os.environ, "PRACTICE": "1"}, capture_output=True, text=True); t = mine.stdout
    ours = ["nothing"] * 2 if "SAYS NOTHING" in t else ["yes" if l.startswith("**PASSES") else "no" for l in t.splitlines() if l.startswith(("**PASSES", "**NOT ADOPTED"))]
    page = M.B.read(c, got); kit = [("nothing" if "nothing" in l else "yes" if "passes" in l else "no") for l in page.splitlines() if l.startswith("# Candidate")] or ["nothing"] * 2
    bad += ours != kit; print(f"{name}: mine {ours}, the kit's {kit}{'' if ours == kit else '   <<<'}{mine.stderr[-200:]}", flush=True)
print(f"{len(CASES)} made-up exams, {bad} read otherwise")

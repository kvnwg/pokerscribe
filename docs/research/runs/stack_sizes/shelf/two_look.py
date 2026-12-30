"""A small look: what does believing in 100 blinds cost with two players at other depths? $0, about 40 minutes on 4 cores. Practice files, no gate.
  python3 two_look.py LAB TRAINER K200 K60 train | play | read     (play needs the engine's Python binding)
ours: `five`'s own menu with two players, 200 card groups; the strangers: another menu, 60 card groups of their own. Everybody has the same practice for a place."""
import json, os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=HERE, capture_output=True, text=True, check=True).stdout.strip()
lab, trainer, k200, k60, what = sys.argv[1:]; sys.path.insert(0, ROOT); os.chdir(lab)
from tools.full_size import stack_tree as T  # noqa: E402
MENU = {l.split("\t")[0]: l.split("\t")[1] for l in open(os.path.join(ROOT, "docs/research/runs/two_players/menus.txt")) if "\t" in l and l[0] != "#"}
ROUNDS = {25: 600000, 50: 1400000, 100: 2800000, 200: 5400000}; READ = "read=never-all-in+near-all-in+tiny-first&map=1"; DEALS, CARDS = 1000000, 1321231
def bot(name): return f"blueprint:{lab}/{name}.bps?tables={k60 if name[0] == 's' else k200}&{READ}"
if what == "train":
    for d, r in ROUNDS.items():
        for name, menu, cards, seed in ((f"o{d}", "five", k200, 1321254), (f"s{d}", "opens", k60, 1321255)):
            if os.path.exists(name + ".bps") or name == "s100": continue
            T.FREE["look"] = {"players": 2, "stack": d, "menu": MENU[menu], "seed": seed, "rounds": r}; c = T.free("look", cards); c["strategies"]["at"] = [r // 2]; json.dump(c, open(name + ".json", "w"))
            os.makedirs(name, exist_ok=True); subprocess.run([trainer, "--config", name + ".json", "--checkpoint-dir", name], stdout=open(name + ".jsonl", "w"), stderr=open(name + ".err", "w"), check=True)
            os.replace(f"{name}/strategy.bps", name + ".bps"); subprocess.run(["rm", "-r", name], check=True); print("trained", name, flush=True)
if what == "play":
    import pokerscribe_engine as engine
    for d in (25, 50, 200):
        for a, b in ((f"o{d}", f"s{d}"), ("o100", f"s{d}"), (f"o{d}", "o100")):
            to = f"{d}-{a}-{b}.match"
            if not os.path.exists(to): engine.run_match([bot(a), bot(b)], DEALS, CARDS, players=2, stack=d * 100, threads=4, first_deal=0).save(to); print("played", to, flush=True)
if what == "read":
    for d in (25, 50, 200):
        for a, b in ((f"o{d}", f"s{d}"), ("o100", f"s{d}"), (f"o{d}", "o100")): print(d, a, "against", b, open(f"{d}-{a}-{b}.match").read()[:700])

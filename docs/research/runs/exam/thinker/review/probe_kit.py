import copy, sys, os
sys.path.insert(0, os.getcwd())
import tools.exam.tests.test_thinker_kit as T
K = T.K
base = {**K.settings(), **dict.fromkeys(K.BESIDE)}
head = lambda text: next((x for x in text.split("\n") if x.startswith("# The exam") or x.startswith("**No verdict")), text[:150])
def show(what, f):
    try: t = f()
    except SystemExit as e: print(f"{what}\n    REFUSED: {str(e)[:150]}"); return
    except Exception as e: print(f"{what}\n    ERROR {type(e).__name__}: {str(e)[:150]}"); return
    print(f"{what}\n    {head(t)}\n    " + " / ".join(x for x in t.split("\n") if x.startswith("- "))[:300])
good = {"strong": 2.0}
c, g = T.rows(base, good)
show("whole", lambda: K.page(c, g))
def ch(f):
    gg = copy.deepcopy(g); f(gg); return gg
show("tiny gone", lambda: K.page(c, ch(lambda x: x.pop("tiny"))))
show("tiny half", lambda: K.page(c, ch(lambda x: x["tiny"][1].pop(3))))
def bad_tiny(x, whole):
    x["tiny"][1][5]["arms"][1]["odd"] = 3
    if not whole: x["tiny"][1].pop(3)
show("tiny half with a fault in it", lambda: K.page(c, ch(lambda x: bad_tiny(x, False))))
show("the same tiny, whole", lambda: K.page(c, ch(lambda x: bad_tiny(x, True))))
show("tiny of another engine, half", lambda: K.page(c, ch(lambda x: (x["tiny"][0].append({"settings": x["tiny"][0][0]["settings"], "engine": "other"}), x["tiny"][1].pop(3)))))
for p in ("small-1", "second-2", "alone-second-1", "bot-1", "fcpa6", "again-copies-1", "check-weak"):
    show(p + " gone", lambda: K.page(c, ch(lambda x: x.pop(p))))
    show(p + " one session short", lambda: K.page(c, ch(lambda x: x[p][1].pop(7))))
print("--- strangers taken out of the settings")
def without(edit, better=good):
    cfg = copy.deepcopy(base); edit(cfg); cc, gg = T.rows(cfg, better); return K.page(cc, gg)
def all_out(cfg):
    cfg["strong"], cfg["strangers"], cfg["full strangers"] = ["copies", "bot"], ["bot"], ["bot"]
def one_forgotten(cfg):
    cfg["strong"], cfg["strangers"] = ["copies", "bot"], ["bot"]
def only_strong(cfg): cfg["strong"] = ["copies", "bot"]
show("small and second out of all three lists", lambda: without(all_out))
show("out of strong and strangers, 'full strangers' forgotten", lambda: without(one_forgotten))
show("out of strong alone", lambda: without(only_strong))
def no_strangers(cfg): cfg["strong"], cfg["strangers"], cfg["full strangers"] = ["copies"], ["copies"], ["second", "bot"]
show("copies called strangers", lambda: without(no_strangers))
print("--- found holes")
c2 = copy.deepcopy(c); c2["hole finder"] = "he wins +5.00 ± 0.50 more in all from this bot than from its file on the river: A HOLE."
t = K.page(c2, g); print("\n".join(t.split("\n")[:8])[:900])
c3 = copy.deepcopy(c); c3["somebody who fools the notes"] = "wins 80 a hundred from it: FAILED."
t = K.page(c3, g); print("\n".join(t.split("\n")[:6])[:1300])
print("--- settings changed after the rows")
for k, v in (("candidate", "D"), ("read", base["read"] + "+tiny-bets"), ("tries before", ["x"]), ("limits", {**base["limits"], "weak": -3.0}), ("known", {**base["known"], "strong": [2.0, 0.1]}), ("hole finder", "x"), ("sessions", {**c["sessions"], "strong": 39})):
    cc = copy.deepcopy(c); cc[k] = v; show(k, lambda: K.page(cc, g))
print("--- the searcher's words")
for w in ("full", "D"):
    print(w, K.command({**base, "candidate": w}, K.parts(base)["copies-1"], 0, 4, {"deals": 1, "players": [1, 2], "people": 3}, "forks", 4)[4][:900])

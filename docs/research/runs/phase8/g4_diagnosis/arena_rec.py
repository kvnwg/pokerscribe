"""Plays tools/b0_arena.py (a blueprint among five B0) and records every B0 view's public hand,
for arena_read.py. python arena_rec.py OUT.jsonl -- <b0_arena.py arguments>"""
import json
import os
import sys

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import b0_arena as b0a  # noqa: E402

out = sys.argv[1]
args = sys.argv[sys.argv.index("--") + 1:]
real_act, real_begin = b0a.B0Player.act, b0a.B0Player.begin_hand
f = open(out, "w")


def act(self, view):
    stacks, committed = list(view.stacks), list(view.committed)
    f.write(json.dumps({"hand": (self.begun - 1) // max(1, self.places), "me": view.seat, "button": view.button,
                        "start": [s + c for s, c in zip(stacks, committed)], "board": list(view.board),
                        "history": [[m["seat"], m["street"], m["action"], m["amount"]] for m in view.history()]})
            + "\n")
    return real_act(self, view)


b0a.B0Player.act = act
b0a.main(args)
f.close()

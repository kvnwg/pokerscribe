"""Joins the pieces of a row (play.sh): python3 join.py PIECE... > ROW.jsonl"""
import json, sys

ends = []
for path in sorted(sys.argv[1:], key=lambda p: int(p.split(".")[-2])):
    for line in open(path):
        ends.append(json.loads(line)) if line.startswith('{"done"') else sys.stdout.write(line)
print(json.dumps({**ends[0], **{k: sum(e[k] for e in ends) for k in ("hands", "seconds", "won", "squares")}}))

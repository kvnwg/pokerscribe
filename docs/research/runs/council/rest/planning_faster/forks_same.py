"""python3 -I forks_same.py BEFORE.jsonl AFTER.jsonl: are the rows of two `forks` runs the same but for the seconds? Prints the sum of what is compared and the seconds of both."""
import json, sys

def read(name):
    clean, took = [], [0.0, 0.0]
    for line in open(name):
        row = json.loads(line)
        row.pop("seconds", None)
        for arm in row.get("arms", []):
            took[0] += arm.pop("thinking"); took[1] += arm.pop("pricing")
        for each in row.get("each", []):
            for hand in each: hand[1] = None    # its seconds
        clean.append(json.dumps(row, sort_keys=True))
    return clean, took

(a, before), (b, after) = read(sys.argv[1]), read(sys.argv[2])
arm = [x for r in a for x in json.loads(r).get("arms", [])]
print("the same" if a == b and a else "NOT THE SAME", sum(x["decisions"] for x in arm), "decisions", sum(x["forks"] for x in arm), "forks; seconds thinking and pricing, before %.0f %.0f, after %.0f %.0f" % (*before, *after))

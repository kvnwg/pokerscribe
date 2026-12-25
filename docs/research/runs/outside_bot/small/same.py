"""Compares what prove.sh wrote with the old and the new file: python3 -I same.py OUT. Fails if anything but times and names differs."""
import json
import pathlib
import sys

TIMES = {"seconds", "opened", "against", "strategies", "arms_named", "names"}


def facts(x):
    if isinstance(x, dict):
        return {k: facts(v) for k, v in x.items() if k not in TIMES and "seconds" not in k and "_ms_" not in k and "per_second" not in k}
    return [facts(v) for v in x] if isinstance(x, list) else x


def main(out):
    out, wrong = pathlib.Path(out), 0
    for new in sorted(out.glob("*-new.*")):
        if new.suffix not in (".json", ".csv"):
            continue
        old = new.with_name(new.name.replace("-new.", "-old."))
        a, b = old.read_text(), new.read_text()
        if new.suffix == ".json":
            a, b = (facts(json.loads(x[x.index("{"):])) for x in (a, b))  # lbr6 writes a line of words first
            what = f"{b['sessions']} sessions" if "sessions" in b else f"{b.get('deals')} deals"
        else:
            what = f"{len(b.splitlines()) - 1} deals, one by one"
        same = a == b and len(b) > 0
        wrong += not same
        print(f"{new.name.replace('-new', '')}: {what}, {'the same' if same else 'DIFFERENT'}")
    for one in sorted([*out.glob("server-*.json"), *out.glob("match-*.json")]):
        r = json.loads(one.read_text())
        seats = [r] if "decisions" in r else [s for s in r["other_seats"] if "decisions" in s]
        for s in seats:
            good = s["decisions"] > 0 and s["the_same"] == s["the_same_move"] == s["decisions"]
            wrong += not good
            print(f"{one.name}: {s['decisions']} decisions against the bot's server, {s['decisions'] - s['the_same']} different")
        wrong += not seats
    print("everything is the same" if not wrong else f"{wrong} DIFFER")
    return wrong > 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

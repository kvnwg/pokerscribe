"""Compares what prove.sh wrote with the ordinary and the small file: python3 -I same.py OUT. Fails if anything but times, memory and names differs."""
import hashlib
import json
import pathlib
import sys

# Names of files, and what the machine was doing ("opened": how long the file took to open). Everything else must be the same to the last digit.
APART = {"seconds", "opened", "against", "strategies", "arms", "minus", "names", "strategy", "response", "out", "play", "plays", "table", "opponents", "load"}


def facts(x, apart=APART):
    if isinstance(x, dict):
        return {k: facts(v) for k, v in x.items()
                if not (k in apart and isinstance(v, (str, float))) and "seconds" not in k and "per_second" not in k and "_ms_by_" not in k and "resident" not in k and "memory" not in k}
    if isinstance(x, list):
        return [facts(v) for v in x if not (isinstance(v, str) and (".bps" in v))]
    return x


def numbers(path):
    """A strategy file's header without its training time, and the sha256 of its numbers."""
    with open(path, "rb") as f:
        length = int.from_bytes(f.read(16)[12:], "little")
        header, h = json.loads(f.read(length)), hashlib.sha256()
        left = path.stat().st_size - 16 - length - 8  # its checksum also covers the training time
        while left > 0:
            block = f.read(min(left, 1 << 22))
            h.update(block)
            left -= len(block)
    header.pop("train_seconds", None)
    return header, h.hexdigest()


def main(out):
    out, wrong = pathlib.Path(out), 0
    for new in sorted(out.glob("*-new.*")):
        if new.suffix not in (".json", ".csv", ".bps"):
            continue
        old = new.with_name(new.name.replace("-new.", "-old."))
        if new.suffix == ".bps":
            a, b = numbers(old), numbers(new)
            what = f"{b[0]['slots']} numbers of BR6's response"
        else:
            a, b = old.read_text(), new.read_text()
            if new.suffix == ".json":
                raw = json.loads(b[b.index("{"):])  # lbr6 writes a line of words first
                a, b = (facts(json.loads(x[x.index("{"):])) for x in (a, b))
                what = next((f"{raw[k]} {k}" for k in ("sessions", "deals", "hands", "iterations") if isinstance(raw.get(k), int)), "?")
                what += f", {len(json.dumps(b))} characters of figures"
            else:
                what = f"{len(b.splitlines()) - 1} deals, one by one"
        same = a == b and len(b) > 0
        wrong += not same
        print(f"{new.name.replace('-new', '')}: {what}, {'the same' if same else 'DIFFERENT'}")
    check = json.loads((out / "check.json").read_text())
    wrong += not check["the_same"]
    print(f"every number: {check['numbers']} asked, {check['different']} different")
    print("everything is the same" if not wrong else f"{wrong} DIFFER")
    return wrong > 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))

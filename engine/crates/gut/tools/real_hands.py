"""Real hands for `gut real`: python3 -I real_hands.py FOLDER OUT

Reads the .phhs files of a folder (the public dataset named in README.md) and writes one line a hand,
for hands with six players dealt in and blinds of $0.10/$0.25: players as running numbers, stacks and
moves in cents, the board, the cards shown. The file stays on the machine; only sums go in the repo."""
import ast, os, re, sys

LINE = re.compile(r"^(blinds_or_straddles|antes|starting_stacks|actions|players) = (.*)$", re.M)
folder, out = sys.argv[1:]
ids, lines, seen = {}, [], set()
cents = lambda x: round(100 * x)
for name in sorted(os.listdir(folder)):
    for block in re.split(r"^\[\d+\]$", open(os.path.join(folder, name), encoding="utf8", errors="replace").read(), flags=re.M)[1:]:
        f = {k: ast.literal_eval(v) for k, v in LINE.findall(block)}
        if len(f.get("players", ())) != 6 or any(f["antes"]) or [cents(x) for x in f["blinds_or_straddles"]] != [10, 25, 0, 0, 0, 0]:
            continue
        key = re.search(r"^hand = (\d+)", block, re.M)
        if key and key[1] in seen:
            continue
        seen.add(key and key[1])
        moves, board, shown = [], "", [""] * 6
        for a in f["actions"]:
            w = a.split()
            if w[:2] == ["d", "db"]:
                board += w[2]
            elif w[0] == "d":
                continue
            elif w[1] == "sm":
                shown[int(w[0][1]) - 1] = w[2] if len(w) > 2 and "?" not in w[2] else ""
            else:
                moves.append({"f": "f", "cc": "c"}.get(w[1]) or f"r{cents(float(w[2]))}")
        # Names are only numbered here, and per site, so that a loose player can be told from a tight one.
        who = [ids.setdefault((name[:3], p), len(ids)) for p in f["players"]]
        lines.append("|".join([" ".join(map(str, who)), " ".join(str(cents(x)) for x in f["starting_stacks"]), " ".join(moves), board, " ".join(shown)]))
open(out, "w").write("\n".join(lines) + "\n")
print(len(lines), "hands")

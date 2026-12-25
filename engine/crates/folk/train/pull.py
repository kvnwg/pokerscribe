"""Turns the public hands into the lines `folk read` reads.

    python -I pull.py ZIP LINES

ZIP is `poker-hand-histories.zip` of Zenodo record 13997158 (../data/README.md). It is somebody else's
data: its files are only read, inside the zip, and only searched with regular expressions. LINES is a new,
empty folder outside the repo.

Every hand with three to six players of the five IPN folders becomes a line, people as hashes. Left out:
the files the exam's three ranges used, whole. LINES/people.txt then lists everybody, with a star for the
people to learn from: at least 60 hands with six players, and nobody the exam's ranges learned from.

A line: `stake|hand|seconds|people|chairs|shown|board|moves`, seat 0 the small blind, a move `0f`, `0c` or
`0r350` (raise to 3.5 big blinds), `/` for new cards on the board.
"""
import collections
import glob
import hashlib
import re
import sys
import zipfile
import zlib
from multiprocessing import Pool

STAKES = ["100NLH", "200NLH", "400NLH", "600NLH", "1000NLH"]
# How many files each of the exam's three ranges took from a stake (engine/crates/exam/data/README.md).
EXAM = {"100NLH": 120, "200NLH": 100, "400NLH": 60, "1000NLH": 40}
LEAST = 60
FIELD = re.compile(r"(?m)^(variant|antes|blinds_or_straddles|actions|time|day|hand|seats|players) = (.*)$")
QUOTED = re.compile(r"'([^']*)'")
CARDS = re.compile(r"(?:[2-9TJQKA][cdhs]){2}")
BOARD = re.compile(r"(?:[2-9TJQKA][cdhs])+")


def who(name: str) -> str:
    return hashlib.blake2b(name.encode(), digest_size=8).hexdigest()


def numbers(text: str) -> list[float]:
    return [float(x) for x in text.strip()[1:-1].split(",")]


def moves_of(actions: list[str], n: int, big: float):
    """The moves, the board and the shown hands, or None if something in them is unknown."""
    moves, board, shown = [], "", ["--"] * n
    for action in actions:
        w = action.split()
        if w[0] == "d":
            if w[1] == "db":
                if not BOARD.fullmatch(w[2]):
                    return None
                board += w[2]
                moves.append("/")
            elif CARDS.fullmatch(w[3]):
                shown[int(w[2][1:]) - 1] = w[3]
            continue
        seat = int(w[0][1:]) - 1
        if w[1] == "f":
            moves.append(f"{seat}f")
        elif w[1] == "cc":
            moves.append(f"{seat}c")
        elif w[1] == "cbr":
            moves.append(f"{seat}r{round(float(w[2]) / big * 100)}")
        elif w[1] == "sm":
            if len(w) > 2 and CARDS.fullmatch(w[2]):
                shown[seat] = w[2]
        else:
            return None
    return (moves, board, shown) if moves else None


def line_of(block: str, stake: int, seen: set):
    """(why it was left out, "") or ("", the line)."""
    f = dict(FIELD.findall(block))
    if f.get("variant") != "'NT'":
        return "another game", ""
    blinds, names = numbers(f["blinds_or_straddles"]), QUOTED.findall(f["players"])
    seen.update(names)
    if not 3 <= len(blinds) <= 6:
        return "fewer than three or more than six players", ""
    small, big = blinds[:2]
    if any(numbers(f["antes"])) or any(blinds[2:]) or big <= 0 or not 0.3 <= small / big <= 0.6:
        return "other blinds", ""
    played = moves_of(QUOTED.findall(f["actions"]), len(blinds), big)
    if len(names) != len(blinds) or played is None:
        return "not readable", ""
    moves, board, shown = played
    h, m, s = map(int, f["time"].split(":"))
    seconds = int(f["day"]) * 86400 + h * 3600 + m * 60 + s
    chairs = "".join(chr(47 + int(x)) if int(x) < 11 else "?" for x in re.findall(r"\d+", f["seats"]))
    return "", f"{stake}|{f['hand']}|{seconds}|{' '.join(map(who, names))}|{chairs}|{' '.join(shown)}|{board or '-'}|{' '.join(moves)}"


def part(work):
    archive, out, files = work
    counts, used = collections.Counter(), set()
    with zipfile.ZipFile(archive) as z, open(out, "w", encoding="ascii") as lines:
        for stake, name, third in files:
            seen: set = set()
            for block in re.split(r"(?m)^\[\d+\]\s*$", z.read(name).decode("utf8", "replace"))[1:]:
                why, line = line_of(block, stake, seen)
                counts[why or ("in a file the exam used" if third else "kept")] += 1
                if line and not third:
                    lines.write(line + "\n")
            if third:  # the exam shares people out by a checksum of their name; a range counts its own third
                used.update(who(n) for n in seen if zlib.crc32(n.encode()) % 3 == third - 1)
    return counts, used


def main():
    archive, folder = sys.argv[1:]
    files = []
    with zipfile.ZipFile(archive) as z:
        names = z.namelist()
    for i, stake in enumerate(STAKES):
        mine = sorted(n for n in names if f"/handhq/IPN-2009-07-01_2009-07-23_{stake}_OBFU/" in n and n.endswith(".phhs"))
        a = EXAM.get(stake, 0)
        files += [(i, n, k // a + 1 if a and k < 3 * a else 0) for k, n in enumerate(mine)]
    counts, used = collections.Counter(), set()
    with Pool() as pool:
        for c, u in pool.imap_unordered(part, [(archive, f"{folder}/part-{i:03d}.txt", files[i::64]) for i in range(64)]):
            counts, used = counts + c, used | u
    print(dict(counts), "people the exam used:", len(used))
    six, everybody, hands = collections.Counter(), set(), set()
    for path in sorted(glob.glob(f"{folder}/part-*.txt")):
        with open(path, encoding="ascii") as f:
            for line in f:
                _, hand, _, people, _ = line.split("|", 4)
                people = people.split(" ")
                everybody.update(people)
                if hand not in hands and len(people) == 6:
                    six.update(people)
                hands.add(hand)
    star = {p for p in everybody if six[p] >= LEAST and p not in used}
    with open(f"{folder}/people.txt", "w", encoding="ascii") as f:
        f.writelines(p + ("*" if p in star else "") + "\n" for p in sorted(everybody))
    print(len(everybody), "people,", len(star), "to learn from")


if __name__ == "__main__":
    main()

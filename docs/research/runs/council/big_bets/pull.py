"""The recorded hands with six players as plain lines, for `examples/big.rs`.

    python3 -I pull.py ZIP OUT [--threads 2]
    LC_ALL=C sort -t'|' -k1,3 -u OUT/part-*.txt > OUT/hands.txt

ZIP is `poker-hand-histories.zip` of Zenodo record 13997158 (md5 0918a30f97bda0129897b7e0f1ec895a). It is somebody else's data: its files are only
read, inside the zip, and only searched with regular expressions. OUT is an empty folder **outside the repo**, and the lines stay there.

Read are the HandHQ folders without IPN, 100NLH to 1000NLH, and of those the hands with six players, ordinary blinds and no ante. A line:

    table|time|hand|six people|six stacks|small blind|six shown hands or --|board or -|winnings or -|moves

Table, hand and people are hashes, the time is in seconds from 1 July 2009, and chips are in hundredths of a big blind. Seat 0 is the small blind. A
move is `seat:f`, `seat:c` or `seat:r:TO`. After the sort, a table's hands follow each other in time, and a hand that two files have comes once.
"""
import collections
import hashlib
import re
import sys
import zipfile
from multiprocessing import Pool

NAME = re.compile(r"/handhq/(ABS|FTP|ONG|PS|PTY)-2009-07-01_2009-07-23_(\d+)NLH_OBFU/.*\.phhs$")
STAKES = range(100, 1001)
CARDS = re.compile(r"(?:[2-9TJQKA][cdhs]){2}")
BOARD = re.compile(r"(?:[2-9TJQKA][cdhs])+")
PARTS = 32


def hashed(text: str) -> str:
    """The same hash of a name as the council's own people were learned with, so that we know whom they come from."""
    return hashlib.blake2b(text.encode(), digest_size=8).hexdigest()


def numbers(text: str) -> list[float]:
    return [float(x) for x in text.strip()[1:-1].split(",") if x.strip()]


def moves_of(actions: list[str], big: float):
    """(moves, board, shown hands), or None if something in them is unknown."""
    moves, board, shown = [], "", ["--"] * 6
    for action in actions:
        words = action.split()
        if words[0] == "d":
            if words[1] == "db":
                if not BOARD.fullmatch(words[2]):
                    return None
                board += words[2]
            elif words[1] == "dh" and CARDS.fullmatch(words[3]):
                shown[int(words[2][1:]) - 1] = words[3]
            continue
        seat = int(words[0][1:]) - 1
        if words[1] == "f":
            moves.append(f"{seat}:f")
        elif words[1] == "cc":
            moves.append(f"{seat}:c")
        elif words[1] == "cbr":
            moves.append(f"{seat}:r:{round(float(words[2]) / big * 100)}")
        elif words[1] == "sm":
            if len(words) > 2 and CARDS.fullmatch(words[2]):
                shown[seat] = words[2]
        else:
            return None
    return (moves, board, shown) if moves else None


def line_of(block: str, where: str) -> tuple[str, str]:
    """(why it was left out, "") or ("", the line). `where`: the site and the stake."""
    fields = dict(re.findall(r"(?m)^(\w+) = (.*)$", block))
    if fields.get("variant") != "'NT'":
        return "another game", ""
    blinds = numbers(fields["blinds_or_straddles"])
    if len(blinds) != 6:
        return "not six players", ""
    small, big = blinds[:2]
    if any(numbers(fields["antes"])) or any(blinds[2:]) or big <= 0 or not 0.3 <= small / big <= 0.6:
        return "other blinds", ""
    names = re.findall(r"'([^']*)'", fields.get("players", ""))
    if len(set(names)) != 6 or not {"hand", "table", "time", "day", "month"} <= fields.keys():
        return "without names, table or time", ""
    played = moves_of(re.findall(r"'([^']*)'", fields["actions"]), big)
    stacks = numbers(fields["starting_stacks"])
    if played is None or len(stacks) != 6 or any(not 0 < x < 1e6 for x in stacks):
        return "not readable", ""
    moves, board, shown = played
    chips = [round(x / big * 100) for x in stacks]
    won = numbers(fields.get("winnings", "[]"))
    won = " ".join(str(round(x / big * 100)) for x in won) if len(won) == 6 and any(won) else "-"
    h, m, s = map(int, fields["time"].split(":"))
    time = (31 * (int(fields["month"]) - 7) + int(fields["day"]) - 1) * 86400 + h * 3600 + m * 60 + s
    if time < 0:
        return "not readable", ""
    head = f"{hashed(where + fields['table'])}|{time:08d}|{hashed(where + fields['hand'])}|{' '.join(map(hashed, names))}"
    return "", f"{head}|{' '.join(map(str, chips))}|{round(small / big * 100)}|{' '.join(shown)}|{board or '-'}|{won}|{' '.join(moves)}"


def part(job) -> collections.Counter:
    archive, out, names = job
    counts: collections.Counter = collections.Counter()
    with zipfile.ZipFile(archive) as z, open(out, "w", encoding="ascii") as lines:
        for name in names:
            found = NAME.search(name)
            text = z.read(name).decode("utf8", errors="replace")
            counts["files"] += 1
            for block in re.split(r"(?m)^\[\d+\]\s*$", text)[1:]:
                why, line = line_of(block, f"{found[1]} {found[2]} ")
                counts[why or "kept"] += 1
                if line:
                    lines.write(line + "\n")
    return counts


def files_of(names: list[str]) -> list[str]:
    files = [n for n in sorted(names) if (found := NAME.search(n)) and int(found[2]) in STAKES]
    assert not any("IPN" in n for n in files)
    return files


def main():
    archive, folder = sys.argv[1:3]
    threads = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    with zipfile.ZipFile(archive) as z:
        files = files_of(z.namelist())
    counts: collections.Counter = collections.Counter()
    with Pool(threads) as pool:
        for c in pool.imap_unordered(part, [(archive, f"{folder}/part-{i:02d}.txt", files[i::PARTS]) for i in range(PARTS)]):
            counts += c
    print(dict(counts))


if __name__ == "__main__":
    main()

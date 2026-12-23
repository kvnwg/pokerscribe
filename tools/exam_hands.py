"""Turns public recorded hands into the lines `exam learn` reads (engine/crates/exam).

    python -I tools/exam_hands.py ZIP OUT PART/PARTS FOLDER:FIRST:COUNT [FOLDER:FIRST:COUNT ...]

ZIP is `poker-hand-histories.zip` of Zenodo record 13997158 ("A Dataset of Poker Hand
Histories", CC BY 4.0). Files FIRST to FIRST + COUNT - 1 of a HandHQ folder are read, in the
order of their names; `engine/crates/exam/data/README.md` lists the ones each range of the exam
used. Six-player hands with ordinary blinds and no ante are kept.

The archive is somebody else's data: its files are only read, inside the zip, and only searched
with regular expressions. The lines hold no names: players are numbered in the order they
appear, and the lines themselves stay out of the repo.

A line: `file|six player numbers|six stacks in bb|six shown hands or --|board or -|moves`, seat 0
the small blind, a move `seat:f`, `seat:c` or `seat:r:TO` (TO in hundredths of a big blind).
"""

import collections
import re
import sys
import zipfile
import zlib

CARDS = re.compile(r"([2-9TJQKA][cdhs]){2}")
BOARD = re.compile(r"([2-9TJQKA][cdhs])+")


def number(text: str) -> float:
    return float("inf") if text.strip() == "inf" else float(text)


def numbers(text: str) -> list[float]:
    return [number(x) for x in text.strip()[1:-1].split(",") if x.strip()]


def moves_of(actions: list[str], big_blind: float):
    """The moves, the board and the shown hands, or None if something in them is unknown."""
    moves, board, shown = [], "", ["--"] * 6
    for action in actions:
        words = action.split()
        if words[0] == "d":
            if words[1] == "db" and BOARD.fullmatch(words[2]):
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
            moves.append(f"{seat}:r:{round(float(words[2]) / big_blind * 100)}")
        elif words[1] == "sm":
            if len(words) > 2 and CARDS.fullmatch(words[2]):
                shown[seat] = words[2]
        else:
            return None
    return (moves, board, shown) if moves else None


def counts_in(name: str, part: int, parts: int) -> bool:
    """Whether a person belongs to part `part` (1 to `parts`)."""
    return zlib.crc32(name.encode()) % parts == part - 1


def line_of(block: str, file: int, ids: dict, part: int = 1, parts: int = 1) -> tuple[str, str]:
    """(why it was left out, "") or ("", the line)."""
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
    played = moves_of(re.findall(r"'([^']*)'", fields["actions"]), big)
    if len(names) != 6 or played is None:
        return "not readable", ""
    moves, board, shown = played
    who = " ".join(str(ids.setdefault(n, len(ids))) for n in names)
    stacks = " ".join(
        f"{min(x / big, 9999) if counts_in(n, part, parts) else 0:.1f}"
        for n, x in zip(names, numbers(fields["starting_stacks"]))
    )
    return "", f"{file}|{who}|{stacks}|{' '.join(shown)}|{board or '-'}|{' '.join(moves)}"


def files_of(names: list[str], folder: str, first: int, count: int) -> list[str]:
    """Files `first` to `first + count - 1` of a HandHQ folder, by name."""
    mine = sorted(n for n in names if f"/handhq/{folder}/" in n and n.endswith(".phhs"))
    if len(mine) < first + count:
        raise SystemExit(f"{folder} has {len(mine)} files, not {first + count}")
    return mine[first : first + count]


def main() -> None:
    archive, out, people, *wanted = sys.argv[1:]
    part, parts = map(int, people.split("/"))
    counts, file = collections.Counter(), 0
    with zipfile.ZipFile(archive) as z, open(out, "w") as lines:
        names = z.namelist()
        ids: dict = {}
        for want in wanted:
            folder, first, count = want.split(":")
            for name in files_of(names, folder, int(first), int(count)):
                text = z.read(name).decode("utf8", errors="replace")
                for block in re.split(r"(?m)^\[\d+\]\s*$", text)[1:]:
                    why, line = line_of(block, file, ids, part, parts)
                    counts[why or "kept"] += 1
                    if line:
                        lines.write(line + "\n")
                file += 1
    print(dict(counts), "people", len(ids), "counted", sum(counts_in(n, part, parts) for n in ids))


if __name__ == "__main__":
    main()

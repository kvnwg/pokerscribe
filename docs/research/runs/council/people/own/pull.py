"""The public hands of every site but the folk's, as the lines `folk read` reads.

    python3 -I pull.py ZIP LINES [--threads 4]

ZIP is `poker-hand-histories.zip` of Zenodo record 13997158 (md5 0918a30f97bda0129897b7e0f1ec895a). It is somebody else's data: its files are
only read, inside the zip, and only searched with regular expressions. LINES is a new, empty folder outside the repo.

The line and the search are the folk's own (`engine/crates/folk/train/pull.py`). What differs is which hands: the HandHQ part without the IPN
folders, because a council's own models never learn from those (`engine/crates/council/data/README.md`), at the folk's stakes, 100NLH to 1000NLH.
LINES/people.txt lists everybody, with a star for who learns: at least 60 hands with six players, and one of the two in five whom the trainer
calls group 0 by a hash of their name (`hands.groups`). Hands without any of them are dropped, since nothing reads them.
"""
import collections
import glob
import hashlib
import importlib.util
import os
import re
import sys
import zipfile
from multiprocessing import Pool

HERE = os.path.dirname(os.path.abspath(__file__))
FOLK = os.path.abspath(os.path.join(HERE, *[".."] * 6, "engine/crates/folk/train/pull.py"))
spec = importlib.util.spec_from_file_location("folk_pull", FOLK)
folk_pull = importlib.util.module_from_spec(spec)
sys.modules["folk_pull"] = folk_pull
spec.loader.exec_module(folk_pull)

NAME = re.compile(r"/handhq/(ABS|FTP|ONG|PS|PTY)-2009-07-01_2009-07-23_(\d+NLH)_OBFU/.*\.phhs$")
HAND = re.compile(r"(?m)^hand = (.*)$")
PARTS = 64
line_of_folk = folk_pull.line_of


def line_of(block: str, stake: int, seen: set):
    """The folk's line. One site numbers its hands with letters too, and a few hands have no number: those are left out."""
    hand = HAND.search(block)
    if not hand:
        return "without a number", ""
    if not hand[1].isdigit():
        number = int(hashlib.blake2b(hand[1].encode(), digest_size=6).hexdigest(), 16)
        block = block[:hand.start(1)] + str(number) + block[hand.end(1):]
    return line_of_folk(block, stake, seen)


folk_pull.line_of = line_of  # `part` calls it by this name


def files_of(archive: str):
    """(stake, file, 0) for every file: the last number says that nothing is shared with the exam here."""
    files = []
    with zipfile.ZipFile(archive) as z:
        for name in sorted(z.namelist()):
            found = NAME.search(name)
            if found and found[2] in folk_pull.STAKES:
                assert "IPN" not in name
                files.append((folk_pull.STAKES.index(found[2]), name, 0))
    return files


def main():
    archive, folder = sys.argv[1:3]
    threads = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    files = files_of(archive)
    print(len(files), "files", flush=True)
    counts = collections.Counter()
    with Pool(threads) as pool:
        for c, _ in pool.imap_unordered(folk_pull.part, [(archive, f"{folder}/part-{i:03d}.txt", files[i::PARTS]) for i in range(PARTS)]):
            counts += c
    print(dict(counts), flush=True)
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
    known = {p for p in everybody if six[p] >= folk_pull.LEAST}
    star = {p for p in known if int(p[:8], 16) % 5 < 2}
    print(len(everybody), "people,", len(known), "with enough hands,", len(star), "of them learn", flush=True)
    kept = 0
    for path in sorted(glob.glob(f"{folder}/part-*.txt")):
        with open(path, encoding="ascii") as f:
            lines = [line for line in f if not star.isdisjoint(line.split("|", 4)[3].split(" "))]
        with open(path, "w", encoding="ascii") as f:
            f.writelines(lines)
        kept += len(lines)
    print(kept, "hands with somebody who learns")
    with open(f"{folder}/people.txt", "w", encoding="ascii") as f:
        f.writelines(p + ("*" if p in star else "") + "\n" for p in sorted(everybody))


if __name__ == "__main__":
    main()

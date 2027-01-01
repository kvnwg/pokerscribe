"""Reads the real book's rows once, when all four machines are through (REAL.md; ../queue/jobs/book.sh wrote them).

    python3 -B -I real_read.py FOLDER [noise] [without=lean50]

FOLDER: the packs of the jobs book-*-w and book-*-x unpacked, each in a folder of its own. bb/100, one standard error from one thousand hands to the next.
W: our file with the page less our file without it, on the same cards, at each stranger's table. X: what somebody who learned to beat five of ours wins from the page less what he wins from
the plain file. `noise`: errors and checks alone, never a mean."""
import glob
import json
import sys
from math import sqrt

TABLES = ["outside", "second", "small"]
FIRST = ["asked", "raised", "quarter", "equal1", "equal3", "equal10", "lean90", "lean75", "lean50"]
TRIED = ["asked", "raised"]      # nobody learns to beat them again: in the try he won 41.4 more (REAL.md)
TWICE = {"lean75b": "lean75"}


def figure(by):
    """Mean and error of blocks of a thousand hands, in bb/100."""
    n = len(by)
    m = sum(by) / n
    return m / 10, sqrt(max(sum(v * v for v in by) / n - m * m, 0) / (n - 1)) / 10


def together(each):
    return sum(f[0] for f in each) / len(each), sqrt(sum(f[1] ** 2 for f in each)) / len(each)


def lines(folder, name):
    found = glob.glob(f"{folder}/**/{name}", recursive=True)
    assert found, f"{name} isn't there"
    return [[json.loads(x) for x in open(f)] for f in sorted(found)]


def strangers(folder):
    """By table, then page: what the page wins more than the file, by block. The file's own row has to be the same on every machine."""
    out, plain = {}, {}
    for t in TABLES:
        out[t] = {}
        for rows in lines(folder, f"table-{t}-rows.jsonl"):
            by = {r["block"]: r["won"] for r in rows}
            file = {b: w["file"] for b, w in by.items()}
            known = plain.setdefault(t, file)
            assert file.keys() == known.keys() and all(abs(file[b] - known[b]) < 0.01 for b in file), f"the plain file's own rows differ from machine to machine at {t}"
            for path in next(iter(by.values())):
                if path != "file":
                    page = path.rsplit("/", 1)[-1].removesuffix(".book")
                    assert page not in out[t], f"{page} twice at {t}"
                    out[t][page] = [w[path] - w["file"] for _, w in sorted(by.items())]
    return out


def attacker(folder):
    """By page: what he wins from it more than from the plain file, by block; and what he wins from the plain file, by machine."""
    out, plain = {}, []
    for rows in lines(folder, "attack-rows.jsonl"):
        by = {}
        for r in rows:
            by.setdefault(r["from"], {})[r["block"]] = r["won"]["he"]
        file = by.pop("file")
        plain.append([file[b] for b in sorted(file)])
        for page, won in by.items():
            assert page not in out and won.keys() == file.keys(), page
            out[page] = [won[b] - file[b] for b in sorted(won)]
    return out, plain


def can(w, each, x):
    """The rule's first line."""
    m, e = w
    if x[0] + 2 * x[1] > 2.5:
        return "NO: X"
    if any(a + 2 * b < 0 for a, b in each):
        return "NO: behind at a table"
    return "CAN GO ON" if m > 2.5 * e and m >= 1 else "NO: W"


def pick(pages):
    """The rule's second line: {page: (W, its error, X)} of those that can."""
    best = max(pages, key=lambda p: pages[p][0])
    return min((p for p in pages if pages[p][0] >= pages[best][0] - pages[best][1]), key=lambda p: pages[p][2])


def main(folder, *rest):
    noise = "noise" in rest
    won, (price, plain) = strangers(folder), attacker(folder)
    pages = [p for p in (*FIRST, *TWICE) if f"without={p}" not in rest]      # a page that isn't there yet, named on purpose (REAL.md, 07:15 UTC)
    for where, due in (*((w, pages) for w in won.values()), (price, [p for p in pages if p not in TRIED])):
        assert set(where) == set(due), f"not all pages are there: {sorted(set(due) ^ set(where))}"
    his = [figure(p) for p in plain]
    far = max(abs(a[0] - b[0]) / sqrt(a[1] ** 2 + b[1] ** 2) for a in his for b in his if a is not b)
    print(f"{len(won['second']['asked'])} thousand hands a table, {len(plain[0])} thousand for the attacker; what he wins from the plain file is at most {far:.1f} errors apart between {len(plain)} machines")
    assert far < 3, "the machines' attackers don't agree about the plain file"
    cell = (lambda f: f"± {f[1]:.2f}") if noise else (lambda f: f"{f[0]:+.2f} ± {f[1]:.2f}")
    print("\n| | " + " | ".join(TABLES) + " | **W** | **X** | |\n| --- |" + " ---: |" * 5 + " --- |")
    good, all_ = {}, {}
    for page in pages:
        each, x = [figure(won[t][page]) for t in TABLES], figure(price[page]) if page in price else (41.4, 1.4)
        w = all_[page] = together(each)
        said = can(w, each, x)
        if said == "CAN GO ON" and page in FIRST:
            good[page] = (*w, x[0])
        print(f"| {page} | " + " | ".join(map(cell, each)) + f" | {cell(w)} | {cell(x) if page in price else 'not asked' if noise else 'not asked, +41.4 ± 1.4 in the try'} | {'' if noise else said} |")
    if noise:
        return
    for again, first in ((a, b) for a, b in TWICE.items() if a in all_ and b in all_):
        (a, ea), (b, eb) = all_[again], all_[first]
        print(f"\n{first} trained once more: W {a - b:+.2f} ± {sqrt(ea ** 2 + eb ** 2):.2f}" + (", MORE THAN 3 ERRORS LOWER: the lower figure counts" if b - a > 3 * sqrt(ea ** 2 + eb ** 2) else ""))
    print("\n" + (f"GOES ON: {pick(good)}" if good else "NO PAGE CAN GO ON" + (", because of X alone for some: the lean with the smallest X once more with a quarter of trust" if any(w[0] > 2.5 * w[1] and w[0] >= 1 for w in all_.values()) else "")))


if __name__ == "__main__":
    main(*sys.argv[1:])

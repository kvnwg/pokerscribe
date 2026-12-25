# The outside bot's biggest file, SHARINGAN-2: a plan

**Nothing is downloaded, converted or bought before the owner has said yes.** 24 December 2026, $0 so far. It needs one yes and one cap: **about $5, cap $10** (section 4).

- **What for.** By its author's matches SHARINGAN-2 plays about **0.6 bb/100** better than B, the file we use. Nobody else has measured it.
- **It would fit.** 169.9 GB become about **26 GB** (24 to 28), by the same way that made B 4.2 GB (`SMALL.md`). A machine with 128 GB of memory holds that beside our own files.
- **Little is missing.** The card groups are the very same file. The format is the same. Only the betting menu is bigger. That is about a day of work, $0.
- **The first real answer comes from a match against B**, right after the conversion, on the same rented machine.

What I read for this: the author's source and pages, and 170 MB of the two big files, by ranges. No file was downloaded whole.

## 1. What is different from B

| | B | SHARINGAN-2 | What we need |
| --- | --- | --- | --- |
| Format | PLCP1 | PLCP1 | Nothing |
| Card groups | 169, 200, 200, 200 | The same file, same sha256 (`72c46597...`) | Nothing |
| First raise before the flop | 4 sizes and all in | **8 sizes** (0.4, 0.5, 0.6, 0.75, 1, 1.5, 2, 3 of the pot) and all in | A second menu |
| Second and third raise there | 0.75, 1.25; then 1 | **0.5, 0.75, 1, 1.5; then 0.75, 1.25** | The same |
| Flop | 0.5, 1; then 1 | **0.33, 0.5, 1; then 0.5, 1** | The same |
| Turn and river | 0.5, 1; then 1 | The same | Nothing |
| Raises a street at most | 4, 3, 3, 3 | The same | Nothing |
| Most moves in one place | 7 | **11** | Room for 11 in our reader and the small format (3 bits and 7 bytes today) |
| Situations | 2.38 billion | **14.5 billion** | Counts of 32 bits become 64 |
| Unknown sizes, no answer stored, lost hands | Its server's rules | The same code, the menu is only a setting | Nothing. It is still proved, section 5 |

**So neither the converter nor the reader takes it as they are.** The name would say which menu: `plcp:FILE?tables=DIR&menu=medium`. A wrong menu gives nonsense, so the small file carries its menu and the reader refuses another one.

## 2. How big it becomes

| | B, measured | SHARINGAN-2, estimated | C (47.7 billion rounds), estimated |
| --- | --- | --- | --- |
| Now | 28.3 GB | 169.9 GB | 141.7 GB |
| Entries | 2.38 billion | 14.50 billion | 12.01 billion |
| Chances, the last one left out | 3.17 GB | 18.83 GB (from its header) | 15.77 GB (from its header) |
| Betting lines | 44.9 million | about 300 million (260 to 400) | about 255 million (220 to 340) |
| Their index and card groups | 1.06 GB | 6 to 9 GB | 5 to 8 GB |
| **Small file** | **4.22 GB** | **about 26 GB (24 to 28)** | **about 21 GB (20 to 24)** |

- **The chances add up.** 30 million entries of SHARINGAN-2 from 30 places, and 8 million of C from 8: every one gives exactly 255. The conversion checks all of them and stops at the first that doesn't.
- **How full the lines are** decides the rest. From one stretch of keys: an average entry's line has 140 of its 200 card groups filled in SHARINGAN-2 and 138 in C. The same estimate said 149 for B, and the truth is 148.

## 3. How strong they are, by the author

Three against three, 4 million deals each, luck-corrected. His figures, in bb/100, with one standard error (he gives 95% ranges):

| | |
| --- | --- |
| SHARINGAN-2 over SHARINGAN-1 | +0.51 ± 0.06 |
| SHARINGAN-2 over C | +0.20 ± 0.05 |
| C over B | +0.34 ± 0.07 |
| SHARINGAN-1 over B | +0.16 ± 0.07 |
| **So SHARINGAN-2 over B**, by the two ways | **+0.54 ± 0.08 and +0.67 ± 0.09**. He never played this match |

- **C isn't a later stage of B.** It is an earlier stage of SHARINGAN-2's own training. It is 5 GB smaller and 0.2 weaker, and costs the same work. So C is only the second choice, if SHARINGAN-2 turned out too big.
- **Attackers.** His best trained attacker wins 247 bb/100 from SHARINGAN-2 and 231 from SHARINGAN-1. So more training didn't make it harder to attack. He gives no such figure for B with the same attacker.

## 4. The conversion

**On a rented machine.** Two passes over the download, or one download to its disk and two passes over that.

| | |
| --- | --- |
| Memory | About 55 GB at the most (keys 38 GB, lines 14 GB). B needed 9.4 GB |
| Disk | 200 GB for the download, 26 GB for the result |
| Time | Download 5 to 30 minutes (a guess, it depends on their page), conversion and full check about 1 hour (from B's times, an estimate) |

**The machine:** one Spot c4a-highcpu-64 (64 Arm cores, 128 GB), about $1.50 an hour, with a 250 GB disk. The kind we rent already. One run does everything: conversion, proof and the match.

| Step | Minutes | |
| --- | --- | --- |
| Start, build | 10 | As in our last runs |
| Download | 5 to 30 | A guess |
| Conversion and full check | 60 | From B's 34 and 39 minutes on four cores beside other work, for six times as much on 64 cores. The disk may be the limit |
| Proof against its server | 40 | A guess: its server reads a 170 GB file from the disk |
| Match with B, 24 million hands | 30 | From the last rented match: 24 million hands, 37 minutes with everything |
| **Together** | **about 2.5 to 3 hours** | **about $4.50, and $0.50 for the disk** |

**Cap: $10.** If it takes twice as long, or Spot stops it once, it still fits. The small file goes to the bucket as soon as it is checked, so a stop after that repeats only the matches.

**On a free machine: no.** To walk over the bot's game the program must hold a mark for every key. That is 38 GB, and a free machine has 15. In small pieces it would take a pass over the keys for every
move of the longest hands: about 30 passes, 3.5 TB of download. The result wouldn't fit on its disk either.

**Kept in the bucket afterwards:** the small file (26 GB, about $0.50 a month), its sha256, the check's report, the licence and the notice. Not the 170 GB: they can be downloaded again, and the version is fixed.

## 5. How we prove that we play it as its own server does

All of it before any match counts, as with B:

1. **Every entry**: the full check, one by one, and nothing more in the small file than in theirs.
2. **Against its server**, on that machine: random hands from its own menu and with any bet, 50,000 deals, and four real matches where the server plays and our reader answers beside it. Every chance to the last digit and every move. One difference stops
   everything.
3. **Before that, for $0**: the same two on a small made-up file with its menu, here on a free machine. That finds mistakes in our menu without renting anything.

Its server runs as before: no network but its own, a user without rights.

## 6. What it could gain, and what could go wrong

**The test that tells its strength:** SHARINGAN-2 against B, both plain, both seatings, 2 million deals each, 24 million hands. Its error is about **0.15** (0.11 luck-corrected), taken from the match of
our own files with B. If the edge is really 0.6, that is 4 errors. The free lab can't answer this: it has no file of that strength, and no room.

| My honest odds | |
| --- | --- |
| We play it exactly | 95%. The code is the same, and the proof would show it if not |
| The small file is under 30 GB | 95% |
| It beats B in that match by 2.5 errors | 85% |
| With the safer council on top it beats B with the same council clearly among strong strangers, in an exam | 65% |
| It isn't worse against our attackers than B | 60%. More sizes can be learned against, and more training didn't help it there |
| All of it, so that it takes B's place | **about 45%** |

- **At weak tables** the gain comes from the council, not from the file. It may have fewer places without an answer than B, because it saw more. Not known.
- **It is still their work, by their recipe.** It has the weaknesses the author lists himself: odd sizes, and trained attackers.
- **It would never run on the owner's Mac**: 26 GB, against 4.2 GB for B.
- **Every free test on it stops.** A free machine can't hold it. Each question about it would cost a rented hour. That is the real price, more than the $5.
- **Search on top**: river search failed on B because B's river is already good (`../search_next/river/truth/RESULTS.md`). Expect the same here.

## 7. The steps

1. **$0, about a day of work:** the second menu, room for 11 moves, 64-bit counts, the made-up file with its menu against its own server. It harms nothing, because B stays as it is.
2. **An independent look at this plan** if the cap goes above $10. Below it the short plan is enough by the rules.
3. **The owner's yes and a cap.** Then one rented run: download, conversion, full check, proof against the server, the match with B.
4. **Only if the match is won:** an exam with the council on top.

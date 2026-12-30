# The two checks before the owner's word, read a second time

## My own figures, written down at 08:40 UTC on 30 December 2026, before I opened a page of results

Rows of commit 6ffa3a7d2. Own programs in `checks/` (`sealed.py`, `stranger.py`), what they print in `sealed.txt` and `stranger.txt`. bb/100 unless it says "a hand" (big blinds), one standard error after the ±. **Not blind:** the request named four figures (0.0 up to 3.6 for B alone, 21.1 for A, 6.3 for today's, 10.1 ± 2.1 for the sealed people), and the plan's first line says 21, 6 and nothing.

**The sealed people**, 1,000 tables of 300 hands, four bots on the same cards:

| | bb/100 |
| --- | ---: |
| The plain file | +23.52 ± 2.01 |
| Today's council | +37.68 ± 2.11 |
| A | +44.01 ± 2.25 |
| B | +47.76 ± 2.29 |
| **B less today's** | **+10.08 ± 2.11** (4.8 errors; above 0 in all ten blocks) |
| A less today's | +6.33 ± 2.19 (2.9 errors; in 8 of 10) |
| B less A | +3.75 ± 2.14 (1.8 errors; in 7 of 10) |

The error of B less A can only be had from the scatter of the ten blocks: the rows hold no single tables. For the other two that scatter gives 2.08 and 2.07, so the same.

**The clever stranger, one of ours alone among weak players** (`trap-all`, 32 sessions of 300 deals from six seats at each of three kinds):

| | Today's | A | B |
| --- | ---: | ---: | ---: |
| A strike, a hand | +0.063 ± 0.020 | +0.211 ± 0.038 | -0.018 ± 0.028 |
| `formula` | +0.108 ± 0.028 | +0.228 ± 0.067 | -0.041 ± 0.030 |
| `amateur` | +0.069 ± 0.025 | +0.250 ± 0.063 | -0.005 ± 0.043 |
| `learned` | +0.012 ± 0.033 | +0.155 ± 0.066 | -0.009 ± 0.050 |
| An evening, middle | **+6.3** | **+21.1** | **0.0** |
| One error up, two up | +8.2, +10.2 | +24.8, +28.6 | +0.9, +3.7 |

On the same cards, a hand: B less today's **-0.081 ± 0.026** (3.2 errors), A less today's **+0.148 ± 0.037** (4.0), A less B **+0.229 ± 0.031** (7.4).

**Five of ours** (`trap6`, the better of his two there; `trap-all` is 0.76 ± 0.21 a hand behind at our plain files, and worth less against each council once that is taken off):

| | Today's (12 sessions) | A (8) | B (8) |
| --- | ---: | ---: | ---: |
| A strike, a hand | +0.380 ± 0.090 | +1.009 ± 0.113 | +0.666 ± 0.108 |
| An evening, middle | **+24.6** | **+6.1** | **+3.9** |
| One error up, two up | +30.5, +36.4 | +6.8, +7.5 | +4.6, +5.3 |

On the same 8 sessions, a hand, before any price: B less today's +0.261 ± 0.090, A less today's +0.605 ± 0.096, A less B +0.343 ± 0.113.

**One choice of mine:** in the evenings beside weak players the bookkeeper of `trap-all` won 0.46 ± 0.13 a hand *more* than `trap-all` itself. My sum first gave that to the council (+52.7, +67.5, +46.4). It is won from the weak players, so a payer costs at least 0 now.

## Beside the manager's pages, opened at 08:40 UTC

**SAME.** Every figure in the four pages that I had worked out agrees.

| | Theirs | Mine |
| --- | --- | --- |
| Sealed: B, A, plain file less today's | +10.1 ± 2.1, +6.3 ± 2.2, -14.2 ± 1.2 | the same |
| Sealed: B less A, by the ten blocks | +3.8 ± 2.1 | the same |
| Alone, a strike: today's, B, A | +0.063 ± 0.020, -0.018 ± 0.028, +0.211 ± 0.038 | the same |
| Alone, B less today's | -0.081 ± 0.027, 3.0 errors | -0.081 ± 0.026, 3.2 errors |
| Alone, A less today's, A less B | +0.148 ± 0.037, +0.229 ± 0.031 | the same |
| Alone, an evening: today's, B, A | 6.3, 0.0, 21.1 | the same |
| ... "up to" | 10.1, 3.6, 28.5 | 10.2, 3.7, 28.6 (two errors up) |
| Five, a strike: today's, B, A | +0.380 ± 0.090, +0.666 ± 0.108, +1.009 ± 0.113 | the same |
| Five, an evening | 24.6, 3.9, 6.1 | the same |
| Five, "up to" | 48.3, 25.6, 27.8 | 36.4, 5.3, 7.5: **another sum, not a mistake** |

The last line: my upper figure is two errors on the strike and nothing else. Theirs must hold more, and I take it for the error of the eight evenings (about ± 11 each) without having read `real.py`. Theirs is the more careful one. Against today's it changes nothing: B stays below in both.

## Do the rows carry the three sentences?

1. **"He takes nothing from B when it sits alone (0.0, up to 3.6)": yes, for the cheat who was played, and it should say so.**
   - It is one attacker (`trap-all`), one stranger's file, and one way of acting weak. The other attacker, `trap6`, wasn't dealt at this table. The perfect cheat's `trap6` did get 0.108 ± 0.018 a hand from B alone, though he leaves 1.0 to 2.5 a hand lying elsewhere (`../../../council/alone/safer/CHECK.md`).
   - "Up to 3.6" is two measuring errors up. It is no roof on what a cleverer cheat could take.
   - 0.0 is where the sum stops: the strike itself lost him 1.8 ± 2.8 bb/100.
   - `trap-all` isn't the best way to play that table: the one who acts weak now and then (`books_trap-all_1`) won 0.46 ± 0.13 a hand more there, on 48 evenings. No strike of his own was dealt. All three councils were held against the same cheat, so the order stands.
   - Better words: "The clever cheat that we played took nothing from B alone that we could measure; at most about 4."
2. **"21.1 from A, 6.3 from today's": yes.** The gap is 14.8 ± 3.7 on the same cards, it points the same way at each of the three kinds, and A breaks the line of 5 also if the gap is one or two errors smaller (11.1, 7.4). The two figures alone are softer: 21 ± 4 and 6 ± 2.
3. **"Sealed people pay B 10.1 ± 2.1 more": yes, and "than today's council" belongs to it.**
   - B is ahead in all ten blocks. One block gives +25.9; without it the mean is +8.3, and the middle block is +7.6. So "about 10" is right and "at least 10" would not be.
   - They are 1,000 tables of one seed, made from online tables of July 2009, and the bots didn't think there.
   - "Real people pay less than the weak tables, about 10 and not about 20" holds in plain chips too: +10.1 ± 2.1 here and +17.1 ± 1.9 there, 2.5 errors apart. Chips against chips it is "about 10, not about 17".
   - B isn't shown to be better than A here (+3.8 ± 2.1, 1.8 errors). The page says only that A isn't ahead, which is right.

**By the rule in `PICK.md`: A is out on the first line, B holds the first two.** That follows from my figures as well. The third line, the wild bluffer, is still open and I haven't seen it.

**What I couldn't check:** whether the hands were dealt as the plan says (rows only, the files aren't here), and the "one way all evening" column (+6.1, -1.8, +20.6), which I didn't work out.

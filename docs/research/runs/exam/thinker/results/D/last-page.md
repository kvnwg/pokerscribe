# The exam of our best bot with search (`D`): passes: adopted on the owner's word

Played from commit b0fd914f9d0725ba99bb9477edc9e2342d35152f on every machine, by programs built from it.

`second` (1bfd3fde...) sat in the small form of the file, named after the exam had begun and before any hand of its own parts.

**A perfect opponent has looked for hidden holes in this bot, and by his limit there is none:** On the river he wins 14.9 ± 0.8 bb/100 less from D than from its file, on the turn 16.6 ± 1.3 less, so there is no hole by his limit. D isn't unbeatable: his perfect play still brings him 34.7 on the river, against 43.7 from the file. He can't see a hole that opens and closes on the flop. The tables of this exam see some of them: they or the attackers refused our best file without its rare moves (`cut`), which BR6 refuses in every exam when it is made from the fixed file, sat as if it were a thinker (+0.80 ± 0.03 among strong files, +0.03 ± 0.15 at the weak tables).

**Somebody who knows this bot and fools the council's notes:** passed, 40 sets of fooled notes: trap6 wins -0.10 ± 0.08 big blinds a hand more from it than from today's best with the same fooled notes (at most +0.3 bb/100 over a session, 5 allowed); fcpa6 wins +0.01 ± 0.06 big blinds a hand more from it than from today's best with the same fooled notes (at most +0.9 bb/100 over a session, 5 allowed).

**People who bet the least, beside the exam; it decides nothing.** Five ordinary people who bet one big blind after the flop whenever they would have checked. This bot wins +48.91 ± 3.98 from them, today's best +47.65 ± 4.00, the plain file +29.62 ± 3.80. On the same cards this bot wins **+1.26 ± 0.85** more than today's best.

Both bots read the others' bets by `never-all-in+near-all-in+tiny-first`. What is known about the bot without search over the fixed file, and about `cut` and the attackers, was played with `never-all-in+near-all-in`.

Why this verdict:

- a clear win against strong players, in both tests

Try number 2 of a bot that thinks. Before it: `C`, the same bot thinking on the river alone, 26 December 2026: passed on its last page (RESULTS.md).

**The second candidate, the same bot with `raises=average` for its council:** its own test elsewhere says no, so it isn't judged. The new gate for raises is only 0.35 ± 0.37 bb/100 ahead at the weak tables, where 2.5 errors are asked, and clearly behind at `amateur`, by 2.70 ± 0.93 (runs/council/own_plan, read once on 26 December 2026, 14:01 UTC). (commit ccf03bfa8, 26 December 2026, 14:15 UTC)

No bot here has the big-raise patch, which is in our best bot since 26 December 2026: its file wasn't on the machines. This exam judges the thinking alone.

Today's best is `C`, the thinker that sat its exam before this one. That follows from the last page of `C`'s own exam alone, and nothing on a page of this one could change it. Written into the settings before this page was read (commit 6b97bf8cf, 26 December 2026, 21:30 UTC).

bb/100 that this bot wins more than today's best in the same seat on the same cards, one standard error after the ±.

| Five of | Hands a test | Test 1 | Test 2 | Both | In plain chips, both |
| --- | --- | --- | --- | --- | --- |
| copies | 75,000 | +2.71 ± 0.40 | +2.54 ± 0.54 | +2.62 ± 0.34 | +0.17 ± 2.39 |
| small (stranger) | 75,000 | +1.87 ± 0.44 | +1.45 ± 0.35 | +1.66 ± 0.28 | +1.35 ± 2.45 |
| second (stranger) | 75,000 | +2.54 ± 0.36 | +1.78 ± 0.54 | +2.16 ± 0.32 | +1.56 ± 2.26 |
| bot (stranger) | 75,000 | +2.23 ± 0.47 | +1.74 ± 0.44 | +1.99 ± 0.32 | +2.82 ± 2.36 |
| **All strong files** | | +2.34 ± 0.21 | +1.88 ± 0.24 | **+2.11 ± 0.16** | |
| **The strangers alone** | | | | **+1.94 ± 0.18** | |
| formula | 100,200 | -0.12 ± 0.57 | -0.45 ± 0.77 | -0.29 ± 0.48 | -3.19 ± 1.41 |
| amateur | 200,400 | +1.31 ± 0.48 | +1.49 ± 0.98 | +1.40 ± 0.55 | +3.95 ± 1.38 |
| learned | 100,200 | +1.35 ± 0.51 | +0.83 ± 0.61 | +1.09 ± 0.40 | +2.84 ± 1.67 |
| **All weak tables** | | +0.85 ± 0.30 | +0.62 ± 0.46 | **+0.73 ± 0.28** | |

What one strong file wins more when it sits alone among five of the thinking bot (less is better), and what each attacker wins more from it than from a plain file:

| | Figure | Limit, error included |
| --- | --- | --- |
| copies | -2.76 ± 0.40 | |
| small | -1.35 ± 0.35 | |
| second | -2.55 ± 0.41 | |
| bot | -2.03 ± 0.47 | |
| **All of them** | **-2.17 ± 0.20** | 0.75 |
| **The strangers alone** | **-1.98 ± 0.24** | 0.75 |
| fcpa6, more than from our file without search (100,000 hands) | -8.62 ± 1.60 | 5 |
| wide-t, more than from the fixed file (80,000 hands) | -21.96 ± 4.86 | 20 |

The exam's look at itself:

| | Changed moves | Plain chips | Apart |
| --- | --- | --- | --- |
| check-bad | -9.89 ± 0.59 | -9.29 ± 0.91 | -0.60 ± 0.74 |
| check-strong | +3.45 ± 0.28 | +3.58 ± 0.85 | -0.13 ± 0.82 |
| check-weak | +5.73 ± 0.55 | +5.31 ± 0.81 | +0.42 ± 0.62 |

Beside the exam, what this bot wins more than the bot without search, both tests together. It decides nothing:

| | Figure |
| --- | --- |
| copies | +5.85 ± 0.29 |
| small | +3.61 ± 0.27 |
| second | +2.92 ± 0.30 |
| bot | +3.85 ± 0.30 |
| **All strong files** | +4.06 ± 0.15 |
| formula | +0.09 ± 0.55 |
| amateur | +2.46 ± 0.55 |
| learned | +1.43 ± 0.63 |
| **All weak tables** | +1.33 ± 0.33 |
| fcpa6 wins more from this bot than from `C` | -1.61 ± 1.77 |
| wide-t wins more from this bot than from `C` | -6.22 ± 2.73 |

The ten largest hands of a table hold at most 70% of its noise (alone-copies-2).

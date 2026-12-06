# R0-P against B0 on the Mac: the result (read once)

4 Dec 2026. Kevin ran `MAC.md`'s steps on his Mac, free; the manager relayed the summary's
figures at 21:30 UTC, and S1b - 1 records them here. Read once, as pre-registered in `MAC.md`;
nothing is promoted or rejected on it, and nothing in it tunes anything.

## The run

| | |
| --- | --- |
| Machine | Kevin's Mac, arm64, 8 cores (Darwin) |
| Commit | 6f9f68e (main, the bindings built from it) |
| Agent | R0-P: `blueprint:<Mark 3>?tables=<k200>&read=never-all-in&map=1` (`../../roadmap/r0_minus_p.json`) |
| The file | Mark 3, sha256 `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445` (checked by `r0p.py check` before any hand) |
| Base | B0 in the app's seat |
| Method | `tools/compare.py`, duplicate deals, 6,000 hands a table, "replayed 6 times", bb/100 with its SE, decks the units |
| Seeds | `s1b0-r0p-b0-mac` (`../../../seeds.json`), as registered: 1,301,546 to 1,301,556, table i on 1,301,546 + i, each table on its own decks |
| Hands not replayable | 0 at every table |
| Cost | $0 |

## The figures (R0-P minus B0, bb/100, replayed 6 times)

Beside them, 3 Dec's loss split (`../../s0/mac_mark3/RESULT.md`, section 1, "No all-in
reads": the same agent on one seed, 1,300,801, so its tables shared their decks). The two runs
are on other decks, so the difference's SE is the root of the sum of the squares; at the
tables it is computed here from the rounded figures.

| Table | Set | This run | 3 Dec | Difference | z |
| --- | --- | ---: | ---: | ---: | ---: |
| mixed | training | -16.5 ± 6.1 | -6.3 ± 6.5 | -10.2 ± 8.9 | -1.14 |
| stations | training | -66.2 ± 10.8 | -83.5 ± 11.9 | +17.3 ± 16.1 | +1.08 |
| nits | training | +7.8 ± 3.8 | +9.2 ± 3.1 | -1.4 ± 4.9 | -0.29 |
| tags | training | +4.9 ± 4.0 | +3.2 ± 3.9 | +1.7 ± 5.6 | +0.30 |
| lags | training | -10.5 ± 6.1 | -4.5 ± 5.4 | -6.0 ± 8.1 | -0.74 |
| maniacs | training | -32.1 ± 7.7 | -34.9 ± 9.1 | +2.8 ± 11.9 | +0.23 |
| fish247 | training | -15.5 ± 5.2 | -19.3 ± 5.2 | +3.8 ± 7.4 | +0.52 |
| **training, pooled** | 42,000 hands | **-18.3 ± 2.5** | **-19.4 ± 3.3** | **+1.1 ± 4.1** | **+0.27** |
| heldout | held-out | -3.8 ± 5.7 | -12.6 ± 5.5 | +8.8 ± 7.9 | +1.11 |
| regulars | held-out | -4.1 ± 6.1 | -17.3 ± 5.6 | +13.2 ± 8.3 | +1.59 |
| switchers | held-out | -21.3 ± 8.8 | -43.8 ± 8.8 | +22.5 ± 12.4 | +1.81 |
| wildcards | held-out | -30.2 ± 6.8 | -20.7 ± 6.0 | -9.5 ± 9.1 | -1.05 |
| **held-out, pooled** | 24,000 hands | **-14.9 ± 3.5** | **-23.6 ± 4.0** | **+8.7 ± 5.3** | **+1.65** |

The pooled z's (+0.27 and +1.65) are the summary's own, from the unrounded figures.

## The reading (as `MAC.md` fixed it)

- **Agreement with 3 Dec**: |z| is 0.27 for the training tables and 1.65 for the held-out ones,
  both under 3, so the summary printed no `NOTE:`. The run agrees with 3 Dec. No table's z
  reaches 2 either (largest: switchers +1.81, held-out).
- **The start of S1b.0's projection against B0** (ROADMAP 4.1 item 5; R0-P is the anchor with
  P off S1b's default, `../AMENDMENT_P_OFF.md`): **-18.3 ± 2.5 bb/100**, the training tables
  pooled. S1b's table condition needs a projected edge of about +1.5 bb/100. So a candidate
  projects over that bar only if its expected gain over R0-P is over about 19.8 bb/100. By
  `MAC.md`'s rule, S1b.0's result goes to Kevin under that rule before any money is spent on
  S1b. The training tables are B0's own tuning tables, so the figure leans pessimistic (the
  roadmap's hypothesis).
- **The held-out tables** (-14.9 ± 3.5 pooled, per table above): reported only, never a choice
  (`CLAUDE.md`, held-out opponents).
- **Per table** (training): reported. R0-P loses most at stations (-66.2 ± 10.8) and maniacs
  (-32.1 ± 7.7), and wins at nits (+7.8 ± 3.8) and tags (+4.9 ± 4.0), as on 3 Dec.

The manager's summary of it: R0-P is about 15 to 20 bb/100 behind B0 against the bots, as on
3 Dec.

## What isn't here

The summary's other lines (the hands that differ and the agent's decisions per table) weren't
relayed; the per-hand files stay in `~/r0p` on Kevin's Mac until the manager says otherwise.

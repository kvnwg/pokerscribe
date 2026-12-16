# Diagnostic (c) of the free check's stop (16 Dec 2026, $0)

The free check, read once on 16 Dec at 11:31 UTC, stops on item (v): 17 `unmet` decisions in
the searcher's counts, where `plan.json`'s `count_zero` allows none. Beside it, S at one seat
among five copies of Vlm made -35.2 ± 11.8 bb/100. The manager asked for a diagnostic of both
at $0, changing no rule and reinterpreting nothing. This folder is that diagnostic. None of it
is a reading of the free check; the decision between the options goes to Kevin.

Everything ran in one container (4 cores) on Vlm's 1,024M lab file (sha256 25b5c4dd) at k10,
with the readings' read rules (`never-all-in+near-all-in`), 4 threads.

## What it found

1. **The `unmet` decisions are harmless as played.** At an `unmet` decision S plays exactly
   Vlm's probabilities (73 of 73 over four runs of 1,000 deals: 17, 22, 22, 12). 71 are on the
   flop, 65 in limped pots (3 to 21 bb, one of 120 bb), with 2 to 4 players left. A twin
   searcher with 8 times the multiway iterations played from its own solve at 59 of them,
   exactly evenly at 44, with the all-in among its options at 56; its play is 0.69 to 0.74
   (total variation) from Vlm's. The same searcher had them on R0-P at a similar rate (b_lab's
   arena: 25 of 1,256 multiway decisions, 2.0%; here 73 of 2,549, 2.9%).
2. **S's loss among five Vlm is real and is its multiway search.**
   - The harness: Vlm at one seat among five Vlm, 120,000 hands: -0.1 ± 1.96 (D1). The
     diagnostic build reproduces the reading's counting run exactly (D2). Every S decision of
     D2 and D3 (39,171) sits at S's seat, its history and board the hand's, the action taken
     one S gave a chance. No seat or position bug.
   - Fresh seeds (D3, 18,000 hands): S -23.7 ± 6.9 (z -3.4); Vlm in S's place on the same
     cards +1.2 ± 4.9; S minus Vlm -24.9 ± 7.4. With the reading's seed (24,000 hands): S
     -26.6 ± 6.0, S minus Vlm -28.7 ± 6.3.
   - S minus Vlm by the kind of hand (fresh seeds): where S searched a pot of three or more
     (1,420 hands) -391 ± 68 bb/100 of those hands, -30.8 over all hands; pots of two +36 ± 31
     (+5.9 over all); elsewhere S plays Vlm (0). Limped pots -59.2 ± 12.6, raised -8.4 ± 9.2.
     By position BB -80.6 ± 23.5, CO -28.6 ± 14.7, SB -24.5 ± 20.0, HJ -9.5 ± 16.1, UTG -8.7 ±
     11.5, BTN +2.4 ± 21.1.
   - D4, S with `multi=off` (Vlm plays pots of three or more) on one seed: +5.6 ± 8.9 among
     five Vlm, -0.1 ± 9.6 against Vlm on the same cards. S minus S_off -35.2 ± 10.0, all of it
     in the multiway hands, -34.3 of it in the 176 where S moved all-in after the flop.
   - The seven tables' +13.68 ± 4.45 is against the tuning bots, not a blueprint; their
     reports don't split by kind of hand, so the multiway search's part there isn't measured.
3. **Why: the multiway solve barely trains the searcher's own decision.** The solve starts at
   the round's start, keys the searcher's rows by its exact hand (1,000 or more live combos)
   and runs batched external-sampling Linear MCCFR with simple averaging: a row's regrets move
   only in the searcher's own traversals that reach it (its hand dealt and the opponents'
   sampled actions on the real line), its average strategy in every other player's traversal
   that reaches it (that player explores all its own actions). D6 counted both at the row S
   played, for each of 205 multiway decisions: a median of **3 regret updates** in 6,976
   iterations, 19 average updates. Every update had values not all 0, so the row is rarely
   reached, not evenly valued.

   | Regret updates at S's row | Decisions | Exactly even | S's all-in probability | Vlm's |
   | --- | --- | --- | --- | --- |
   | 0 | 35 | 35 | 0.211 | 0.000 |
   | 1 to 2 | 50 | 7 | 0.362 | 0.014 |
   | 3 to 9 | 59 | 0 | 0.284 | 0.003 |
   | 10 to 49 | 47 | 0 | 0.228 | 0.001 |
   | 50 or more | 14 | 0 | 0.045 | 0.000 |

   Over four runs S took the all-in at 618 of 2,476 multiway decisions (25%), 101 of them from
   exactly even rows. The hand is not rare in the solve's range (D5-w: a median 1.43 times one
   live combo's share). A row without average weight is not the cause: counting it as `unmet`
   (D5-z) changed 7 decisions, S_fix minus S +2.2 ± 1.9. More iterations alone doesn't train
   it: the twin at 8 times still played exactly evenly at 44 of 59.

## The runs

| Run | Seed | Deals | Agent 1 | Build | Wall |
| --- | --- | --- | --- | --- | --- |
| D1 | 1,316,001 | 20,000 | Vlm (both builds) | reading, diag v1 | minutes |
| `vlm-SEED` | each S run's | 1,000 | Vlm (the paired control) | diag v1 | about 8 s |
| D2 `d2-s-1302949` | 1,302,949 | 1,000 | S (the counting run's command) | diag v1 | 43 min |
| D3 `d3-s-131601x` | 1,316,011 to 3 | 1,000 each | S | diag v1 | 39 to 42 min |
| D4 `d4-off-1316011` | 1,316,011 | 1,000 | S with `multi=off` | diag v1 | 31 min |
| D5-z `d5-z-1316011` | 1,316,011 | 1,000 | S, a row without weight `unmet` | diag v2 | 37 min |
| D5-w `d5-cur-1316011` | 1,316,011 | 300 | S, the rows noted | diag v4 | 12 min |
| D6 `d6-watch-1316011` | 1,316,011 | 300 | S, its rows' updates counted | diag v5 | 14 min |

Seeds: `seeds.json`'s `s1b-route-l-diagnostic-c` (1,316,001 to 1,316,020, in the block's
later part), registered after the runs: they were taken from an unallocated part by mistake
instead of S1b's own, and are kept as used. D2 reuses the reading's counting seed (1,302,949).

S is the reading's searcher, letter for letter:
`search6:$V?tables=$K10&read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&mcache=32&leaf=$V.leaf&map=1`.
S_off: `multi=off` and no `mcache=` (refused without a multiway search; the first D4 attempt
stopped on it in 6 s). Each run: `search table-match --strategies "$V?read=$R,AGENT" --map on
--deals N --seed SEED --tables $K10 --threads 4`, agent 1 at one seat among five Vlm, 6
rotations a deal. The leaf tables were rebuilt from the plan's command and seed (1,302,957; the
plan's file is on the second container): header equal to the reading's, bytes not (4 threads).

## The build

`diag.patch` applies to the reading build's commit (7b86c0f, `plan.json`'s). It is not part of
the engine. With no `PS_DIAG_*` variable set it plays as the reading build (D1's reports equal
but the load time; D2 gives the reading's figure and counts exactly; D5-w's and D6's 1,800
hands each equal D3's first 300 deals). Its versions, each adding to the last:

- v1 (fcbe5b5): `PS_DIAG_HANDS` (every hand) and `PS_DIAG_DECISIONS` (every searcher
  decision: street, pot, kind, result, its probabilities and Vlm's); `PS_DIAG_TWIN_MULT=k`, a
  twin with k times the multiway iterations asked at each `unmet` decision.
- v2: each multiway row's average weight; `PS_DIAG_ZERO_UNMET` counts a row without weight as
  `unmet`.
- v3, v4: each multiway row's current strategy and the hand's weight and share of the
  searcher's range in the solve.
- v5 (the file here): `PS_DIAG_WATCH`, the solver counts at the searcher's rows its regret
  updates, those with a value not 0, and its average updates.

Build: `git apply diag.patch` on 7b86c0f, then `cargo build --release --locked -p search --bins`.

## The tools (standard library Python)

- `analyze.py DIR...`: S and S minus Vlm by position and kind of hand, the decision counts,
  the distance from Vlm, every `unmet` decision with the twin's play.
- `pool.py A:B...`: a paired difference pooled over seeds by kind of hand, with the all-in hands
  apart.
- `rows.py D5W S`: the rows' notes of D5-w, and the check that its hands equal S's.

## Results (`results/`)

`report-RUN.json` (each run's arena report), `analyze-*.json`, `pool-*.json`, `rows-d5w.json`,
`watch-d6.json`, `d1-*-build.json`, `runs.jsonl` (starts and ends), `leaf-header.json` and
`leaf.sha256`. The per-hand and per-decision logs (about 6.5 MB a run) stayed in the
container; the commands and seeds above make them again.

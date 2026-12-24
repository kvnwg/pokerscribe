# Is this searcher any good?

`search6:M1.bps?read=never-all-in+near-all-in&multi=average&miters=6976/33984/4096&mfocus=on&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 677 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 20 river, two players | 3.3 ± 0.5 | 0.3 ± 0.0 | 2.9 ± 0.5 | 0.54 -> 0.06 | 0.07 s | passes |
| 20 river, three players | 8.7 ± 1.8 | 14.2 ± 2.8 | -5.5 ± 3.7 | 1.67 -> 0.55 | 0.04 s | **FAILS** |
| 20 turn, two players | 1.9 ± 0.6 | 0.4 ± 0.0 | 1.6 ± 0.6 | 0.25 -> 0.04 | 16.35 s | passes |
| 20 flop, two players | 1.8 ± 0.3 | 0.6 ± 0.0 | 1.2 ± 0.4 | 0.24 -> 0.04 | 1.70 s | passes |

No cheap reference, so not checked: rivers with four or more, turns and flops with three or more. The flop's says
nothing about the leaf tables.

## B. How well it guesses the others' cards

Bits over a blind guess; below 0 is worse than blind. Bar: not below 0 by more than 2 errors, and among copies at least
80% of the plain file's guess. 932 seconds.

| Table | Flop | Turn | River | Left out of the solve | Bar B |
| --- | --- | --- | --- | --- | --- |
| copies | +2.03 ± 0.09 | +2.23 ± 0.19 | +2.36 ± 0.53 | 0%, 0%, 0% | passes |
| copies, read by the plain file | +2.03 ± 0.09 | +2.43 ± 0.18 | +2.59 ± 0.41 | | |
| mixed | -3.52 ± 0.33 | -4.04 ± 0.57 | -4.27 ± 1.18 | 42%, 51%, 52% | **FAILS**: flop, turn, river |
| stations | -5.12 ± 0.24 | -5.30 ± 0.36 | -4.75 ± 0.81 | 54%, 58%, 58% | **FAILS**: flop, turn, river |
| nits | +0.13 ± 0.23 | -0.65 ± 0.43 | -0.07 ± 0.84 | 9%, 18%, 12% | passes |
| tags | +0.01 ± 0.25 | -1.19 ± 0.52 | -2.15 ± 1.24 | 10%, 22%, 36% | **FAILS**: turn |
| lags | -3.09 ± 0.33 | -3.57 ± 0.54 | -3.73 ± 1.02 | 36%, 40%, 44% | **FAILS**: flop, turn, river |
| maniacs | -5.64 ± 0.32 | -5.19 ± 0.61 | -6.15 ± 1.08 | 63%, 61%, 70% | **FAILS**: flop, turn, river |
| fish247 | -3.99 ± 0.28 | -4.41 ± 0.42 | -4.42 ± 0.77 | 43%, 48%, 53% | **FAILS**: flop, turn, river |

## C. Thin rows and all-ins

Over its own decisions after the flop, in hands it plays at the eight tables. 523 seconds.

| | Found | Bar C | |
| --- | --- | --- | --- |
| Rows with under 50 updates, three or more players | 2.0% of 102 | under 10% | passes |
| All in, pots of two | 2.6% of 162, the file 0.5% | at most 2.1% | **FAILS** |
| All in, pots of three or more | 2.5% of 102, the file 2.5% | at most 6.1% | passes |


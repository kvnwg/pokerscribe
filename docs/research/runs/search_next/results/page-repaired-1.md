# Is this searcher any good?

`search6:M1.bps?read=never-all-in+near-all-in&blind=0.2&multi=average&miters=6976/33984/32768&mfocus=on&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 950 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 20 river, two players | 3.0 ± 1.0 | 0.3 ± 0.0 | 2.7 ± 1.0 | 0.44 -> 0.06 | 0.18 s | passes |
| 20 river, three players | 10.4 ± 3.1 | 4.3 ± 0.6 | 6.1 ± 2.8 | 1.02 -> 0.24 | 0.35 s | passes |
| 20 turn, two players | 1.6 ± 0.4 | 0.3 ± 0.0 | 1.2 ± 0.4 | 0.16 -> 0.03 | 30.73 s | passes |
| 20 flop, two players | 1.6 ± 0.3 | 0.5 ± 0.0 | 1.1 ± 0.3 | 0.22 -> 0.04 | 2.40 s | passes |

No cheap reference, so not checked: rivers with four or more, turns and flops with three or more. The flop's says
nothing about the leaf tables.

## B. How well it guesses the others' cards

Bits over a blind guess; below 0 is worse than blind. Bar: not below 0 by more than 2 errors, and among copies at least
80% of the plain file's guess. 178 seconds.

| Table | Flop | Turn | River | Left out of the solve | Bar B |
| --- | --- | --- | --- | --- | --- |
| copies | +1.86 ± 0.08 | +2.08 ± 0.19 | +2.41 ± 0.42 | 0%, 0%, 0% | passes |
| copies, read by the plain file | +2.03 ± 0.09 | +2.58 ± 0.19 | +2.55 ± 0.51 | | |
| mixed | -0.35 ± 0.13 | -0.49 ± 0.26 | -0.77 ± 0.48 | 0%, 0%, 0% | **FAILS**: flop |
| stations | -0.97 ± 0.09 | -0.99 ± 0.16 | -0.91 ± 0.33 | 0%, 0%, 0% | **FAILS**: flop, turn, river |
| nits | +0.73 ± 0.12 | +0.51 ± 0.23 | +0.54 ± 0.49 | 0%, 0%, 0% | passes |
| tags | +0.79 ± 0.12 | +0.43 ± 0.27 | +0.39 ± 0.67 | 0%, 0%, 0% | passes |
| lags | -0.32 ± 0.12 | -0.33 ± 0.25 | -0.70 ± 0.37 | 0%, 0%, 0% | **FAILS**: flop |
| maniacs | -0.94 ± 0.12 | -0.72 ± 0.28 | -1.64 ± 0.35 | 0%, 0%, 0% | **FAILS**: flop, turn, river |
| fish247 | -0.67 ± 0.10 | -0.77 ± 0.17 | -0.62 ± 0.32 | 0%, 0%, 0% | **FAILS**: flop, turn |

Limps by the others in these hands: 4223, of which the file's tree reads 0 as a raise.

## C. Thin rows and all-ins

Over its own decisions after the flop, in hands it plays at the eight tables. 604 seconds.

| | Found | Bar C | |
| --- | --- | --- | --- |
| Rows with under 50 updates, three or more players | 1.9% of 104 | under 10% | passes |
| All in, pots of two | 3.2 ± 1.4% of 113, the file 0.1% | at most 1.3% | **FAILS** |
| All in, pots of three or more | 2.1 ± 1.0% of 104, the file 2.6% | at most 6.1% | passes |


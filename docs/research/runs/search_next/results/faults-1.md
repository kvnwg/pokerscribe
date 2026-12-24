# Is this searcher any good?

`search6:M1.bps?read=never-all-in+near-all-in&multi=average&miters=6976/33984/4096`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 93 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 20 river, three players | 7.4 ± 0.9 | 76.4 ± 15.5 | -69.0 ± 15.4 | 1.01 -> 2.97 | 0.04 s | **FAILS** |

No cheap reference, so not checked: rivers with four or more, turns and flops with three or more. The flop's says
nothing about the leaf tables.


# Is this searcher any good?

`search6:M1.bps?read=never-all-in+near-all-in&multi=average&miters=6976/33984/4096&mfocus=on&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 93 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 20 river, three players | 8.7 ± 1.8 | 14.2 ± 2.8 | -5.5 ± 3.7 | 1.67 -> 0.55 | 0.04 s | **FAILS** |

No cheap reference, so not checked: rivers with four or more, turns and flops with three or more. The flop's says
nothing about the leaf tables.


# Compared with the first

`search6:M1.bps?read=never-all-in+near-all-in&multi=average&miters=6976/33984/4096&mfocus=on&mkeys=bucket`

- river, three players: 62.1 ± 14.6 % of the pot less given up, +2.41 ± 0.47 big blinds


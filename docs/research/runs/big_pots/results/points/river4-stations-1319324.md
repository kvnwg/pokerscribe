# Is this searcher any good?

`search6:strategy.bps?read=never-all-in+near-all-in&streets=river&blind=0.2&multi=average&miters=6976/33984/32768&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 518 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 120 river, four players | 7.1 ± 1.7 | 3.7 ± 0.4 | 3.4 ± 1.7 | 1.13 -> 0.23 | 0.29 s | **FAILS** |

No cheap reference, so not checked: rivers with five or more (of four: `--kinds river4`), turns and flops with three or more. The flop's says
nothing about the leaf tables.


# Is this searcher any good?

`search6:strategy.bps?read=never-all-in+near-all-in&streets=river&blind=0.2&multi=average&miters=6976/33984/524288&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 518 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 120 river, four players | 7.1 ± 1.7 | 1.3 ± 0.4 | 5.8 ± 1.7 | 1.13 -> 0.09 | 4.50 s | passes |

No cheap reference, so not checked: rivers with five or more (of four: `--kinds river4`), turns and flops with three or more. The flop's says
nothing about the leaf tables.


# Compared with the first

`search6:strategy.bps?read=never-all-in+near-all-in&streets=river&blind=0.2&multi=average&miters=6976/33984/524288&mkeys=bucket`

- river, four players: 2.4 ± 0.2 % of the pot less given up, +0.14 ± 0.01 big blinds


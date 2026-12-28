# Is this searcher any good?

`search6:strategy.bps?read=never-all-in+near-all-in&streets=river&blind=0.2&multi=average&miters=6976/33984/32768&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 293 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 120 river, three players | 1.8 ± 0.2 | 2.2 ± 0.1 | -0.4 ± 0.2 | 0.23 -> 0.21 | 0.21 s | **FAILS** |

No cheap reference, so not checked: rivers with five or more (of four: `--kinds river4`), turns and flops with three or more. The flop's says
nothing about the leaf tables.


# Is this searcher any good?

`search6:strategy.bps?read=never-all-in+near-all-in&streets=river&blind=0.2&multi=average&miters=6976/33984/524288&mkeys=bucket`

## A. What the played move gives up

One round against a best reply to a converged solve, in % of the pot (± one standard error). Bar: it gives up less than
the file by 2 errors, and at most 5%. 293 seconds.

| Spots | The file | The searcher | Gained | In big blinds | A solve | Bar A |
| --- | --- | --- | --- | --- | --- | --- |
| 120 river, three players | 1.8 ± 0.2 | 0.7 ± 0.1 | 1.1 ± 0.2 | 0.23 -> 0.08 | 3.19 s | passes |

No cheap reference, so not checked: rivers with five or more (of four: `--kinds river4`), turns and flops with three or more. The flop's says
nothing about the leaf tables.


# Compared with the first

`search6:strategy.bps?read=never-all-in+near-all-in&streets=river&blind=0.2&multi=average&miters=6976/33984/524288&mkeys=bucket`

- river, three players: 1.5 ± 0.1 % of the pot less given up, +0.13 ± 0.01 big blinds


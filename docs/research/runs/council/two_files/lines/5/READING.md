# Two files, the one reading: machine 5's part, played and not read ($0)

`rows-M5.tar.gz` holds the rows, `reading-steps.txt` the times. Nobody has opened a row here. What was checked: the number of files, the number of lines (41 in each table, 72,001 in line e: three attackers, 24,000 deals each), and that the packed files are the same as the ones on the machine.

| | |
| --- | --- |
| Program | Commit `2b786a375`, built 21:37 UTC. The later commits up to `40301bfe7` change no play of these arms: they refuse two kinds of names that nobody plays here, and they change the strangers and the reader |
| Prices | `prices.txt` of commit `edb39eb0c` (21:56 UTC), fetched at 21:57 UTC. The copy that was used is in the pack and is the same as the one on the page's branch |
| Our strong file | Machine 5's own, 29.4 million rounds, sha256 `921188b58d672d92...` |
| `gr10` | Machine 5's own, the second training of it, seed 1,318,738, 21.3 million rounds in 2,400 s, sha256 `a920dc410a1d53b7...` |
| Honest tables | learned, folk, gut, blocks 4 to 6: today's bot, V2= at 0.16, T and V with `gr10`. 36 files |
| The exam's seating | formula, amateur, learned, blocks 0 to 3: today's bot, T and V with `gr10`. 36 files |
| Line e | `gr10` alone with four formula players and an attacker (`fcpa6`, `off6`, `trap6`), 24,000 deals each, beside our strong file in the same seat. Asked for in `b3ebb9154`, played with the program of `2b786a375`: the step is word for word the same in both |
| Time | The tables 21:38 to 22:48 UTC, line e 22:52 to 23:04 UTC, 4 cores, no stop and no repeat |

**Two things the reader should know**

1. **This `gr10` had fewer rounds than machine 4's:** 21.3 million instead of 29.1 million (0.73) in the same 2,400 s. Memory wasn't the reason. I don't know the reason. If the two trainings disagree, that is one difference between them besides luck.
2. **V2= isn't played at the exam's seating.** The script leaves it out there. The page says V2= plays "on all those cards too". No line of the rule needs it there.

`gr10` doesn't have to be played again: line c holds at the played prices (`f863c52ab`). Both files, the card tables and the program are still on this machine, and the same command keeps what is played.

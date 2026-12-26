# The test: does full search on `big-tree` win against strangers?

**Written on 26 December 2026, before the first counted hand.** $0, free machines with 4 cores. It adopts nothing and changes no gate. ± is one standard error, bb/100.

**In one sentence:** our best file plays its hands, and on the flop, turn and river of a pot of two it works its move out anew; how much more does it win than the file alone, against players who learned with other card groups?

`big-tree` itself plays here, in its small form: 0.99 GB, every number the same. The owner allowed a locked copy for the test machines on 25 December. The council isn't in this test.

## Who plays

| | |
| --- | --- |
| **`big-tree`** | Our best file: tree `six-mwi`, 200 card groups, 1,438.5 million rounds |
| **B** | The outside bot's file in its small form, 200 card groups. Somebody else's program, tree, sizes and card groups. In plain play it is 1.23 ± 0.10 ahead of `big-tree` |
| **O** | A stranger of our own making (`other.bps`): `big-tree`'s tree, its own 60 card groups, 40 minutes of training. A weaker player |
| **A** | A coarse lab file (`base.bps`): the same tree, 60 other card groups, 40 minutes |
| **`full`** | Search on the flop, turn and river in pots of two. Leaf values on the spot, no tables: @LIVE@ on the flop, @LIVE_TURN@ on the turn, the river to its end. 20% blind guess |
| **`river`** | Search on the river alone, the kind that failed in the exam on R4. It explains, it decides nothing |

Both searchers sit on the same file and are priced on the same hands.

**How it is counted:** by `../exam/thinker/README.md`. The searcher plays its hands. Wherever its mix of moves differs from its file's, both are played out @PAIRS@ times with the file in the seat. The sum is on average exactly what search wins. The figure is "all hands averaged"; the plain chips on the same cards stand
beside it as a check. The unit of the error is a table number (@HANDS@ hands).

| Row | In the seat | The five others | Seed | What for | Hands |
| --- | --- | --- | --- | --- | --- |
| `outside` | `big-tree` | B | 1,318,932 | **decides** | @N1@ |
| `strangers` | `big-tree` | O | 1,318,931 | **decides** | @N2@ |
| `formula`, `amateur`, `learned` | `big-tree` | weak players, tuning seed 1,316,700 | 1,318,934 to 936 | a brake | @N3@ each |
| `copies` | `big-tree` | itself | 1,318,933 | explains | @N4@ |
| `fine-other` | B | O | 1,318,938 | explains: the other fine file | @N5@ |
| `coarse` | A | B | 1,318,937 | explains: a coarse file | @N6@ |


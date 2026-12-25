# The lab test: does full search win against strangers, also on a fine file?

**Written on 25 December 2026, before the first counted hand.** $0, one free machine with 4 cores. It adopts nothing and changes no gate. ± is one standard error, bb/100.

**In one sentence:** our bot's file plays its hands, and on the flop, turn and river of a pot of two it works its move out anew; how much more does it win than the file alone, against players
who learned with other card groups?

## What is played

| | |
| --- | --- |
| **A, the lab file** | `base.bps`: today's tree (`six-mwi`), 60 card groups, 40 minutes of training on 4 cores. A coarse file |
| **B, the fine file** | The outside bot's file in its small form: 200 card groups, 20,000 million rounds of training. It is about as strong as `big-tree`. River search lost on it before |
| **O, the stranger of our own making** | `other.bps`: A's tree, but its own card groups and its own training |
| **`full`** | Search on the flop, turn and river in pots of two. Leaf values on the spot, no tables: LIVE on the flop, LIVE_TURN on the turn, the river to its end. 20% blind guess |
| **`river`** | Search on the river alone, as in the exam that failed. It explains, it decides nothing |

`full` and `river` sit on the same file and are priced on the same hands.

**How it is counted:** by `../exam/thinker/README.md`: the searcher plays its hands, and wherever its mix of moves differs from its file's, both are played out 1,000 times with the file in the seat. The sum is on
average exactly what search wins. The figure is "all hands averaged". Before that instrument was taken over, a second one of my own agreed with whole hands (-46.67 ± 0.40 and -45.87 ± 0.37 for a bot that gives up in every pot of two).

| Row | In the seat | The five others | Seed | What for |
| --- | --- | --- | --- | --- |
| `outside` | A | B | 1,318,932 | **decides** |
| `strangers` | A | O | 1,318,931 | **decides** |
| `fine-ours` | B | A | 1,318,937 | **decides** |
| `fine-other` | B | O | 1,318,938 | **decides** |
| `formula`, `amateur`, `learned` | A | weak players, tuning seed 1,316,700 | 1,318,934 to 936 | a brake |
| `copies`, `fine-copies` | A, B | itself | 1,318,933, 939 | explains |
| `fine-learned` | B | weak players | 1,318,940 | explains |


# The test: does full search on `big-tree` win against strangers?

**Written on 26 December 2026, before the first counted hand.** $0, free machines with 4 cores. It adopts nothing and changes no gate. ± is one standard error, bb/100.

**In one sentence:** our best file plays its hands, and on the flop, turn and river of a pot of two it works its move out anew; how much more does it win than the file alone, against players who learned with other card groups?

`big-tree` itself plays here, in its small form: 0.99 GB, every number the same. The manager passed on the owner's yes to a locked copy for the test machines (26 December, 00:07 UTC; the fingerprint is in `../lab_machine/files.json`). The council isn't in this test.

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
| `strangers` | `big-tree` | O | 1,318,931 | a brake | @N2@ |
| `formula`, `amateur`, `learned` | `big-tree` | weak players, tuning seed 1,316,700 | 1,318,934 to 936 | a brake | @N3@ each |
| `copies` | `big-tree` | itself | 1,318,933 | explains | @N4@ |
| `fine-other` | B | O | 1,318,938 | explains: the other fine file | @N5@ |
| `coarse` | A | B | 1,318,937 | explains: a coarse file | @N6@ |
| `fcpa6`, `wide-t` | five times `big-tree` | the usual attacker, alone, who knows the bot he sits with, search and all | 1,318,940 and 1,318,941 | a first look, explains | @N8@ |
| `guess` | `big-tree` | B | 1,318,939 | explains, last: other blind shares (0.05, 0.5, and 0.2 with 0.6 after an odd size) beside `full` on the same hands | @N7@ |

`outside` is played first and to its end, then the brakes.

## How it is read (written before any counted hand)

Only `full` is judged. The rows are opened once, when `outside` has its full length, or at 09:00 UTC with the table numbers it has by then.

1. **Yes, search wins against strangers:** at `outside`, `full` is at least 2.5 errors above zero **and** at least +1, and none of the four brakes (`strangers` and the three weak kinds) is 2.5 errors below zero.
2. **No, stop this form of the road:** `outside` is 2.5 errors below zero, or `outside` plus 2 errors is under +1. Less than +1 isn't worth a searcher.
3. **The flop and the turn must earn it:** if `full` minus `river` at `outside` isn't above zero, there is no reason to pay for more than the river, and the road ends there too.
4. **Neither:** `outside` is played once more, as many hands on fresh table numbers. Both halves together are then read at 2.8 errors instead of 2.5. After that it is a no. There is no third time.
5. A brake 2.5 errors below zero turns a yes into "neither", and the page says which.

`outside` decides alone because it is the only strong stranger here. That was the independent reviewer's advice (`REVIEW_1.md` on `claude/weak-seats-1`). `strangers` learned for 40 minutes: winning from it is easy.

@CHANCES@

**Before it is read:** `odd` must be 0 in every row (the bot, asked about all its hands at once, says the same for the one it holds). The plain chips on the same cards must lie within 3 errors of the forks. If not, the instrument is looked at first and nothing is read as a result.

**What it can't say, whatever comes out:**

- Little about attackers (`fcpa6` and `wide-t` get short rows here, to see their price and a first figure), and nothing about the council with search under it. Both are steps of their own (`README.md`, section 4).
- Two kinds of strangers are two. The exam has more, and it judges.
- `strangers` is `big-tree`'s own tree with other card groups: a stranger in the cards, a relative in the sizes. `outside` is a stranger in everything, so where the two differ, `outside` is the one to believe.
- The exam's judging seeds aren't touched, and nothing here was tuned on a counted row. The setting was chosen by `programs/settings_rule.md` on practice flops.

## Reading the rows

`python3 ../exam/thinker/read.py full,river FILES`, and `programs/practice_read.py` for the times.

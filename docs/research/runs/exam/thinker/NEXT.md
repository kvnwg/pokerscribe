# The exam after `five`'s: today's best bot with every small part that has passed its own test

**Status, 27 December 2026, 03:20 UTC: being prepared, nothing is played.** The kit, its reader and their tests are written, the sizes wait for practice hands, and what is in the bot waits for the parts' own tests. $0. It starts only by the manager's word.

## A question before `B` goes in: it may lose at the weak tables

`B` (the leaning search on the last card) was held against the plain file and against the older river search. **What it would replace is another one:** today's best bot already plays the last card by `known=0.01` (`C`'s rule). Both were held against the same older search, on rivers of their own, so one can be taken from the other (`runs/anchored`, `results/judge-known.txt` and `results/choose-ab.txt`; bb/100, no council on top):

| Five of | `C` over the older search | `B` over the older search | **So `B` over `C`, about** |
| --- | ---: | ---: | ---: |
| The outside bot | | | +0.31 ± 0.09 (on the same rivers) |
| Our own small stranger | +2.08 ± 0.21 | +1.79 ± 0.21 | -0.29 ± 0.30 |
| Copies | -0.33 ± 0.30 | +2.36 ± 0.22 | +2.69 ± 0.37 |
| `formula` | +1.15 ± 0.29 | +0.38 ± 0.34 | -0.77 ± 0.45 |
| `amateur` | +2.72 ± 0.36 | +0.38 ± 0.40 | **-2.34 ± 0.54** |
| `learned` | +0.42 ± 0.21 | -0.16 ± 0.29 | -0.58 ± 0.36 |
| **The three weak tables** | | | **-1.23 ± 0.26** |

- **What speaks against reading too much into it:** other cards, and no council. In our bot the council plays most of those rivers itself (it is open on 83 to 86 of 100 at `formula` and `amateur`, 44 at `learned`), so what is left of it may be a quarter.
- **What can settle it for nothing:** `claude/anchored-1` plays `C` beside `B` on the same rivers at the five other tables now, so `B` less `C` is in those rows. And its program can play `ARMS="river d"` at `amateur` under the council: what would really change in our bot. Its rule for "every street" asks about weak tables too, but against `B` on the river, not against today's best.

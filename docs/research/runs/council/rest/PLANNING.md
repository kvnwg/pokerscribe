# Is the method the roof? The fairy that plans ahead ($0, lab file)

**Status, 30 December 2026, 10:20 UTC: the first word, not yet told.** The plan stood here before the first counted hand (09:42 UTC). Nothing here adopts anything. The folk's sealed people aren't touched.

**The first word** (the folk, 32 sessions, read at 10:20 UTC; `reading-planning-first.txt`): the fairy that plans ahead wins **33.9 ± 14.0 more** than the one that doesn't, 2.4 errors. The rule asks for 40 and 2.5 errors, and "near its roof" isn't it either, so 32 more sessions play now and all 64 are read once more, at about 11:00 UTC.

| The folk, bb/100 more than our file | Priced | In chips |
| --- | ---: | ---: |
| 6. The truth | +33.1 ± 14.2 | +27.2 ± 21.6 |
| Beside it: our file as a fifth plan | +59.6 ± 15.1 | +78.9 ± 24.2 |
| **7. The truth, planning ahead** | **+67.0 ± 17.9** | +106.3 ± 29.5 |
| Rung 7 less rung 6 | +33.9 ± 14.0 | +79.1 ± 23.4 |

- **So +39 wasn't the roof as it looks now:** both ways of making our own later moves more sensible stand about twice as high as rung 6. The cheap one, our file as a fifth plan, has most of it already (rung 7 less it: +7.4 ± 18.8). None of this is told yet.
- The chips lean further the same way: 45 ± 20 more than the price says, 2.2 errors, inside the check's 2.5. Rung 6 is the ladder's own to the last digit in 32 of 32 sessions.

**The question** (the manager, 08:51 UTC). At the folk, who are made of real people, somebody who knows all five players by heart wins only +39 ± 14 bb/100 more than our file (rung 6 of the [ladder](README.md)), and B has +34 ± 7 of it already. Is that all there is to win from people, or does the fairy only play badly?

**Like you're five.** A fairy knows by heart what each kid at the table will do. Still she wins only a small pile of sweets. Maybe because she thinks of this move alone and never says "and then I will do that". Now we let her think of her next moves too. If her pile grows a lot, thinking ahead is the next big thing to teach our robot. If not, there is little more to win from real people.

## How the fairy decides today

The manager read it as: she prices one move and lets our file play the rest. That is right for the **price** and not for her **choice**:

- **Her choice (rung 6):** she tries each move on 24 and then 72 deals. The five go on by their own ways. Our later moves follow the best of four simple plans, fixed at the start (`src/playout.rs`); our file isn't one of them. So she never thinks "if they check to me, I will bet, for this one folds too much".
- **The price:** each move that isn't the file's is played out 60 times against the very players, our file going on after both moves. Added up over all of a hand's decisions, that is what she wins more than the file, whatever she plans, for each later move of hers is priced at its own turn. So the price is fair to a fairy that plans, too. The chips, which know nothing of prices, stand beside it as the check.

## The three rungs, on the same cards

| Rung | Words in `room` | In her play-outs our later moves are |
| --- | --- | --- |
| 6. The truth | `see=truth&margin=0&hedge=0` | the best of four simple plans |
| Beside it | the same with `plans=file` (an old word) | the best of five, the fifth is our own file |
| **7. The truth, planning ahead** | the same with `later=16` (new, `src/planning.rs`) | **chosen anew each time** as in rung 6, by 16 deals (4, then 12), knowing the players' ways and what everybody did on the way |

- She sees no cards. What the others hold is read anew at each later decision from what they did in the play-out. Two tests (`tests/planning.rs`): other cards in the others' hands change nothing, and where nothing is left to decide she makes the very moves of rung 6.
- **She isn't perfect.** 16 deals are few, and her later self goes on by the simple plans again. So rung 7 is a floor under what planning can bring, not a ceiling.
- **Measuring only.** Somebody who knows the players may never sit in an exam, and `later=` is a word of the program `room` alone: no council's name can hold it.

**Cards:** the ladder's own (seeds 1320656 to 1320659, tables 1316671, folk 1317849), sessions of 300 hands. The folk first, 32 sessions, then `formula`, `amateur` and `learned`, 32 each. No new seeds.

**Time, from a miniature** (practice cards, 4 sessions a table, 09:35 UTC): 4 minutes 13 seconds at the folk and 1 minute 32 seconds at `formula`, on 4 cores. So about 34 minutes for the folk and 12 for each of the others, **about 70 minutes in all.** A move of rung 7 takes 0.33 s at the folk and 0.09 s at `formula`, one core.

**What the miniature hints** (4 sessions, it decides nothing): at the folk +46 ± 21 for rung 6, +85 ± 14 with the fifth plan, +119 ± 38 for rung 7; at `formula` +491 ± 58, +673 ± 56, +1505 ± 166. In chips the same picture (+144 ± 38 and +1315 ± 218 for rung 7).

## How it is read (before the first counted hand)

The figure is rung 7 less rung 6 **at the folk**, priced, session by session, after 32 sessions.

| What it says | The rule | What follows |
| --- | --- | --- |
| **Far above** | 40 bb/100 or more (as much as all of rung 6), and 2.5 errors | Planning ahead against weak players is the next big project |
| **Near its roof** | The figure and 2 errors more stay under 40 | The council is near its roof with real people. The next hours go to strong tables and other stack sizes |
| **Not told** | Anything else | 32 more sessions at the folk (32 to 63 of the same seeds), and all 64 are read once more by the same rule. Whatever is still open then stays open and is said so |

- The exam's three stand beside it and decide nothing: they say whether planning pays against odd players too.
- `plans=file` is read beside them: it is cheap, and a council can already have it. If it brings half of rung 7's gain at the folk or more, the step is in our own later moves being sensible at all, not in knowing the players again and again. Before the flop alone the council has tried it and lost by it (`../own_plan/README.md`), so it would need its own test.
- **Checks:** rung 6 has to be the ladder's own to the last digit on the sessions that both have played, and the chips have to agree with the price within 2.5 errors. If either fails, nothing is claimed.
- **What it can't say:** what planning would bring a council that has to learn who sits there. The fairy knows it. The share of a rung that a council gets has been small at the exam's tables and large at the folk (B has 34 of 39).

```
bash docs/research/runs/council/rest/planning.sh FILE CARDS ROOM 32          # the folk first, then the exam's three
python3 planning.py FOLDER                                                  # the reading
```

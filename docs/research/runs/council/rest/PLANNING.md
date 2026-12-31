# Is the method the roof? The fairy that plans ahead ($0, lab file)

**Status, 30 December 2026, 11:26 UTC: read, all four tables** (the folk 64 sessions, read twice as the rule says, at 10:20 and 10:56; the exam's three 32 each, at 11:25). The plan stood here before the first counted hand (09:42 UTC). Nothing here adopts anything. The folk's sealed people aren't touched.

**The answer: no, deciding one move at a time isn't the roof.**

- **At real people (the folk) planning misses the bar for "the next big project" by a hair.** The fairy that plans ahead wins **39.7 ± 11.0** more than the one that doesn't, 3.6 errors. The bar was 40. By the rule that is "not told", and it stays so: the bar isn't moved afterwards.
- **At the exam's three weak kinds planning is worth more than everything on the ladder together: +389.9 ± 13.2,** in chips +392.9 ± 18.3. The rule gives these tables no vote, because they play like no real people we know.

| bb/100 more than our file, priced | The folk (64) | `formula` | `amateur` | `learned` | Mean of the three |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6. The truth | +41.7 ± 8.9 | +449 ± 23 | +177 ± 14 | +113 ± 12 | +246.3 ± 9.9 |
| Beside it: our file as a fifth plan | +72.1 ± 11.7 | +661 ± 27 | +282 ± 18 | +173 ± 16 | +371.9 ± 12.0 |
| **7. The truth, planning ahead** | **+81.3 ± 12.3** | +1220 ± 37 | +457 ± 24 | +232 ± 13 | **+636.2 ± 15.5** |
| Rung 7 less rung 6 | **+39.7 ± 11.0** | +771 ± 31 | +280 ± 20 | +119 ± 15 | +389.9 ± 13.2 |
| The fifth plan less rung 6 | +30.4 ± 11.6 | +212 ± 13 | +105 ± 11 | +59 ± 12 | +125.6 ± 6.9 |
| Rung 7 less the fifth plan | +9.3 ± 14.3 | +559 ± 29 | +175 ± 19 | +59 ± 15 | +264.3 ± 12.4 |

- **At real people the cheap change has three quarters of it.** If the fairy may simply also imagine that our own file plays on (`plans=file`, an old word, 1.3 times the time and not 44 times), she wins 30.4 ± 11.6 more. The plan said beforehand what that means: most of the step lies in our own later moves being sensible at all, not in knowing the players again at each of them. Planning proper isn't shown to add anything to it there. At the exam's three it adds twice as much again.
- **What it doesn't say:** that a council can have this. The fairy knows the players; the council guesses, and of what the fairy without a plan wins at the exam's tables B has had a seventh so far. The first thing to try is the cheap word in the council itself (below).
- **The ladder's page needs one correction:** "at the folk little is left" was true of a fairy who can't plan. The roof above B's +34 ± 7 there is now about +72 to +81 instead of +39, and at the exam's three +636 instead of +248.
- **Checks passed:** rung 6 is the ladder's own to the last digit in all 132 sessions that both have played. Chips and price agree everywhere (at rung 7: the folk 7 ± 18 apart, the three 3 apart). After 32 sessions the folk's chips had stood 45 ± 20 above; that was luck.
- First word at 32 sessions of the folk: +33.9 ± 14.0 (`reading-planning-first.txt`). All of it: `reading-planning.txt`; rows in `rows.tar.xz`, `planning/`.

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

## The fifth plan inside the council (written 11:02 UTC, before its first counted hand)

**The question.** A fairy who knows everybody wins 30.4 ± 11.6 more at the folk if she may also imagine that our own file plays on. Does B, who only guesses who sits there, get any of it? The word is there (`plans=file`), so this costs an hour of this machine and nothing else.

**Like you're five.** In the robot's picture of "what happens next" we play like one of four very simple robots. Now it may also picture us as we really are. For the fairy that was worth a lot.

| Form | Words |
| --- | --- |
| B, `trim` | `salt=1&home=seat&agree=off&pays=0.19&credit=60&copies=2&counts=now&lent=1&bluffs=off&sizes=agree&pull=1:1:0.03&rise=0.02` |
| **The fifth plan on every street** | the same with `&plans=file`. **This one is judged** |
| Beside it, only before the flop | the same with `&plans=file-before`. It explains, it isn't judged |

**What speaks against it:** on 26 December `plans=file-before` lost 1.09 ± 0.46 with the council of that day (`../own_plan/README.md`). There all kinds of model had to agree, and it was charged a dearer price because a clever cheat won a little more from it. B takes the average of its kinds and has another purse. That is a reason to ask again and no proof.

**Cards:** the lab file, the ladder's seeds and sessions 0 to 63 at `folk`, `formula`, `amateur`, `learned` and `gut` (1320656 to 1320660). **Time:** about 45 minutes (practice cards at 11:01 UTC: 70 seconds of 4 cores for 4 sessions with four forms at the folk). **Hints from those 4 sessions, they decide nothing:** +49 ± 27 at the folk, +20 ± 7 at `formula`; without purse, gate and caution it was behind instead (28 ± 29 and 23 ± 48).

**How it is read:** once, after 64 sessions a table. **It goes on** if it is ahead of B by 2.5 errors in the mean of the folk and the exam's three (priced, session by session), and not behind by more than one error at the folk, at `gut` or in the mean of the three. Going on means a test on the real file and then the exam's own road with the clever cheats, who aren't here: that is where it failed last time. Nothing is adopted by this.

```
bash docs/research/runs/council/rest/fifth.sh FILE CARDS ROOM 64
python3 fifth.py FOLDER
```

**The answer (read once, 14:16 UTC): it goes on.** Priced, bb/100, 64 sessions a table, lab file. [reading-fifth.txt](reading-fifth.txt) has all of it.

| | Mean of the four | The folk | `formula` | `amateur` | `learned` | `gut` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| B | +32.0 ± 2.3 | +29.7 | +47.7 | +18.8 | +31.9 | +76.0 |
| **The fifth plan on every street, less B** | **+10.4 ± 2.4** | +5.8 ± 4.9 | +19.3 ± 5.7 | +11.6 ± 5.1 | +5.1 ± 3.7 | +24.6 ± 7.9 |
| Only before the flop, less B | +9.2 ± 2.2 | +7.0 ± 4.9 | +15.0 ± 4.8 | +8.2 ± 4.6 | +6.5 ± 3.1 | +1.3 ± 7.5 |

- 4.3 errors in the mean of the four, and behind nowhere. The plain chips say the same with less certainty: +7.6 ± 3.4.
- **At the folk by themselves it isn't told** (+5.8 ± 4.9). The fairy's +30.4 there needs her knowledge; B gets about a fifth of it, if anything.
- **Before the flop is where nearly all of it is**, except at `gut`. It costs no time that can be seen (44 ms a move, B 45).
- **What it isn't:** no test on the real file, and no cheat was here. On 26 December the cheat was what stopped it. Next is the same comparison on the real file, best together with what the planning shares say: planning ahead contains this plan's idea, and if B with the plan passes there, the fifth plan has to beat it or go.

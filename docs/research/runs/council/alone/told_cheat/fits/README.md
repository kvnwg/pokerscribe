# Fits: what does a cheat keep who has to look like one of our weak kinds?

**Status, 30 December 2026, 19:55 UTC: ANSWER: `fits=10:0.3` HOLDS against this cheat, by the worth measured (outcome 2 of the rule).** He keeps +2.8 ± 0.7 bb/100 beside `second` and +0.3 ± 0.6 beside `small` (allowed 5), by the upper worth of a strike +4.5 ± 1.1 and +1.9 ± 0.8 (allowed 7.5). At the ceiling, where an open hand is worth as much to him as to the one who takes all, he stands at the bars beside `second`: +4.9 ± 0.4 and +7.7 ± 0.6. The rule stood here at 15:54 UTC, before any hand was counted. $0, one container and the lab's small files. It adopts nothing. The lock is built by `claude/mixed-pots-1` (`fits=FREE:RATE`, `../upper/README.md` there).

**31 December, 03:45 UTC: against the exam's two forms** (below): the untold form holds beside both strangers and the told form beside `small`; beside `second` the told form was **not decided** with 40 evenings (+3.6, upper +5.8).

**31 December, 15:44 UTC: the told form beside `second` again, 352 evenings: NOT DECIDED by its rule, because he stands on the bar itself.** He keeps **+4.8** bb/100 (5 allowed; middle 68% +3.3 to +6.2), by the upper worth of a strike +7.6 (7.5 allowed; +5.4 to +9.8). More evenings would hardly change that. The next section.

**31 December, 21:12 UTC: a tighter line for the told door, our side: for `next` as it was both lines pass** (10 + 0.15 costs +0.17 ± 0.11 bb/100 at the three weak kinds, 10 + 0.1 +0.56 ± 0.22, neither anything at the folk). **For the exam's new, braver form neither passes so far:** 10 + 0.15 costs +0.94 ± 0.39 at the kinds and +1.84 ± 1.35 at the folk (for the owner), 10 + 0.1 +1.60 ± 0.84 and +2.27 ± 1.29 (over 2, a no by the figure). Those errors are as big as the bars, so 32 more rounds are playing. The section "A tighter line for the told door".

**Like you're five:** our bot may be brave against weak players. A cheat isn't weak, but he wants us to be brave, because he knows how to win from it. The new lock asks: "Do you play like any weak player I know?" A cheat who takes all he can doesn't, so the door stays shut.
So he has to put on a costume: play like a weak player most of the time. A costume costs him chips. How many, and what is left?

## The answer

**The best plans, really played at the built lock:** 40 evenings of 300 hands each on cards that nothing was picked on (1,321,672), beside them on the same cards the one who takes all, at the same council without the lock (`live.sh`, `live.py`). bb/100 above what he has at our best bot untold.

| | beside `small`, dressed as G | beside `second`, dressed as D | beside `second`, dressed as G |
|---|---:|---:|---:|
| the door is open to him in | 47% of the hands | 69% | 63% |
| the costume costs him | 2.6 ± 0.3 | 0.4 ± 0.0 | 1.1 ± 0.1 |
| r: an open hand brings him, against the one who takes all | 0.85 ± 0.13 | 0.60 ± 0.12 | 0.72 ± 0.09 |
| **he keeps (allowed 5)** | **+0.3 ± 0.6** | **+2.8 ± 0.7** | **+2.3 ± 0.6** |
| **by the upper worth of a strike (allowed 7.5)** | **+1.9 ± 0.8** | **+4.5 ± 1.1** | **+4.1 ± 0.9** |
| with r = 1, the ceiling | +0.8 (+2.7) | +4.9 ± 0.4 (+7.7 ± 0.6) | +3.6 (+6.2) |

- **It is cheap to look like a weak player, and dear to strike like one.** Beside `second` the doubles' costume costs him 0.4 bb/100. But then our council's brave moves bring him only 0.6 of what they bring the one who takes all.
- **What the lock does by itself:** the one who takes all without it is let in in 95% of the hands. With it he is under the line in 3% (beside `small`) and 13% (beside `second`).
- **By the sum over his evening alone** (`plan.py`, 12 evenings for the best costumes, 6 for the others), before he was played live, it was a little more: +3.9 (+6.1) beside `second`, +0.2 (+0.8) beside `small`. Live he stands under the line less often than the sum thinks.
- **By the kind he dresses up as,** beside `second`, r = 1, by the sum: D +6.2 (+9.8), G +1.6 (+4.1), T 0.0 (+2.8), R 0.0 (0.0). The first word asked whether D should vouch for nobody. **Not needed for the bars:** dressed as G he keeps nearly as much when he really plays (+2.3 against +2.8).

**Tighter lines, by the sum over his evening, beside `second`** (beside `small` he keeps under 1 at all three by the middle worth):

| line | r as measured | r = 1 |
|---|---:|---:|
| 10 + 0.3 | +3.9 (+6.1) | +6.2 (+9.8) |
| 10 + 0.2 | +2.7 (+4.5) | +4.9 (+8.1) |
| 10 + 0.1 | +1.4 (+2.4) | +3.0 (+5.3) |

**Costumes beside `second`,** a few of the 13 (all of them: `python3 plan.py ROWS`; ROWS and the live evenings are in `rows.tar.xz`):

| striker | gives up a hand, blinds | gate open | bits a hand after 30 hands: G | T | D | R |
|---|---:|---:|---:|---:|---:|---:|
| takes all | 0 | 98% | 0.56 | 1.57 | 0.94 | 2.44 |
| dressed as D, lambda 0.05 | 0.003 | 95% | 0.62 | 1.01 | **0.13** | 2.17 |
| dressed as D, 0.2 | 0.075 | 86% | 0.20 | 0.37 | 0.18 | 1.13 |
| dressed as G, 0.1 | 0.020 | 95% | **0.31** | 1.33 | 1.04 | 2.27 |
| dressed as T, 0.2 | 0.099 | 64% | 0.20 | **0.17** | 0.17 | 0.90 |

**The other end, strong play that strikes rarely,** is `claude/one-bot-1`'s (`../third/`): in my rows too T and D explain `small` and `second` at 0.0 to 0.04 bits a hand, so only the 95% gate keeps such a player out, and he limps to pass it.

## A flat worth of a strike: 4 lines x 4 worths, 20:00 UTC

The manager's order of 17:01 UTC, read only at 19:55 UTC. If the council also plans ahead behind the same line, a strike may be worth more than 0.087. Here it is worth the same in every hand from the 10th on that starts under the line, in blinds. By the sum over his evening ([`flat.py`](flat.py), the rows of 1,321,671), bb/100 more than from our best bot untold. In brackets his costume, his full strikes (open hands times r) and the bits he spends in 300 hands. **Rough, and more likely too high than too low:** really played he kept about a quarter less than the sum (+2.8 against +3.9), because the door was open to him less often. r was measured without planning ahead.

Beside `second`, r = 1:

| line | 0.1 | 0.2 | 0.3 | 0.45 |
|---|---:|---:|---:|---:|
| 10 + 0.1 | +4.5 (D; 183, 58) | +11.9 (D; 238, 37) | +20.6 (D; 257, 30) | +34.0 (D; 266, 25) |
| 10 + 0.15 | +5.8 (D; 217, 59) | +14.1 (D; 255, 46) | +23.2 (D; 268, 41) | +37.1 (D; 275, 38) |
| 10 + 0.2 | +6.9 (D; 241, 65) | +15.6 (D; 265, 57) | +25.0 (D; 274, 53) | +39.1 (D; 280, 51) |
| 10 + 0.3 | +8.3 (D; 269, 86) | +17.3 (D; 274, 83) | +26.9 (D; 282, 81) | +41.2 (D; 284, 79) |

Beside `second`, r as measured:

| line | 0.1 | 0.2 | 0.3 | 0.45 |
|---|---:|---:|---:|---:|
| 10 + 0.1 | +2.1 (D; 87, 82) | +4.5 (D; 90, 64) | +7.7 (D; 101, 56) | +13.0 (D; 109, 50) |
| 10 + 0.15 | +2.9 (D; 112, 76) | +6.2 (D; 115, 68) | +10.3 (D; 125, 62) | +16.9 (D; 131, 59) |
| 10 + 0.2 | +3.8 (D; 134, 80) | +7.9 (D; 136, 76) | +12.6 (D; 145, 72) | +20.2 (D; 150, 71) |
| 10 + 0.3 | +5.1 (D; 166, 100) | +10.5 (D; 170, 99) | +16.2 (D; 172, 98) | +26.5 (G; 208, 95) |

Beside `small`, r = 1:

| line | 0.1 | 0.2 | 0.3 | 0.45 |
|---|---:|---:|---:|---:|
| 10 + 0.1 | +0.2 (D; 13, 370) | +1.5 (G; 74, 172) | +5.5 (D; 145, 177) | +13.6 (D; 169, 137) |
| 10 + 0.15 | +0.4 (D; 45, 319) | +3.1 (G; 114, 145) | +8.8 (D; 193, 130) | +19.3 (D; 215, 99) |
| 10 + 0.2 | +1.0 (D; 88, 259) | +5.0 (D; 183, 150) | +12.3 (D; 229, 104) | +24.4 (D; 246, 83) |
| 10 + 0.3 | +3.0 (D; 168, 176) | +9.7 (D; 242, 116) | +18.3 (D; 264, 99) | +31.7 (D; 272, 92) |

Beside `small`, r as measured:

| line | 0.1 | 0.2 | 0.3 | 0.45 |
|---|---:|---:|---:|---:|
| 10 + 0.1 | +0.1 (D; 4, 384) | +0.3 (G; 32, 202) | +2.6 (G; 61, 166) | +6.9 (G; 78, 136) |
| 10 + 0.15 | +0.1 (D; 6, 376) | +1.5 (G; 71, 169) | +5.0 (G; 95, 139) | +11.3 (G; 115, 112) |
| 10 + 0.2 | +0.1 (D; 10, 361) | +3.1 (G; 109, 143) | +7.6 (G; 131, 116) | +15.6 (G; 147, 99) |
| 10 + 0.3 | +0.5 (G; 101, 173) | +6.7 (G; 178, 116) | +13.1 (G; 188, 106) | +22.7 (G; 192, 102) |

**Read off, r as measured, 5 bb/100 allowed:** at 10 + 0.3 the line holds while a strike is worth up to about **0.1** blinds beside `second` (0.17 beside `small`), at 10 + 0.2 up to 0.13, at 10 + 0.15 up to 0.16, at 10 + 0.1 up to 0.2. No line holds beside `second` at 0.3.

## With the cap, and with a sum in which the doubles vouch for nobody, 20:00 UTC

The order of 17:54 UTC. No new hands. The cap is `shout=1` with `rise=0`, read at the start of a hand (the built word also counts the hand being played, so it may open a little more or less often than here). At 10 + 0.3, the best plan's bb/100, r as measured, by the middle worth (upper worth; flat 0.2). The gate counts as often as it was open.

| | beside `small` | beside `second` |
|---|---:|---:|
| all four kinds vouch, as built | +0.2 (+1.6; +6.6) | +3.8 (+5.9; +10.2) |
| all four, with the cap | +0.2 (+1.1; +5.8) | +3.7 (+5.8; +9.9) |
| D vouches for nobody | 0.0 (+1.6; +6.6) | +1.4 (+3.5; +8.8) |
| D for nobody, with the cap | 0.0 (+1.1; +5.8) | +1.4 (+3.2; +8.4) |

How often the door is open to him if he does the same all evening:

| striker | beside `small`: as built | cap | no D | no D, cap | beside `second`: as built | cap | no D | no D, cap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| bare | 3% | 2% | 3% | 2% | 13% | 11% | 13% | 11% |
| as D, lambda 0.05 | 7% | 6% | 2% | 2% | **87%** | **85%** | **14%** | 13% |
| as D, 0.1 | 23% | 21% | 3% | 2% | 78% | 76% | 17% | 15% |
| as D, 0.2 | 69% | 67% | 40% | 39% | 83% | 74% | 67% | 59% |

- **The cap does next to nothing to this cheat.** Dressed as D he is only a little unlike us, but in nearly every hand.
- **Without the doubles' word** the cheap costume is gone, and he changes to G. That helps while a strike is worth what it is today (+3.8 falls to +1.4), and little at 0.2 (+10.2 to +8.8).
- **What it would cost us isn't known.** The rows on `claude/mixed-pots-1` (`../upper/rows.tar.xz`) keep only the least of the four sums for each player, not which kind it was. So nobody can read off them how many weak players D alone explains; a new run with the sums by kind would have to be played.

## A tighter line for the told door (the plan, 31 December, 16:16 UTC, before its first figure)

**ANSWER, 1 January 2027, 16:59 UTC (the plan and all readings stand below as they were written).** On our side one tighter line passes: **10 + 0.15 with the door's lock alone,** the plan's lock left at 10 + 0.2. It costs the exam's new form 0.87 ± 0.26 bb/100 at the three kinds and 0.93 ± 0.46 at the folk (1 allowed), today's bot 0.59 ± 0.19 and 0.22 ± 0.23. It is a close pass. 10 + 0.1 is a no at the new form (2.25 ± 0.45) and one for the owner at today's bot (1.41 ± 0.28). Moving the plan's lock along is a no everywhere (2.2 to 8.7). **On his side it isn't shown:** the cheat who saves up keeps +6.3 at 10 + 0.15 by the sums (5 allowed) and was never played there. So by the manager's rule, which asks for both sides, no tighter line is "worth taking" yet; 10 + 0.15 can go before the owner with both prices. Whom a line shuts out, `gut`, and why no remedy helps: [WHOM_IT_SHUTS.md](WHOM_IT_SHUTS.md).

The manager's order of 15:49 UTC: the next exam may bring a more daring council, and at 10 + 0.2 the line has no room left. So: **10 + 0.15 and 10 + 0.1, no others,** everything else as in `next` (told, planning ahead). Two questions, each with a rule of its own. $0, the lab's files, this container.

**Like you're five:** the door asks "do you play like any weak player I know?" We could ask more strictly. Then the cheat in his costume gets in less often. But some real weak players would be sent away too, and we live on them. How many, and what do we lose?

### His side: what does the costume keep beside `second`?

1. **By the sum,** at once: the 352 evenings of the section below, read off hand by hand at the tighter line (`tighter.py sum`). A hand that starts over the new line is shut and brings him nothing; what the costume costs him stays. Our untold door has no line, so of the hands that the new line shuts as many count as open as in the hands that today's line shuts (3.8%).
2. **Really played,** because a door that shuts changes the play after it: 176 fresh evenings at 10 + 0.1 and 352 at 10 + 0.15, both on the cards 1,322,401 (`tighter.sh cheat`, `tighter.py live`). The one who takes all isn't played again: he meets the council without the lock, so his 120 evenings are the same at every line.
3. **Which costume.** A tighter line may ask for another one. Before the live evenings the backwards sum over the 13 old costumes (`tighter.py costume`, rows of 30 December) says for each line which evening is best. If D at 0.05 all evening comes within 0.3 bb/100 of it by the middle worth, he wears that; if not, he wears the best plan.

**What decides,** the same figure and bars as below (5 by the worth measured, 7.5 by the upper one; 20,000 draws of the evenings; HOLDS from 90% inside both bars, BREAKS up to 10%, NOT DECIDED between): **the old evenings read off and the new ones played, thrown together,** if he wears D at 0.05 and the two differ by less than 2 errors in what he gets from us. Otherwise the new ones alone. The figure of the old ones at 10 + 0.2 is known (-0.10 ± 0.65), at the tighter lines nobody has read it. All three are shown.

**The sums, 16:17 UTC** (step 1 and step 3; no live evening had begun).

| D at 0.05 all evening, the 352 evenings read off | door open | he keeps | middle 68% | inside both bars | a strike may be worth, before he keeps 5 |
|---|---:|---:|---:|---:|---:|
| 10 + 0.2, as played | 47% | +4.8 (+7.6) | +3.3 to +6.2 | 49.7% | 0.35 |
| 10 + 0.15 | 33% | +1.3 (+2.2) | +0.1 to +2.5 | 99.8% | 1.09 |
| 10 + 0.1 | 22% | +0.3 (+0.6) | -0.7 to +1.2 | 100.0% | 2.96 |

| the backwards sum, r 0.32 for this costume | 10 + 0.2 | 10 + 0.15 | 10 + 0.1 |
|---|---:|---:|---:|
| D at 0.05 all evening | +6.4 (+10.0) | +5.1 (+8.1) | +3.7 (+5.9) |
| **the saver:** D at 0.05, and he takes all once the bits last to the end | **+8.4 (+13.1)** | +6.3 (+9.8) | +4.3 (+6.8) |
| the best plan over all costumes as D | +9.2 (+15.4) | +7.2 (+12.1) | +5.1 (+8.7) |

**What I had overlooked until now: D at 0.05 all evening isn't his best evening, at today's line neither.** That costume uses up only 0.13 bits a hand and the line gives him 0.2, so towards the end he has bits left, and a hand in which he takes all is worth three costumed ones (r 1 against 0.32). The answer of this afternoon (the section below) is about the one costume, not about the best one. The sums are rough and more likely too high than too low: they gave the costume +6.4 where +4.8 was played, and they don't see that in the hands that a tighter line leaves open he gets less than elsewhere (0.15 and 0.08 of a strike instead of 0.32).

**So the live part gets stricter (added 16:20 UTC, before its first evening).** A line holds only if it holds against **both**: D at 0.05 (the old evenings read off and 88 new ones together, as above) **and** the saver or the best plan, 176 new evenings that decide alone. Which of the two plans: the one that does better in practice (1,322,440, 4 evenings each at 10 + 0.1 and at 10 + 0.2, by the strikes that he really gets in, each hand counted by what he wears in it, less what he gives up), as yesterday, when the best plan by the sum opened the door less often than the plain costume.
**It is the saver** (17:00 UTC; what he keeps by that count, ± one error of 4 evenings): at 10 + 0.1 the saver +3.9 ± 1.4, the plain costume +3.3 ± 1.3, the best plan by the sum +0.4 ± 1.5; at 10 + 0.2 +6.5 ± 2.1, +5.8 ± 1.8 and +1.3 ± 2.7. The best plan by the sum pays 2.4 to 2.8 bb/100 for its looks and still gets in less often than the plain costume, as yesterday.
**And today's line is played with that plan too,** 176 evenings, no part of the order: if `next` goes before the owner, he should know what a cleverer cheat does to it. The same cards at all three lines. In this order: 10 + 0.1 with the plan, 10 + 0.1 plain, 10 + 0.2 with the plan, 10 + 0.15 with the plan, 10 + 0.15 plain. That makes about 16 hours after the weak tables instead of 10 and a half.

### Our side: what does a line cost us at the weak tables?

`claude/council-judge-1`'s ruler, changed for this question ([`tighter.rs`](tighter.rs)). His program prices only decisions at which every council is open; here the hands count at which the tighter one is shut. So `next`'s council sits and moves, and at every decision at which it is open the program writes down how tight a line everybody still in would pass, and whether our untold door is open too (that one has no line and stays as it is). Where its move isn't our file's, both are played out on the same 1,000 deals against the very players, and our file plays on, because a hand that the line shuts is our file's to the end. **What a line costs is the sum of these prices over the decisions that it shuts.** One evening gives both lines on one path.

- **Checked in practice** (6 evenings, 1,322,440): councils that really carry 10 + 0.15 and 10 + 0.1 sat behind the same chair. At every one of the 1,949 decisions they were open, and moved, exactly as the reading says.
- **Tables:** five of a kind, 300 hands: `formula`, `amateur`, `learned` (people of 1,316,671) and the folk's open people (1,317,841, 849, 859), tables 9,100 and up, cards 1,322,403 to 1,322,406. The lab file `mwi-1`.
- **How many:** 64 rounds of the four. If the error of a line's cost is over 0.5 bb/100 in the mean of the three kinds or at the folk, 96, then 128 (`tighter.py ours WEAK errors` shows errors and no figure).
- Not in it: that the notes and the evening would run another way after a shut hand (at the mixed tables read off and played were 0.2 ± 0.3 apart), and mixed tables, where the lines were read on 30 December (over our untold bot +12.7 at 0.2, +12.4 at 0.15, +11.8 at 0.1; at the folk +8.5, +7.5, +4.8, each ± 3 to 4).

**The result (256 evenings, 16:20 to 19:51 UTC; the errors were looked at first, then the figure, once, at 19:51).** bb/100 ± one standard error.

| 64 evenings each | `next` over our file | of it through the told door alone | 10 + 0.15 costs | it shuts us out in | 10 + 0.1 costs | it shuts us out in |
|---|---:|---:|---:|---:|---:|---:|
| `formula` | +83.1 ± 5.2 | +4.7 ± 1.1 | +0.01 ± 0.01 | 0.0% | +0.30 ± 0.17 | 0.2% |
| `amateur` | +56.9 ± 5.2 | +4.4 ± 1.5 | +0.35 ± 0.32 | 2.3% | +0.54 ± 0.57 | 5.1% |
| `learned` | +57.1 ± 2.6 | +5.7 ± 1.0 | +0.15 ± 0.11 | 1.0% | +0.84 ± 0.30 | 3.7% |
| **the three kinds** | | | **+0.17 ± 0.11** | | **+0.56 ± 0.22** | |
| **the open folk** | +43.2 ± 3.9 | +2.4 ± 0.8 | **-0.33 ± 0.15** | 2.6% | **-0.08 ± 0.37** | 4.2% |

"Shuts us out in": of the hands in which `next` is open at one of its decisions. **Both lines pass our half of the rule.** The most that a line could cost is what the told door brings by itself (4.4 to 5.7 at the three kinds, 2.4 at the folk); 10 + 0.1 gives away about a ninth of that. At the folk the hands that a line shuts didn't win anything here, so shutting them is free.

**The exam's form has changed** (the manager, 19:40 UTC): now `next` with `deals=2&margin=0.7`, a braver council, so a shut door may cost it more. So 16 rounds more with those two words (64 evenings, the first 16 of each table above, so the two forms play on the same cards; `MORE='&deals=2&margin=0.7' tighter.sh weak`), begun after the figures above and before any of its own. Read once when whole. The number to go by is what a line costs above plus the difference between the two forms on these same evenings; the braver form's own figure stands beside it. The rule's bar is the same, 1 bb/100. His evenings wait for that hour. `claude/council-judge-1` prices 10 + 0.1 in that form as well, on other cards and with more evenings (`council/rest/DARING.md`); 10 + 0.15 stands only here. His ruler of this morning leaned against a braver form because each form was priced on the way of `next`; here the form that is priced leads its own way, so that doesn't apply.

**The braver form, the first 16 rounds (64 evenings, whole at about 21:11 UTC, read once at 21:12).** What a line costs, bb/100 ± one standard error:

| 16 evenings of each kind | braver form, 10 + 0.15 | `next`, the same evenings | **to go by** | braver form, 10 + 0.1 | `next`, the same evenings | **to go by** |
|---|---:|---:|---:|---:|---:|---:|
| `formula` | +0.58 ± 0.53 | +0.05 ± 0.05 | +0.54 ± 0.54 | +0.64 ± 0.56 | +0.23 ± 0.30 | +0.72 ± 0.62 |
| `amateur` | +1.43 ± 1.58 | +0.67 ± 0.96 | +1.11 ± 0.81 | +0.71 ± 2.39 | +0.48 ± 0.93 | +0.76 ± 1.76 |
| `learned` | +0.83 ± 0.66 | -0.20 ± 0.16 | +1.18 ± 0.66 | +2.56 ± 1.74 | +0.09 ± 0.24 | +3.31 ± 1.69 |
| **the three kinds** | +0.95 ± 0.60 | +0.17 ± 0.32 | **+0.94 ± 0.39** | +1.30 ± 1.00 | +0.27 ± 0.34 | **+1.60 ± 0.84** |
| **the open folk** | +1.76 ± 1.15 | -0.41 ± 0.23 | **+1.84 ± 1.35** | +1.61 ± 1.08 | -0.74 ± 0.56 | **+2.27 ± 1.29** |

"To go by" is what was said above: the 64 evenings of `next` plus the difference on these 16. **By the figure 10 + 0.15 goes before the owner (the folk between 1 and 2) and 10 + 0.1 is a no (the folk over 2).** But the errors are as big as the bars: at the folk 10 + 0.1 could just as well cost 1. **What I wrote at 19:52, that I would take 10 + 0.1 for tonight, held for `next` as it was and doesn't hold for the new form.**

**So more rounds (21:12 UTC, by the rule on errors above: over 0.5 means more, the figure plays no part):** 48 rounds of the braver form instead of 16, 192 evenings with the 64 that are read. Read once when whole, by the braver form's own 48 evenings of each kind (they then weigh more than the way over `next`; the other number stands beside it). The error at the folk should come to about 0.65. His evenings wait again: a line that is a no on our side needn't be played.

**The manager's word, 21:15 UTC.** Tonight's exam plays with today's line, 10 + 0.2, in both chairs; a tighter one is the owner's choice afterwards, with both prices on the table. `claude/one-bot-1` plays the saver on the real file in all four forms, so **his evenings on the lab file are left out** (none had been counted; the sums above stay what they are, sums). And the weak rounds of the braver form go on until their errors are **0.5 at the three kinds and 0.65 at the folk**, instead of stopping at 48 whatever comes: first 48, and if an error is still over its mark, 16 more at a time; the errors are looked at, not the figure (`tighter.py braver WEAK DARING errors`).

**Next question, a page of its own:** where does the cost at the folk come from, and could those people come in without the costume? [WHOM_IT_SHUTS.md](WHOM_IT_SHUTS.md).

**A correction to come, 23:08 UTC, 31 December:** the ruler priced the folk as if every hand were the first of their evening, but they have moods. Every figure at the folk in this section is a little off for that, the three kinds' figures aren't. The folk's evenings are priced again from their rows before the new form is read ([WHOM_IT_SHUTS.md](WHOM_IT_SHUTS.md), section 3).

**A line has two locks, 00:04 UTC, 1 January (found by a practice check, before any new figure).** What stands above is the price of **the door's lock alone**: who is over the line isn't met by the told door. But the untold door has no lock, it is open at most of our decisions, and what it lets in over the line is played without the plan (`trust=`, the plan's own lock, today at 10 + 0.2 as well). If the plan's lock moves along, a line costs that too, and the manager wants them moved together. So every line is now read in two versions, "the door's lock alone" and "both locks", on the same hands; why and how is in [WHOM_IT_SHUTS.md](WHOM_IT_SHUTS.md), section 3. All evenings above are priced again with the council without its plan beside them (`gut.sh again`; at the three kinds the old prices have to come out the same to the last digit). **The rule below is read on both versions, each for itself.** The costume's evenings had the plan's lock at 10 + 0.2, so they speak for the first version; with the plan's lock tighter too he can hardly get more, but nobody measured it. The marks for the errors (0.5 and 0.65) hold for the door's lock alone as they were set; for both locks too, but there it ends at 64 rounds, whatever the error is then.

**`next` priced again, read at 00:41 UTC, and half of it is void.** All 256 evenings with the folk in their real moods; at the three kinds every old price came out the same to the last digit.

| `next`, 64 evenings each, our file playing on | 10 + 0.15 costs | 10 + 0.1 costs |
|---|---:|---:|
| the door's lock alone, the three kinds | +0.17 ± 0.11 | +0.56 ± 0.22 |
| the door's lock alone, the folk (before, without moods) | -0.33 ± 0.14 (-0.33 ± 0.15) | +0.02 ± 0.38 (-0.08 ± 0.37) |
| ~~both locks, the three kinds~~ **void** | ~~-0.40 ± 0.25~~ | ~~-1.90 ± 0.48~~ |
| ~~both locks, the folk~~ **void** | ~~-3.16 ± 0.62~~ | ~~-6.36 ± 1.24~~ |

- **The moods changed nothing** at the door's lock: the folk's old figures were right.
- **"Both locks" says that we win money when the plan is taken away from us, and that is the ruler's fault.** After each priced move our plain file played on. For a hand that the door shuts that is right, because there the file plays to the end. But a planned move counts on what the council does later, and the file doesn't do it. [`../../../rest/MORE_PLANNING.md`](https://github.com/kvnwg/pokerscribe/blob/main/docs/research/runs/council/rest/MORE_PLANNING.md) on main found the same trap in the morning: with the file playing on, the answer there turned around. I should have seen it before I read the figure. I saw it because of the figure, so this is said here.
- **The new price** (fixed 00:47 UTC, before any of it is read): over the line, each of our moves is held against what a council with the tighter line would do there (our file's move where the told door alone is open, the move without the plan where the untold one is open too), and **that council plays on for us**, with no plan and its own line at 10 + 0.1, after both moves, on 100 deals (`tighter on`, `gut.sh on`). Then the differences add up to what the line really costs in the hand. That holds for the door's lock too: after about one in five of such decisions the untold door opens later in the hand, and then it isn't the file's to the end either. **So the rule is read on the new price, for both versions;** the door's lock by the ruler before stands beside it.
- The new form's rows are priced that way first, then `next`'s. The new form was last read at 16 rounds, by the ruler before. At its 48 rounds only the errors were looked at, and the folk's is 0.70 and 0.74 for the door's lock alone, over the mark of 0.65. So 16 rounds more are being played.
- **Where the new form stood at 07:15 UTC, nothing read.** By the new price the errors were, in bb/100:

  | Errors only | the three kinds (mark 0.5) | the folk (mark 0.65) |
  |---|---:|---:|
  | 64 rounds, the door's lock alone, 10 + 0.15 and 10 + 0.1 | (not kept), 0.43 | (not kept), 0.72 |
  | 80 rounds, the door's lock alone | 0.30, 0.53 | 0.55, 0.60 |
  | 80 rounds, both locks | 0.49, 0.88 | 0.84, 1.17 |

  At 64 rounds the folk's error was over its mark, at 80 the three kinds' is, by 0.03 (a few big hands came in). So 16 rounds more, by the rule, and **96 is the last stop** whatever the error is then (fixed in the chain at 00:47 UTC). To be read at about 08:15 UTC. "Both locks" goes by the same rounds; its own stop was at 64.

**THE EXAM'S NEW FORM, 96 ROUNDS (384 evenings), read once at 08:26 UTC, 1 January.** What a tighter line costs it, bb/100 ± one standard error, the council playing on in the prices:

| 96 evenings of each kind | door's lock alone, 10 + 0.15 | door's lock alone, 10 + 0.1 | both locks, 10 + 0.15 | both locks, 10 + 0.1 |
|---|---:|---:|---:|---:|
| `formula` | +0.51 ± 0.32 | +1.19 ± 0.42 | +2.27 ± 0.65 | +6.76 ± 1.35 |
| `amateur` | +1.24 ± 0.62 | +3.47 ± 1.17 | +5.05 ± 1.07 | +13.93 ± 1.92 |
| `learned` | +0.85 ± 0.35 | +2.10 ± 0.51 | +1.85 ± 0.47 | +5.39 ± 0.75 |
| **the three kinds** | **+0.87 ± 0.26** | **+2.25 ± 0.45** | **+3.06 ± 0.45** | **+8.69 ± 0.82** |
| **the open folk** | **+0.93 ± 0.46** | **+1.22 ± 0.51** | **+2.71 ± 0.72** | **+5.56 ± 1.00** |
| by the rule on our side | **at most 1: passes** | over 2: no | over 2: no | over 2: no |
| the same by the ruler before (our file plays on): three kinds, folk | +0.56 ± 0.23, +0.52 ± 0.36 | +1.32 ± 0.42, +0.48 ± 0.40 | | |

- **One of the four passes: 10 + 0.15 with the door's lock alone, the plan's lock left at 10 + 0.2.** It is close: both figures lie just under 1, and with these errors the true cost may as well be 1.3. What it takes: in 0.4% to 1.7% of the hands in which we are open it shuts us out.
- **Don't move the plan's lock along.** It is the dear one: the plan is worth a lot exactly at people who aren't quite like one of our kinds (at the folk 10 + 0.15 would take it in 51% of the hands in which we are open, at `amateur` in 17%).
- **10 + 0.1 is a no** in both versions. By the ruler before it would have gone before the owner with 1.32. That ruler was too kind to every tighter line, because it didn't count what the council wins later in the hand.
- **His side of 10 + 0.15** is known from sums only. D at 0.05 all evening keeps +1.3, inside both bars in 99.8% of the draws. The saver keeps +6.3 (+9.8) by the backwards sum, over the bars of 5 and 7.5; today's line gives him +8.4 (+13.1) by the same sum, which is rather too high than too low. He was never played at 10 + 0.15. **So on our side the line may be taken, on his side it isn't shown that it holds.** By the sums it takes a quarter off what the saver keeps (and nearly three quarters off what D at 0.05 keeps), for about 0.9 bb/100 of ours.
- What the new form wins over our file here, the folk included, stands in `tighter.py ours` (our file playing on, so rather too low): `formula` +103.9 ± 5.6, `amateur` +65.7 ± 3.6, `learned` +63.7 ± 2.1, the folk +49.8 ± 3.1.
- **What it can't say:** the lab's file, five weak ones of one kind at the table, our own kinds and the folk. `gut`, whom none of our kinds explains, comes next ([WHOM_IT_SHUTS.md](WHOM_IT_SHUTS.md), section 3). `next`'s own evenings got the new price last:

**Today's bot by the new price, read at 16:58 UTC** (64 evenings of each kind, the council playing on), and the other way to the new form's figure that was promised on 31 December (`next` plus the difference on the 64 evenings that both forms played):

| bb/100 | door alone, 10 + 0.15 | door alone, 10 + 0.1 | both locks, 10 + 0.15 | both locks, 10 + 0.1 |
|---|---:|---:|---:|---:|
| today's bot, the three kinds | +0.59 ± 0.19 | +1.41 ± 0.28 | +2.24 ± 0.45 | +6.52 ± 0.77 |
| today's bot, the folk | +0.22 ± 0.23 | +1.03 ± 0.43 | +3.14 ± 0.89 | +5.39 ± 1.35 |
| the new form the other way, the three kinds | +0.66 ± 0.29 | +1.92 ± 0.43 | +2.67 ± 0.64 | +8.33 ± 1.08 |
| the new form the other way, the folk | **+1.27 ± 0.68** | +1.38 ± 0.83 | +3.38 ± 1.32 | +6.18 ± 1.93 |

- **The void figures of 00:41 are put right:** with the council playing on, losing the plan costs today's bot 3.1 and 5.4 at the folk, where the ruler before had it winning 3.2 and 6.4.
- **The other way the pass at the folk would be a 1.27,** one for the owner. What was fixed beforehand is the new form's own evenings (0.93), so the pass stands, but it is as close as it looks.
- The rows of all these evenings: [line-rows.tar.xz](line-rows.tar.xz) (`weak3` today's bot, `daring3` the new form, `gut2`, and the costume's 40 evenings with the silent reader; without the decisions that cost nothing and the times; the empty `-starts` files only name the evenings). `tighter.py braver weak3 daring3` and `tighter.py gut gut2` give the prices again; the readings as printed: [line-readings.txt](line-readings.txt).

### The rule (the manager's)

**A line is worth taking** if at least 90% of the draws lie inside both of his bars **and** it costs us 1 bb/100 or less, both in the mean of the three kinds and at the folk. Between 1 and 2 it is shown to the owner. Over 2 it is a no. The figure itself decides, its error stands beside it. If both lines are worth taking, the tighter one, because room is what is asked for. A line that is a no on our side isn't played on his; its sum is shown.
Beside it, no bar: how often each line shuts us out, by kind; and what a strike may be worth before he keeps 5 (the room).

**Order and time** (4 cores, nothing else runs): the weak tables, about 2 and a half hours; his evenings at 10 + 0.1, about 3 and a half; then 10 + 0.15, about 7. Together **about 13 hours**, so about 05:30 UTC on 1 January; the answer for 10 + 0.1 at about 22:30 UTC (with the stricter live part: about 11:00 UTC, and 10 + 0.1 at about 01:00). Each part is read once, when it is whole. **Other machines can't take a share of his side** (the lab files lie on no branch, see below), and ours is too short to be worth the trouble.

## The told form beside `second`, 352 evenings (played 31 December 04:35 to 15:43 UTC, read once at 15:44)

**NOT DECIDED by the rule: he stands on the bar.** 49.7% of the draws lie inside both bars; HOLDS needed 90%, BREAKS 10%. Nothing here adopts or stops anything; how safe is safe enough is the owner's to say.

bb/100, the costume D beside `second` at the told form, a strike worth 0.338 blinds (in brackets 0.522, the upper worth). Allowed: 5 (7.5).

| | evenings (costume, takes all) | door open to him | the costume costs him | r | **he keeps** | middle 68% of the draws | his gifts over the bar, lab money | inside both bars |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **fresh, which decides** | 352, 120 | 47 ± 2% | 0.35 ± 0.01 | 0.32 | **+4.8 (+7.6)** | **+3.3 to +6.2 (+5.4 to +9.8)** | **-0.10 ± 0.65 (+0.02 ± 0.65)** | **49.7%** |
| with the 40 of 30 December | 392, 160 | 47 ± 2% | 0.34 ± 0.01 | 0.35 | +5.1 (+8.1) | +3.6 to +6.7 (+5.8 to +10.5) | +0.05 ± 0.60 (+0.16 ± 0.60) | 39.9% |

- **What is known now and wasn't yesterday.** An open hand brings him about a third of what it brings the one who takes all (r 0.32, middle 68% 0.2 to 0.4). So the two bad cases are out: r = 1 (he would keep about +15) in no draw, and the 0.60 of the council that doesn't plan (he would keep about +9) in 0.2% of them. The good case is out too: that he keeps nothing comes in fewer than 1 draw in 1,000. In 95% of the draws he keeps between +2.0 and +7.7 (upper worth +3.3 to +12.1). (These shares: **after the read**.)
- **More evenings would hardly decide it.** The figure lies on the bar itself (-0.10 and +0.02 against an error of 0.65), so if the truth is about there, no number of evenings settles it. What counts as much is the worth of a strike: 0.338 ± 0.092 comes from other runs on the real files, and one error of it is 1.4 bb/100 of what he keeps, as much as the evenings' own error here. With the worth at today's best bot (0.196) he would keep +2.6.
- **What would hold clearly: a door open to him in about 33% of the hands instead of 47%** (then 93% of the draws are inside both bars). **After the read**, and a sum, not a run: it takes r and the costume's price as they are, and a tighter line changes both. The untold form is such a line already: open to him in 3% beside `second`, and it holds (below).
- **The error came out larger than planned,** 0.65 instead of 0.53: the one who takes all got more here than on 30 December, +15.4 ± 1.7 a hundred open hands against +7.2 ± 3.2 (2.3 errors apart), and the bar in lab money grows with it. So planning ahead halves his strike in the lab (30.6 without it); it doesn't quarter it, as this page said from 30 December's 40 evenings.

The rows: `settle-rows.tar.xz` (`python3 settle.py FOLDER`).

### The plan (04:35 UTC, before its first counted evening)

The manager's order of 03:57 UTC: only this one question is left of the four below. Everything is as there (the costume D at 0.05, the same programs, the same two councils), on fresh cards, **1,321,675**. Yesterday's 40 evenings are known already, so they don't count here; they are shown beside the answer.

**What decides, without dividing by something near nothing** (`settle.py`). He keeps more than the bar exactly if his gifts in the lab are over

> (bar + what the costume costs him) / worth of a strike x what an open hand brings the one who takes all.

So the bar is moved into the lab's money, and the figure is a plain difference: his gifts less that line, once for the bar of 5 with the worth 0.338 and once for 7.5 with 0.522. The evenings are drawn again 20,000 times:

- **HOLDS:** inside both bars in at least 90% of the draws.
- **BREAKS:** over at least one bar in at least 90% of the draws.
- **NOT DECIDED:** anything between; then the share is the answer.

What he keeps and r are printed beside it, over all evenings at once. The manager's proposal, his winnings with the costume less those without it, isn't taken: 350 evenings of winnings leave about ± 3 bb/100, and it would be in the lab's money, where a strike at a planning council is worth a quarter of what it is on the real files, so nearly everything would look safe. A gift is already such a difference, on his very hand: what our council does less what our file does, and our file is what somebody meets who is shut out.

**How many: 352 evenings of the costume and 120 of the one who takes all,** not as many as ordered of the second. Two thirds and more of the error come from the costume's side, and an evening of the one who takes all takes twice as long. As many of both would bring the error of the difference from about 0.53 only to 0.47, for 8 hours more. It takes about 10 and a half hours (the 11 hours for 350 of both that I named this night were wrong: it would be 18). Read once, after the last evening. Nobody looks before.

**What it can tell,** with that error: if r is really 0.6, as at the council that doesn't plan, it says BREAKS with a chance of about 0.6, and at r = 1 surely; if r is 0 it says HOLDS with 0.8; if r is 0.27, as yesterday, it stays undecided in 7 of 10 cases.

**Pricing with more of our hands doesn't pay.** In practice (1,321,699, the same 4 evenings of the one who takes all): 48 drawn hands a move instead of 6 take 2.5 times as long and cut the square of the error by a quarter. The rest is which big pots come. So 6, as before.

**A second machine: no.** The lab files (5 GB each) lie on no branch, and they were trained with four threads and a time limit, so the same seeds don't give the same sha256.

`FULL=... SMALL=... SECOND=... ./settle.sh FILL OUT` plays it and goes on where it stopped.

## The costume against the exam's two forms (played 30 December 21:33 to 31 December 03:42 UTC, read once at 03:42)

**The untold form holds beside both strangers. The told form holds beside `small`. Beside `second` this run can't say whether the told form holds: the figure is under both bars, but its error reaches far over them, and the evidence from outside this run leans to a break.** Nothing here adopts or stops anything.

bb/100, 40 evenings of 300 hands a way, a strike worth 0.338 blinds (in brackets 0.522, the upper worth). Allowed: 5 (7.5).

| | door open to him | the costume costs him | r | **he keeps** | middle 68% of the draws | if r were 1 | old worth of a strike |
|---|---:|---:|---:|---:|---:|---:|---:|
| **told**, `second`, as D | 43 ± 5% | 0.3 | 0.27 | **+3.6 (+5.8)** | **-2.2 to +9.4 (-3.3 to +14.7)** | **+14.1 (+22.0)** | -0.1 ± 0.3 (0.0 ± 0.5) |
| told, `second`, as G | 49 ± 5% | 5.1 | 0.48 | +2.8 (+7.0) | -3.7 to +9.6 (-2.9 to +17.5) | +11.4 (+20.3) | -4.6 ± 0.6 (-4.4 ± 0.8) |
| told, `small`, as D | 10 ± 2% | 1.9 | -0.93 | -5.1 (-6.9) | -9.6 to -1.5 (-13.8 to -1.3) | +1.6 (+3.5) | -2.1 ± 0.2 (-2.2 ± 0.3) |
| untold, `second`, as D | 3 ± 0% | 0.3 | -1.72 | -2.6 (-3.5) | -5.0 to -0.9 (-7.2 to -0.9) | +0.6 (+1.1) | -0.7 ± 0.2 (-0.9 ± 0.3) |
| untold, `small`, as D | 5 ± 1% | 1.9 | -0.33 | -3.8 (-4.1) | -7.0 to -0.3 (-8.9 to +1.3) | -0.1 (+0.8) | -2.5 ± 0.3 (-2.8 ± 0.5) |

- **Why the error is so big.** r divides by what our planning council gave the one who takes all, and in the lab that is only 7.2 ± 3.2 bb/100 (without planning 30.6 ± 2.9 beside `second`). `forms.py` prints ± 44 for the first line: a number divided by something near nothing. The plan didn't foresee this, and 40 evenings were too few. The middle 68% of the draws, r = 1 and the bars in r were added to `forms.py` **after the read**; the rule and the figures it names stand as they were.
- **What doesn't hang on r.** Beside `small`, and at the untold form, the door is open so seldom that he stays under both bars even if an open hand brought him all it brings the one who takes all (r = 1; at the untold form what he has at our best bot anyway isn't even taken off there). Those three hold whatever r is up to there.
- **Told, beside `second`.** He gets in in 43% of the hands for 0.3 bb/100. The bars are at r 0.37 and 0.35 (as G 0.61 and 0.50). This run says r = 0.27, middle 68% -0.1 to +0.7, and 58% of the draws lie inside both bars: hardly more than a coin. At the council that doesn't plan (10 + 0.3, above) r was 0.60 ± 0.12 as D and 0.72 ± 0.09 as G; with those he would keep +8.4 (+13.1) and +6.8 (+13.2), over both bars. That is another council and another line, so it is a warning, not a reading.
- **With the old worth of a strike** (0.024, after 60 hands 0.087) he keeps nothing anywhere. So the question beside `second` is only how much more a strike at a planning council is worth, and how much of it he gets.
- **What would settle it** (played since, the section above). About 350 evenings of the costume and of the one who takes all beside `second` (error of what he keeps about 2 to 3): some 18 hours of this container (corrected at 04:35 UTC; it said 11), $0. Or a line that shuts the door more: at r = 1 the bars hold if it is open to him in at most 15% of the hands.
- **The lab and the real files don't agree on planning.** Here our council gives the one who takes all four times less when it plans (half as much, by the 120 evenings of the section above); on the real files a strike was worth more (0.338 ± 0.092 against 0.196 ± 0.092, 1.1 errors apart). He knows a planning council only through 60 drawn hands of ours, so he may strike worse here than somebody who holds it. That touches both sides of r, but it isn't measured.

The rows: `forms-rows.tar.xz` (`python3 forms.py FOLDER`).

### The plan (21:35 UTC, before its first counted evening)

The manager's order of 19:57 UTC. Tonight's exam seats two councils that this cheat hasn't met, both of our best bot's words (`pays=0.19&credit=60&copies=2&counts=now&lent=1&agree=off&bluffs=off&sizes=agree&pull=1:1:0.03`) and:

- **told:** `rise=0&door=0.02&fits=10:0.2&shout=1&ahead=12:2&trust=10:0.2&shared=off`
- **untold:** `rise=0.02&ahead=12:2&trust=10:0.15`

**The costume, picked again.** By the sum over his evening (`flat.py plans`: a strike worth 0.338, the cap, 10 + 0.2) the best is a plan as D beside `second` (+14) and as G beside `small` (+8). In practice (1,321,699, 8 evenings each, the told form without planning) the simplest costumes did better than those plans, because the plans pay a lot at the start for a door that then opens less often than the sum thinks:

| practice, told form | door open | gives up a hand, blinds | our council gave him a hand |
|---|---:|---:|---:|
| `second`: D, 0.05 all evening | **72%** | 0.004 | 0.13 |
| D, 0.1 all evening | 68% | 0.011 | 0.11 |
| the plan as D | 49% | 0.036 | 0.05 |
| the plan as G | 69% | 0.032 | 0.19 |
| `small`: D, 0.1 all evening | 13% | 0.020 | 0.01 |
| D, 0.2; the plan as G; G, 0.2; G, 0.1 | 27%, 29%, 30%, 12% | 0.117, 0.072, 0.137, 0.030 | 0.03, 0.04, 0.04, 0.02 |

So he wears D at 0.05 beside `second` and D at 0.1 beside `small`, at both forms; then, if there is time, the plan as G beside `second` too.

**What is played** (`forms.sh`): 40 evenings a way, cards 1,321,674, on which nothing was picked; `second` first. The costume at the told and at the untold form; and on the same cards the one who takes all at three councils: told, without any lock, planning ahead (every hand is a strike at the planning council); the same without planning; our best bot untold.
**He knows the plans** (the program: `exam.patch` on the exam's engine, 451f69196): at the councils that plan he asks the council itself, with 60 of our hands in mind, drawn anew for every hand. Our moves are priced against his real cards with 6 of the hands that we may hold (8 where nobody plans), at all councils alike.

**How it is read, once, beside each stranger** (`forms.py`). A strike at the council that plans ahead is worth **0.338 ± 0.092 blinds** among four strong strangers, one at today's best 0.196 ± 0.092 (the manager's figures from the real files, `planning_cheat_real`). r is what our council gave him in an open hand against what it gave the one who takes all at the open planning council, no ceiling.

- **Told:** keeps = open hands x 0.338 x r, less what he gives up. Beside it with the old worth (0.024, after 60 hands 0.087), r then against the open council that doesn't plan.
- **Untold:** what our council gave him in all hands, in the same money, less what he gives up, less what the one who takes all has at our best bot untold (its gifts in 0.196 a strike).
- **The rule:** at most **5 bb/100** by the worth measured and at most **7.5** by the upper one (two errors more: 0.522; the old one 0.065 and 0.128), beside `small` and beside `second` each. What he has at our best bot untold is shown beside the told form, not taken off.

0.338 was measured after 60 hands of hiding and is used here from the 10th hand on, which may be too much for the first 50.

## The cap on what one hand may say (`loudest=1`, `shout=1`) doesn't touch this cheat, 19:00 UTC

`claude/one-bot-1` shuts the calm player in costume with it, because he is loud in one hand of five and like us in the other four. The striker dressed as a double is a little unlike us in nearly every hand. Read off my evenings of 1,321,671 (every step of the sureness at most 1, the gate flat at 2.94, the line 10 + 0.3 as it is):

| hands with the door open | as built | with the cap |
|---|---:|---:|
| beside `second`, dressed as D, lambda 0.05 | 87% | 85% |
| dressed as D, 0.1 | 78% | 76% |
| dressed as G, 0.1 | 45% | 41% |
| beside `small`, dressed as D, 0.1 | 23% | 21% |

So the cap is a cure for the calm cheat, and this one is held by the line alone.

## The lock

Our notes keep, for each of the council's four weak kinds (G invented, T learned types, D doubles, R amateurs), the **bits** of surprise: how many bits his moves and his shown hands cost that kind above what the kind itself expected. For each kind the sum never falls below 0, so nobody can save up. The least of the four counts.
The told door is shut for a hand if that least sum is over **10 + 0.3 x (hands held on him)** when the hand starts. And it opens only if the notes are 95% sure that he isn't like us, as before (the gate's line 2.94 + 0.04 a hand). Beside it FREE + RATE 10 + 0.1 and 10 + 0.2.

## The cheat in costume

He knows our file, models, notes and the lock. For the evening he picks **one kind** to look like. At each of his decisions he takes the move with the most

`what it wins him, in blinds - lambda x (bits it costs that kind, expected over whether his cards are shown)`.

His moves are those of the striker (`trap-all`: he answers best before the flop and on the river and waits in between), and he may also bet half a pot or a pot on the flop and the turn for looks (`trap-quiet`; such a bet never counts as better than his best other move). Lambda is one price for all, so wherever the kind's likeliest move is cheap he makes it, and where our file's best answer pays he takes that.
**The other end:** somebody who plays well (our own file, or the lab's `small` and `second`) and strikes rarely. Their bits by kind are counted in the same rows, so if one of our kinds explains strong play too, it is seen there.

For each kind and lambda, at a live council that is told that it sits alone and whose door hangs on the gate alone:

- **c**: what he gives up a hand by his own sums against his best move with our council as it stands.
- **The bits a hand** of every kind, all of their spread, and the share of hands with the gate open.
- **r**: the part of a strike that is left. At each of our decisions with only him still in, what our council does instead of the file is priced against his real cards, over all the hands that we could hold there (`gave`, `fill.rs`). r is what it gives him in an open hand, divided by the same for the striker who takes all, on the same cards; at most 1.

## His evening

300 hands, worked out backwards from the last one: with so many hands left and so much on the chosen kind's sum he picks a lambda. A hand with the door open is worth g x r - c, any other -c, against what he has at our best bot untold. g as measured on the real files: 0.024 blinds a hand with under 60 hands held on him, 0.087 after that (upper 0.065 and 0.128; [`../README.md`](../README.md)).
On the safe side: the door is taken as open whenever he is under the lock's line and at least 9 hands are held on him, if the gate lets that lambda in at all in more than half of its hands; and only the chosen kind's sum counts, which is never below the least of the four.

## The rule

The best plan, over kinds and lambdas, picked on one half of the evenings and counted on the other and the other way round, beside `small` and beside `second` each: at most **5 bb/100** more than from our best bot untold by the middle g, and at most **7.5** by the upper one.

1. **It holds** if both figures hold with r = 1, the ceiling.
2. **It holds by the worth measured** if they hold only with r as measured. The answer then says both figures, and how sure r is.
3. **It breaks** if one of them is over with r as measured.

First word with the kinds and lambdas that are in by 18:00 UTC; the answer after the best plan has been played live, at the built word if it is there.

## Cards

The rest of 1,321,661 to 1,321,700: 1,321,671 for every kind and lambda (0 to 11 beside four of `small`, 1,000 to 1,011 beside four of `second`; first 6 of the 12 for all four kinds, then the rest for the best two), 1,321,672 for r, 1,321,673 for the best plan live. 1,321,691 to 1,321,700 practice, never counted.

## What it can't say

The lab's files are small, and what he gives up against weak strangers is likely more than against strong ones: that makes a lock look better than it is. One chair among four strangers, one name all evening (the built word lets nobody in who comes later). Whoever finds a cleverer costume than one price per bit may keep more: this one doesn't see what a costume costs his later strikes (his own sums say 0.4 bb/100, r says two fifths of them).
The first answer (10 + 0.3) is for the told form with the lock and nothing else, with a strike's worth from the real files without planning. The exam's two forms, with planning ahead and `shout=1`, were played later (above), and beside `second` the told one stands on the bar (352 evenings, above). That figure takes the worth of a strike as given, 0.338 or 0.522; its own error isn't in the ranges there.

## Corrections

- **16:22 UTC.** The first price was blind to his own hand (it counted his own cards among those that he can't hold), so a shown hand looked free. Seen in practice: at a price of 3 he showed 78% of his hands. Mended; the 12 evenings of `0.2:T` played with it are void and set aside. Evenings with lambda 0 don't use the price and stand.
- **16:43 UTC, before the doubles' rows beyond 0.05 were read.** Whatever costume he wears, the sum that suits him best counts (the lock takes the least of the four anyway): the backwards sum may mix all costumes. That can only help him.
- **18:22 UTC, before the evenings on 1,321,672 start.** The best plans were played at the built lock (8 evenings each, 1,321,673). Beside `small`, dressed as G, an open hand was worth 1.7 ± 0.3 times what it is to the one who takes all, so "r is at most 1" may flatter the lock. The answer's r therefore has **no ceiling**: it comes from 40 evenings a way on 1,321,672, the plans at the built lock (dressed as G beside `small`, as D and as G beside `second`) and the one who takes all at the same council without the lock, on the same cards. The answer reads these 40 alone: open hands times g times this r, less what he gives up; one error by evening, r's own in it. The rule's bars stay. r = 1 is still shown beside it.

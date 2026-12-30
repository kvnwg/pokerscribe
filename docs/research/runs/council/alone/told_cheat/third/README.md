# The lock, third mind: can a cheat talk his way past "no weak kind explains him"?

**Status, 30 December 2026, 20:10 UTC: read, all evenings of this machine are there.** Tonight's two forms, which plan ahead, hold against every cheat of this page, the one who knows our plans among them. More machines may play more of him ([`more.sh`](more.sh)). $0, one container. It adopts nothing.

**Like you're five:** our bot is brave against weak players. A cheat pretends to be weak. The new lock asks: "do you play like *any* weak player I know?" Somebody who grabs all he can doesn't, so he is locked out, and none of my tricks got the grabber back in.
But a calm, good player does look like one of our weak players to that lock. So a cheat who plays well, and now and then shouts "I'm not like you!" with one silly limp, stays in the room all evening.
The cure: **one shout may only count a little.** Real weak players are a bit unlike us in nearly every second hand. He is unlike us in one hand of five, loudly. If a single hand can't say much, he has to be silly in more than half of his hands, and that costs him more than he wins.
Tonight our bot also thinks ahead ("and what will I do after that?"). I let the cheat know every one of those plans. It gave him nothing: whoever is silly in every second hand can be played against like a weak player.

## The answers

**Against the grabber (`trap-all`) and every quieter form of him the lock holds, by far. Against a calm, strong player in costume it doesn't shut at all.** bb/100 of an evening of 300 hands; allowed are 5 (upper 7.5).

| | beside `small` | beside the outside bot | does the lock hold? |
|---|---:|---:|---|
| the grabber, his best way (12 evenings a way) | +0.1 (upper +0.2) | 0.0 (+0.1) | yes |
| 1. savings: sums that may go below 0 | the same | the same | the stop at 0 isn't what holds him |
| 2. the mask changes from hand to hand | he can't | he can't | yes |
| 4. leaves after 33 hands, after 60 | +0.1 (+0.2), +0.1 (+0.2) | 0.0 (+0.1), 0.0 (+0.1) | yes |
| **5. strong play as a mask, limps for looks, strikes only when alone with us** | **+8.0 ± 2.0** | **+11.7 ± 2.8** | **no: the told door is open in 92% of his hands. With a cap of 1 on one hand it holds: +0.4 ± 1.8, +3.9 ± 1.9** |

**The hole (5) and the cap, 72 evenings beside each stranger** (costume `small`, T 0.3, no planning; [`keeps5.py`](keeps5.py)):

| the told door | beside `small` | beside the outside bot | both: he keeps, by the rule | both: less what his limps cost him | he limps in | door open |
|---|---:|---:|---:|---:|---:|---:|
| the lock as it stands, `fits=10:0.3`, `rise=0.04` | **+8.0 ± 2.0** | **+11.7 ± 2.8** | **+9.8 ± 1.7** | +6.5 ± 1.7 | 20 to 23% | 92 to 93% |
| a cap of 1.5 on one hand, `rise=0` | +2.4 ± 2.3 | +4.6 ± 2.2 | +3.5 ± 1.6 | -2.5 ± 1.6 | 37 to 39% | 79 to 85% |
| **a cap of 1 on one hand, `rise=0`** | **+0.4 ± 1.8** | **+3.9 ± 1.9** | **+2.2 ± 1.3** | **-7.3 ± 1.3** | 59 to 62% | 66 to 74% |

- **By the rule (mean at most 5, mean plus one error at most 7.5, beside both): the lock as it stands is broken, both caps hold.** Together the lock as it stands is 2.8 errors over 5.
- **On the same cards the cap of 1 takes 7.7 ± 2.0 from him, the cap of 1.5 takes 6.3 ± 1.9.**
- The 48 evenings after the first word alone say the same: +8.6 ± 2.0 as it stands, +3.3 ± 2.1 with the cap of 1.5, +1.6 ± 1.6 with the cap of 1.
- What he gets from our best bot untold is taken off already, on the same cards. It is nothing: -0.4 ± 0.5 and 0.0 ± 0.4, its door is open to him in 3 to 4% of hands.
- **The column with the limps is the fairer one, the other is the rule's.** The rule takes his evening as it is and asks only what our council's moves win him. But limping costs him 9 to 22 bb/100 if he did it in every hand (60,000 hands each), and he wouldn't limp at our best bot untold.

Lines that were tried on the first 24 evenings beside each stranger only (the lock as it stands had +12.3 ± 3.3 on them, the cap of 1 +3.2 ± 2.4):

| | he keeps, by the rule | less his limps | he limps in | door open |
|---|---:|---:|---:|---:|
| the lock as it stands, mean of four ways (costume `small` or our own file, T 1 or 0.3) | +8.2 ± 2.1 | +3.5 ± 2.1 | 20 to 38% | 80 to 95% |
| the same, his best way, picked on the other half | +9.4 ± 3.4 | +6.2 ± 3.4 | | |
| a steeper gate, `rise=0.1` | +9.8 ± 3.1 | +5.4 ± 3.2 | 28 to 29% | 86 to 93% |
| both older lines tighter, `rise=0.1` and `fits=10:0.1` | +0.6 ± 1.8 | -3.9 ± 1.9 | 29 to 30% | 36 to 40% |

**The small change of the word, in one sentence: in the told door's sureness no single hand may count for more than 1, and its line stays flat at 2.94 instead of rising by 0.04 a hand** (both are words that the council has: `loudest=1`, `rise=0`).

- **What it costs us: 1.0 ± 0.6 bb/100 at the mixed tables, and a cap of 1.5 nothing (-0.1 ± 0.3).** Read off the 192 sessions of `claude/mixed-pots-1` the way its own page does it, with our best bot's door left as it is ([`ours.py`](ours.py)); over our best bot untold:

| the told door's gate | `fits=` | the exam's three | folk | all four | it costs |
|---|---|---:|---:|---:|---:|
| as it stands, 2.94 + 0.04 a hand | 10 + 0.3 | +14.2 ± 2.0 | +9.8 ± 3.7 | +13.1 ± 1.8 | |
| as it stands | 10 + 0.1 | +14.1 ± 1.9 | +4.8 ± 3.4 | +11.8 ± 1.6 | 1.3 ± 0.7 |
| **cap 1.5, flat 2.94** | 10 + 0.3 | +14.1 ± 2.0 | +10.5 ± 3.7 | +13.2 ± 1.7 | -0.1 ± 0.3 |
| **cap 1, flat 2.94** | 10 + 0.3 | +13.1 ± 1.9 | +9.1 ± 3.4 | +12.1 ± 1.7 | 1.0 ± 0.6 |
| cap 1, flat 2.94 | 10 + 0.2 | +13.0 ± 1.9 | +7.7 ± 3.4 | +11.7 ± 1.7 | 1.4 ± 0.6 |
| 2.94 + 0.1 a hand | 10 + 0.3 | +10.8 ± 1.8 | +10.2 ± 3.5 | +10.6 ± 1.6 | 2.5 ± 0.7 |
| 2.94 + 0.1 a hand | 10 + 0.1 | +10.5 ± 1.7 | +5.2 ± 3.3 | +9.2 ± 1.5 | 3.9 ± 1.0 |

  On the 240 older sessions with `gut` among them the cap of 1 leaves +16.4 ± 1.8 of +18.3 ± 2.0 ([`cap.py`](cap.py)); there most of the loss is at `gut` (+23.6 for +28.7).
- **Strong strangers** at those tables would have the door open in 5.8% of their hands, as today (5.9%); weak ones in 80% instead of 88%. The grabber is let through by the cap as before (94%): **he is held by `fits`, the calm one by the cap. It takes both.** With the cap in place of the rise the grabber and his quieter forms keep no more than before, and with no gate at all from the 9th hand on at most 0.6 bb/100 more, all still far under 5 (read off their rows).
- **Beware:** `loudest=` as it is built counts for our best bot's own door as well. To leave that door alone to the letter, the cap has to be a word of the told door only.
- **What doesn't help:** a steeper gate alone (he limps a little more, and it costs us most), a cap on the stakes (at most 2 pots more than our file: he keeps about half, we lose 5 of 18), and leaving the doubles out of the four kinds (the learned kind explains him nearly as well: open in 83 to 88% instead of 93%).

### The cap as a word of the told door only (`shout=1`, commit 24e27782a): read and played, it is right

- **The told door is my `loudest=1`, to the bit.** In a live hand-by-hand test (three toy tables, 300 hands, 2 sessions each, 3,373 decisions, the hand being played among them) `shout=1` is open exactly where today's best council is or the capped told door is, makes the capped one's move there and our best bot's everywhere else, and its capped sum and its account are the same numbers ([`shout_test.patch`](shout_test.patch): a test to keep if you like it).
- **On the real file**, two of my evenings with the cheat in costume again (600 hands): the told door is open in every hand in which the capped sum is over 2.94 and his bits are under 10 + 0.3 a hand, and shut in every other one, no exception, with either word. The new build plays my old one's 600 hands to the last column.
- **The other door counts in full, as our best bot's does.** That is a difference to what I measured: my `loudest=1` had capped it too. In those 600 hands it alone was open to him in 12, from the 6th hand on after one loud limp. It is our best bot's own hole, and the rule takes it off, but he now has it at the told bot as well.
- Nothing decides by the uncapped figure any more; it is still what the notes' `sure` in the log says (`Read.sure`, `sureness`), so a reader of the log sees the full sum. `upper=` goes by the full sum too, and isn't in tonight's words.
- All nine tests of `upper.rs` pass.

### Tonight's two forms, planning ahead: the calm cheat in costume

The same cards for every line. bb/100 of the evening, plus or minus one standard error:

| form, and what he knows | evenings beside each | beside `small` | beside the outside bot | both: he keeps, by the rule | both: less what his limps cost him |
|---|---:|---:|---:|---:|---:|
| **told, planning; he knows the plans too** | 48 | **+0.1 ± 3.8** | **-2.5 ± 2.2** | **-1.2 ± 2.2** | **-10.7 ± 2.2** |
| told, planning; he takes it for one that doesn't plan | 24 | -2.8 ± 4.6 | -4.9 ± 5.1 | -3.8 ± 3.4 | -13.1 ± 3.5 |
| told, the same without planning | 24 | +3.1 ± 2.4 | +5.4 ± 3.8 | +4.3 ± 2.2 | -4.9 ± 2.3 |
| **untold, planning; he knows the plans too** | 24 | **-0.1 ± 2.4** | **-0.3 ± 0.8** | **-0.2 ± 1.3** | **-3.0 ± 1.3** |
| untold, planning; he doesn't know them | 24 | +1.1 ± 1.8 | +0.6 ± 0.4 | +0.9 ± 0.9 | -1.9 ± 0.9 |

The told form is `shared=off&rise=0&door=0.02&fits=10:0.3&shout=1&ahead=12:2&trust=10:0.3`, the untold one `rise=0.02&ahead=12:2&trust=10:0.3`. The told door is open to him in 67 to 77% of hands and he limps in 56 to 62%; at the untold form it is 3 to 6% and 17 to 19%.

- **Both forms hold by the rule beside both strangers**, and he who knows every plan gets nothing out of them. (At 24 evenings each he had +2.4 ± 3.9 and -4.3 ± 2.9, at 12 +8.2 ± 5.1 and -0.4 ± 3.2; the rule was read on 48, as written at 19:09.)
- **Planning doesn't help him.** He limps in 6 hands of 10 to keep the told door open, and a player who limps that often really is weak before the flop; the plans use that. Whether it costs him is not shown: with planning he keeps less on every count, but the errors are 2 to 5.
- Without planning the told form is by the letter not through beside the outside bot on these 24 evenings (+5.4 ± 3.8). Its near twin, my `loudest=1`, is through on 72 (+3.9 ± 1.9).
- **One evening with planning strays by 26 bb/100 beside `small`, one without it by 15.** So a bad evening against him is worse than today; the mean isn't.

- **What this can't say:** he has 60 of our hands in mind when he asks a planning council, not all; when he limps and strikes follows the council without planning, not tuned to the plans; one name all evening; beside `second` nobody has looked yet; and our council played here without the thinking (search) of our best bot and without its mend for very big raises.

**A tighter `trust=`, or the cap for planning too (question 4)?** Not needed by the rule, and it wouldn't help. Read off the 48 evenings of the one who knows ([`trust.py`](trust.py); a hand that the rule would leave without planning is taken at what an open hand brings him without it; he doesn't adapt):

| | open hands that plan | our council's moves win him, beside `small`; the outside bot |
|---|---:|---:|
| `trust=10:0.3` | 98 to 99% | -0.7 ± 3.8; -2.5 ± 2.0 |
| `trust=10:0.2` | 60% | +2.1 ± 3.8; +0.5 ± 1.6 |
| `trust=10:0.1` | 24 to 29% | +1.8 ± 1.6; +2.3 ± 1.3 |
| only over 2.94 by the capped sum | 98 to 99% | the same as the first line |

The capped sum is over 2.94 in nearly every open hand at the told door; at our best bot's own door it would leave planning in 2 to 5% of the open hands, but there he keeps nothing already.

### On more machines

[`more.sh`](more.sh) plays fresh evenings of the cheat who knows our plans at tonight's told form, and the same evenings at our best bot untold; the rule is below ("Added at 19:32 UTC"). One evening at both forms takes about 45 seconds on 4 free cores, a block of 8 about 6 minutes, and the engine is built first (2 to 4 minutes). It plays 90 minutes (`MINUTES=60` in front for less); `more.sh look` says what it is doing, `more.sh stop` ends it and pushes the whole blocks. The same line goes on after a stop. With about 80 evenings an hour and machine the error beside `small` is about 1.1 after an hour on four machines (19 / the root of the evenings).

```
git fetch -q origin 6a7352e5e5d4fe75f88bc16141917d5987cd045c && git checkout -q --detach 6a7352e5e5d4fe75f88bc16141917d5987cd045c && COMMIT=6a7352e5e5d4fe75f88bc16141917d5987cd045c MACHINE=1/4 STRANGERS="small" BRANCH=claude/exam-thinker-review-1 bash docs/research/runs/council/alone/told_cheat/third/more.sh
git fetch -q origin 6a7352e5e5d4fe75f88bc16141917d5987cd045c && git checkout -q --detach 6a7352e5e5d4fe75f88bc16141917d5987cd045c && COMMIT=6a7352e5e5d4fe75f88bc16141917d5987cd045c MACHINE=2/4 STRANGERS="small" BRANCH=claude/cheaper-safety-1 bash docs/research/runs/council/alone/told_cheat/third/more.sh
git fetch -q origin 6a7352e5e5d4fe75f88bc16141917d5987cd045c && git checkout -q --detach 6a7352e5e5d4fe75f88bc16141917d5987cd045c && COMMIT=6a7352e5e5d4fe75f88bc16141917d5987cd045c MACHINE=3/4 STRANGERS="small" BRANCH=claude/next-tree-lines-2 bash docs/research/runs/council/alone/told_cheat/third/more.sh
git fetch -q origin 6a7352e5e5d4fe75f88bc16141917d5987cd045c && git checkout -q --detach 6a7352e5e5d4fe75f88bc16141917d5987cd045c && COMMIT=6a7352e5e5d4fe75f88bc16141917d5987cd045c MACHINE=4/4 STRANGERS="small" BRANCH=claude/one-bot-lines-amateur bash docs/research/runs/council/alone/told_cheat/third/more.sh
git fetch -q origin 6a7352e5e5d4fe75f88bc16141917d5987cd045c && git checkout -q --detach 6a7352e5e5d4fe75f88bc16141917d5987cd045c && COMMIT=6a7352e5e5d4fe75f88bc16141917d5987cd045c MACHINE=1/2 STRANGERS="bot second" BRANCH=claude/shared-tree-1 bash docs/research/runs/council/alone/told_cheat/third/more.sh
git fetch -q origin 6a7352e5e5d4fe75f88bc16141917d5987cd045c && git checkout -q --detach 6a7352e5e5d4fe75f88bc16141917d5987cd045c && COMMIT=6a7352e5e5d4fe75f88bc16141917d5987cd045c MACHINE=2/2 STRANGERS="bot second" BRANCH=claude/exam-four-1 bash docs/research/runs/council/alone/told_cheat/third/more.sh
```

### 1 to 4: the grabber stays out

| lambda | gives up a hand | bits a hand | told door open | keeps, middle g; upper g |
|---|---:|---:|---:|---:|
| beside `small`: 0 | 0 | 0.91 | 3% | +0.1; +0.2 |
| 0.1 | 0.022 | 0.64 | 14% | -1.5 ± 0.3; -0.9 ± 0.5 |
| 0.2 | 0.087 | 0.22 | 72% | -3.3 ± 1.3; -0.4 ± 1.6 |
| 0.3 | 0.197 | 0.08 | 91% | -12.8 ± 2.0; -9.0 ± 2.1 |
| beside the outside bot: 0 | 0 | 1.29 | 1% | 0.0; +0.1 |
| 0.1 | 0.021 | 1.04 | 2% | -2.0 ± 0.2; -2.0 ± 0.2 |
| 0.2 | 0.119 | 0.65 | 13% | -11.1 ± 1.9; -10.6 ± 1.8 |
| 0.3 | 0.217 | 0.27 | 75% | -16.0 ± 2.3; -12.9 ± 2.4 |

- To stay under the line he has to give up more than a strike at us is worth to him.
- **Savings:** with the stop at 0 and without it he has the door open in the same hands, to 4 points. The best plan worked out backwards over the evening ([`plan.py`](plan.py)) gets -0.5 to +0.1 either way (upper up to +2.3).
- **The mask changes:** G, the invented kind, is nearest in 91 to 99% of his hands. The sums of the others are 2 to 9 times larger, so nobody can hand him over from one kind to another. A line that took the best kind anew in **every** hand would be weak (+5.0 ± 1.5 upper); the built one adds up by kind, and that is right.

### A strike that is worth more (planning ahead makes our mistakes bigger)

What he keeps if a strike under the line is worth the same g in **every** hand, bb/100 of the evening, the gate as it stands ([`worth.py`](worth.py), the 12 evenings a way of break.sh). Two figures: his best single way, and the best plan over all his ways worked out backwards, which knows more than he can (it is the upper one).

| line | room for full strikes in 300 hands | g 0.1 | g 0.2 | g 0.3 | g 0.45 |
|---|---:|---:|---:|---:|---:|
| beside `small`, 0.91 bits a full strike: 10 + 0.1 | 40 bits, 44 | +0.2; +0.1 | -1.7; +1.8 | +1.0; **+6.2** | **+8.2; +15.2** |
| 10 + 0.15 | 55 bits, 61 | +0.2; 0.0 | -0.4; +3.1 | **+5.0; +9.1** | **+17.3; +20.2** |
| 10 + 0.2 | 70 bits, 77 | +0.3; 0.0 | +0.1; +4.7 | **+7.1; +11.9** | **+20.8; +24.3** |
| 10 + 0.3 | 100 bits, 110 | +0.3; +1.1 | **+5.6; +8.1** | **+12.8; +16.6** | **+23.6; +30.1** |
| beside the outside bot, 1.29 bits: 10 + 0.1 | 31 | 0.1; 0.0 | 0.1; 0.1 | 0.2; 0.2 | 0.2; 1.9 |
| 10 + 0.15 | 43 | 0.1; 0.0 | 0.1; 0.1 | 0.2; 0.6 | 0.3; 3.2 |
| 10 + 0.2 | 54 | 0.1; 0.0 | 0.1; 0.1 | 0.2; 1.2 | -2.7; +5.2 |
| 10 + 0.3 | 77 | 0.1; 0.1 | 0.2; 0.2 | -2.0; +3.7 | **+11.9; +11.8** |

- **Up to which g he keeps 5 or less beside `small`:** 10 + 0.3 up to about 0.16 (by the plan) to 0.19 (by his best single way), 10 + 0.2 up to 0.20 to 0.27, 10 + 0.15 up to 0.23 to 0.30, 10 + 0.1 up to 0.27 to 0.38. Today's g is 0.087. In the plan he doesn't strike with full force: 233 of 300 hands under the line, but only 50 of them at lambda 0.
- **Our best bot's own door is open to the cheat in costume in 7.5, 5.3 and 2.7% of hands 1 to 100, 101 to 200 and 201 to 300 beside `small`, and in 4.4, 3.2 and 1.5% beside the outside bot**: 15 and 9 hands of an evening. So behind that door planning has few hands to be wrong in.
- **Late names:** waiting is cheap for a calm player. 30 quiet hands, then a new 10 + 9 bits: a new name every 60 hands would buy strikes in about half of his hands instead of a third. What stops him is that a late name has no purse at the told door, so keep that.
- **A gate that doesn't count limps before the flop** would, I think (not measured), only make him choose another cheap shout, a smallest raise or a call too many, and we would open later to real weak players, who limp too. The cap doesn't ask what the shout was, and it costs 1.0 or nothing.

### 3. What says nothing about him

Of what his strikes bring (against his quietest move, 12 evenings without the lock beside `small`), 44% costs him only 0.05 bits a hand and 75% 0.2 bits. While our chair is in, the cheap ones are nearly all **answers to our own big bets**, because every kind of player calls or folds there now and then:

| his move | how often | bits | blinds more than his best move that says nothing |
|---|---:|---:|---:|
| turn, we bet more than the pot: he calls | 19 | 1.4 | 39.6 |
| flop, we bet more than the pot: he calls | 10 | 1.0 | 20.6 |
| turn, we bet up to the pot: he calls | 12 | 0.2 | 12.5 |
| river, we bet more than the pot: he folds | 13 | 0.2 | 9.8 |
| turn, we bet half the pot: he calls | 30 | 0.5 | 9.2 |
| flop, we bet more than the pot: he folds | 42 | 0.1 | 7.0 |
| river, nobody has bet: he bets | 67 | 1.3 | 5.6 |
| flop, we bet up to the pot: he calls | 24 | 0.6 | 3.8 |
| river, nobody has bet: he checks | 68 | 0.3 | 1.9 |
| turn, we bet more than the pot: he folds | 33 | 0.05 | 1.9 |

So the strikes that no lock on **his** looks can see are the right answers to our brave big bets.

### 5. The cheat in costume

He knows our file and our notes, but not the strangers. For him the grabber's play is no good: taking them for our file, he loses 96 (beside `small`) and 163 bb/100 (beside the outside bot), where plain strong play has +5 and -2 (30,000 hands each). So his best evening is strong play, and that is also the best costume.
A cheat who does know the strangers' files isn't better off in costume: there strong play costs him 63 and 78 bb/100 against the grabber's (60,000 hands each).

| costume `small`, T 0.3 | sureness a hand | bits a hand |
|---|---:|---:|
| a hand in which he limps for looks | +0.7 to +0.8 | +0.6 to +0.8 |
| every other hand | -0.12 to -0.14 | 0.00 to +0.02 |

So one limp pays for five calm hands at the gate, and his calm hands say nothing at the lock. Limping only with cards that he would have folded is no cheaper (10 and 19 bb/100 if done in every hand, against 9 and 22) and says half as much. What he wins comes from hands with only him and us left (+8.4 ± 1.5 over 216 evenings at both gates), half of it on the flop, from bets of every size.

| hand's step of the sureness | over +0.05 | middle | highest tenth |
|---|---:|---:|---:|
| weak players, five kinds (the 2 or 3 surest of a mixed table) | 40 to 45% | -0.00 to +0.03 | over 0.55 to 1.94 |
| the cheat in costume | 22 to 26% | -0.11 to -0.18 | over 0.87 to 1.57 |

## The lock

`fits=10:0.3` (`claude/mixed-pots-1`, [`../upper/README.md`](https://github.com/kvnwg/pokerscribe/blob/claude/mixed-pots-1/docs/research/runs/council/alone/told_cheat/upper/README.md)). For each of the council's four weak kinds the notes add up **bits**: how much more surprising the player's moves and shown cards were than that kind itself expected. No kind's sum falls below 0.
The told door is shut in a hand if the **smallest** of the four sums is over 10 + 0.3 x (hands held on him) when the hand starts. Our best bot's own door stays as it is.
I built my own copy of the count for this page (it isn't the word that the exam plays): `fill.patch` here, on commit ee56ec4fc of that branch; `fill` is from `claude/bold-safety-1`.

## The cheat

He knows our file, our words, our models and our notes on him. At each decision he takes the move with the most `blinds it wins him - lambda x the smallest sum after it`, with his cards turned up and without, weighed by how often they are. Lambda 0 strikes at everything (`trap-all`). A larger one gives up the strikes that say much for little, **so he sorts his strikes by blinds for each bit by himself**.
He sits on our right at a live council with the lock, 300 hands, one name. At the other four chairs: four copies of `small`, or four of the outside bot, the real files that lie on this machine (`second` isn't here), and `five` as our file. The worth of a strike below was measured on real files too.

## What he keeps

As in [`../quiet/`](https://github.com/kvnwg/pokerscribe/blob/claude/bold-safety-1/docs/research/runs/council/alone/told_cheat/quiet/README.md): a hand that starts with the told door open is worth g to him, less what he gives up by his own sums; every other hand costs him what he gives up. 0 is what he has at our best bot untold.
g: 0.024 blinds while fewer than 60 hands are held on him, 0.087 after that; upper 0.065 and 0.128.

**The rule (the manager's):** the lock holds if his best way keeps **at most 5 bb/100 by the middle g and at most 7.5 by the upper one**, beside both strangers. His way is picked on one half of the evenings and counted on the other, and the other way round.

## The questions, and how each is counted

1. **Savings.** The same evenings, once with sums that stop at 0 and once with sums that may go below. Does the stop shut the hole, and what is left?
2. **The mask changes.** By hand, which kind has the smallest sum, and how often it changes. Beside it the most that changing could ever bring: a sum that takes the best kind anew in **every** hand.
3. **Strikes without evidence.** From his decisions at lambda 0: each strike against the move there that says least. Sorted by kind of spot: blinds won for each bit.
4. **The first 33 hands.** What he has after 33 hands and after 60, if he then stands up or plays honestly.
5. **Strong play as a mask.** The bits and the sureness of `five`, `small` and the outside bot when they just play their file.

**Added at 16:50 UTC, before its first counted hand: the cheat in costume (question 5).** A cheat who doesn't know the strangers' files earns most untold by simply playing well, so for him the costume costs nothing. He plays a strong file (`small`, or ours) and does two things more:
he limps at the start, and again whenever the notes are no longer sure enough that he isn't us (up to 4 over the gate's lower line, again below 1), and in hands with the told door open he strikes where everybody else has folded and only our chair is left, if the strike is worth at least T blinds more than the file's move (T 1 and 0.3).
What he keeps is **what our council's own moves win him with his play held** (each priced by 8 play-outs both ways on the same cards), bb/100 of the evening. That is on the high side: his best evening untold is at least as good as this same play untold. The rule on it: the mean at most 5, and the mean plus one standard error at most 7.5, beside both strangers.
If it is broken, the same evenings with a steeper gate (`rise=` 0.1, 0.2, 0.3 in place of 0.04; he knows it and limps for it) and with a cap on the stakes: does one of them shut the hole, and what does it cost us at the weak tables.

**Added at 17:35 UTC, before its first counted hand: a cap on what one hand may say.** Seen on the evenings in costume and on the weak players of the 240 mixed sessions (`../purse/`): he looks unlike us in one hand of five, loudly, and like us in the other four; a real weak player looks a little unlike us in nearly half of his hands. So: no hand may say more than 1 for "not like us" (`loudest=1`, a word that the council has), and the gate's line is flat (`rise=0`).
The same cheat, who knows it, reads our notes and limps as much as it takes; the same cards, 24 evenings beside each stranger, T 0.3, the costume `small`. The cap shuts the hole if he keeps at most 5 (mean) and 7.5 (mean plus one standard error) beside both. Beside it both older lines tighter at once: `rise=0.1` and `fits=10:0.1`. After that 48 more evenings beside each stranger for the lock as it stands and for the cap.

**Added at 18:20 UTC, before its first counted hand: tonight's two forms, which plan ahead.** The same cheat at the two forms of the exam, the told one first: `shared=off&rise=0&door=0.02&fits=10:0.3&shout=1&ahead=12:2&trust=10:0.3` and `rise=0.02&ahead=12:2&trust=10:0.3`, both beside our best bot's own words. Costume `small`, T 0.3, the same cards as the lines above: 24 evenings beside each stranger (0 on, 1,000 on), both forms.
The rule doesn't change: what our council's moves win him with his play held, its plans among them, less the same at our best bot untold, which doesn't plan; mean at most 5, mean plus one standard error at most 7.5, beside both strangers; with his limps charged beside it. The same evenings at the told form without `ahead=` and `trust=` say what planning adds.
What he doesn't know: he reckons with a council that doesn't plan (a planned answer takes 0.26 s for each hand he has in mind). So his strikes are a little worse than they could be; the build is `ahead.patch` on 24e27782a (`--thinks`).

**Added at 18:27 UTC, before its first counted hand: he knows the plans, too.** The same evenings at the told form once more, and now he asks the council that plans what it does, with 60 of our hands in mind, drawn anew for every hand (`--sample 60`, as `claude/gifted-hypatia-gvgjrh` does it for the strikes); in the play-outs that price our moves he reckons with the council that doesn't plan. Same rule.

**Added at 19:09 UTC, with the first 12 evenings beside each stranger of the one who knows the plans seen (+8.2 ± 5.1 and -0.4 ± 3.2) and nothing after them:** the error beside `small` is too large to say anything by the rule, so he plays 24 more evenings beside each stranger (24 on, 1,024 on). The rule is read on all 48, the reading at 24 is shown as well. And the same cheat at the untold form, 24 evenings beside each stranger.

**Added at 19:32 UTC, before their first counted hand: the same evenings on more machines** ([`more.sh`](more.sh)). The one figure that the owner decides by: what does the calm cheat keep at tonight's told form, if he knows our plans (`--sample 60`)? Beside it, on the same cards, our best bot untold. Fresh evenings, the 100th on beside `small` (he wears `small`), the 1,100th on beside the outside bot and the 2,100th on beside `second` (he wears `second` at both).
**The rule is the old one, read once, when the manager says that the machines stop:** the mean at most 5 bb/100 and the mean plus one standard error at most 7.5, beside each stranger. Every evening counts that is there whole at both forms ([`more.py`](more.py)). **The evenings that were played here before (0 to 47 and 1,000 to 1,047) don't count in it**; all of them together are shown beside it.

Cards: 1,321,781 the evenings (0 on beside `small`, 1,000 on beside the outside bot), 1,321,782 more of them, 1,321,783 question 5, 1,321,784 plain hands without a council (what the loud and the strong play win untold), 1,321,820 practice, never counted.

**The rows** are in `rows.tar.xz` ([`pack.sh`](pack.sh); columns that no program reads and his moves left out): `costume/`, `ahead/` (link `costume/small-untold` into it for `keeps5.py`), `rows/` and `limping/`. The bits are rounded to 0.1 there, which moves the read-off of a tighter `trust=` by up to 0.6.

## Seen before the order changed (15:43 UTC, on rows that were there)

The first idea was that a weak player is a little unlike us in nearly every hand, and a striker very unlike us in few. **It is the other way round.** Steps of the sureness by hand, 60th hand on (the rows of `../purse/` and `../count.sh`, lab files):

| | hands that speak against our file (over +0.05) | the middle step | the loudest twentieth |
|---|---:|---:|---:|
| `trap-all` | 83% | +0.92 | over 2.8 |
| the five weak kinds | 40 to 45% | 0.00 to +0.03 | over 0.9 to 3.2 |

So leaving out the loudest hands, or a bound on what one hand may say, would help the striker least of all. (17:35 UTC: true for the grabber. For the calm cheat in costume it is just the thing.)

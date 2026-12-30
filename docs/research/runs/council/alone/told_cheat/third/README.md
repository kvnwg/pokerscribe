# The lock, third mind: can a cheat talk his way past "no weak kind explains him"?

**Status, 30 December 2026, 17:07 UTC: first word, before the comparison with our best bot untold is in.** $0, one container. It adopts nothing.

**Like you're five:** our bot is brave against weak players. A cheat pretends to be weak. The new lock asks: "do you play like *any* weak player I know?" Somebody who grabs all he can doesn't, so he is locked out, and none of my tricks got the grabber back in.
But a good, calm player does look like one of our weak players to the lock. So a cheat who simply plays well, limps now and then to look unlike us, and waits until our bot is brave, stays in the room all evening.

## The answers

**Against the grabber (`trap-all`) and every quieter form of him the lock holds, by far. Against a calm, strong player in costume it doesn't shut at all.** bb/100 of an evening of 300 hands; allowed are 5 (upper 7.5).

| | beside `small` | beside the outside bot | does the lock hold? |
|---|---:|---:|---|
| the grabber, his best way (12 evenings a way) | +0.1 (upper +0.2) | 0.0 (+0.1) | yes |
| 1. savings: sums that may go below 0 | the same | the same | the stop at 0 isn't what holds him |
| 2. the mask changes from hand to hand | he can't | he can't | yes |
| 4. leaves after 33 hands, after 60 | +0.1 (+0.2), +0.1 (+0.2) | 0.0 (+0.1), 0.0 (+0.1) | yes |
| **5. strong play as a mask, a limp now and then, strikes only when alone with us** | **+7.4 ± 3.2** | **+10.2 ± 4.2** | **no: the door is open in 91 to 95% of his hands** |

Both strangers together: **+8.8 ± 2.6** over 48 evenings (beside `small` the mean of T 1 and 0.3 on the same cards; beside the outside bot T 1 alone so far; costume: the file `small`).

**What isn't in yet:** what the same cheat gets from our best bot untold, whose own door his limps open too. That comes off (the evenings are being played), so +8.8 is a figure on the high side.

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

He knows our file and our notes, but not the strangers. For him the grabber's play is no good: taking them for our file, he loses 96 (beside `small`) and 163 bb/100 (beside the outside bot), where plain strong play has +5 and -2 (30,000 hands each). So his best evening is strong play, and that is also the best costume: **0.14 to 0.16 bits a hand**, half of what the line allows.
What the lock can't see, the gate should: strong play doesn't look unlike our file. But he limps for the first thirty hands or so, and again whenever our sureness sinks near the line (0.04 a hand), and that is enough.
A cheat who does know the strangers' files isn't better off in costume: there strong play costs him 63 and 78 bb/100 against the grabber's (60,000 hands each).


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

Cards: 1,321,781 the evenings (0 on beside `small`, 1,000 on beside the outside bot), 1,321,782 more of them, 1,321,783 question 5, 1,321,784 plain hands without a council (what the loud and the strong play win untold), 1,321,820 practice, never counted.

## Seen before the order changed (15:43 UTC, on rows that were there)

The first idea was that a weak player is a little unlike us in nearly every hand, and a striker very unlike us in few. **It is the other way round.** Steps of the sureness by hand, 60th hand on (the rows of `../purse/` and `../count.sh`, lab files):

| | hands that speak against our file (over +0.05) | the middle step | the loudest twentieth |
|---|---:|---:|---:|
| `trap-all` | 83% | +0.92 | over 2.8 |
| the five weak kinds | 40 to 45% | 0.00 to +0.03 | over 0.9 to 3.2 |

So leaving out the loudest hands, or a bound on what one hand may say, would help the striker least of all.

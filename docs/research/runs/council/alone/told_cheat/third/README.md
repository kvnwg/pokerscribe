# The lock, third mind: can a cheat talk his way past "no weak kind explains him"?

**Status, 30 December 2026, 16:05 UTC: the plan and the rule, before any counted hand.** $0, one container. It adopts nothing.

**Like you're five:** our bot is brave against weak players. A cheat pretends to be weak. The new lock asks: "do you play like *any* weak player I know?" The cheat who takes all he can doesn't, so he is locked out. Here I am the cheat who knows the lock, and I look for the sly ways around it.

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

Cards: 1,321,781 the evenings (0 on beside `small`, 1,000 on beside the outside bot), 1,321,782 more of them, 1,321,783 question 5, 1,321,784 plain hands without a council (what the loud and the strong play win untold), 1,321,820 practice, never counted.

## Seen before the order changed (15:43 UTC, on rows that were there)

The first idea was that a weak player is a little unlike us in nearly every hand, and a striker very unlike us in few. **It is the other way round.** Steps of the sureness by hand, 60th hand on (the rows of `../purse/` and `../count.sh`, lab files):

| | hands that speak against our file (over +0.05) | the middle step | the loudest twentieth |
|---|---:|---:|---:|
| `trap-all` | 83% | +0.92 | over 2.8 |
| the five weak kinds | 40 to 45% | 0.00 to +0.03 | over 0.9 to 3.2 |

So leaving out the loudest hands, or a bound on what one hand may say, would help the striker least of all.

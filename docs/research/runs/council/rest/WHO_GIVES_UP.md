# One number a player for how often they give up, only for the price of raises?

31 December 2026, 19:02 UTC, $0. A question of the manager's (18:56 UTC). **A page, nothing is built.**

**No. It is the same question as before, and old rows say that it isn't what makes our raises lose.** At `amateur` and the folk everybody gives up to our raises nearly as often as we believe. What we have wrong is what happens **when somebody stays in**. One number a player can't say that, and an evening shows too little of it to learn it player by player.

**Like you're five.** Our robot dares the other kids. We thought it loses because it doesn't know how often they give up. But it knows that quite well. It loses because the kids who don't give up have better cards than it thinks.

## Why the learner failed, and what came before it

The number is already in our bot. `pull=1:1:0.03` corrects 13 numbers for every player, and "how often do they stay in against a bet" is one of them for each street. It is worth having: without it the bot lost 18.7 ± 2.0 bb/100 at our practice players ([corrections](../bold/corrections/README.md)). But everybody who moved the giving up further won nothing:

| What was tried | Did the forecast get better? | bb/100 |
| --- | --- | --- |
| `shy=`: they give up more to big bets, six numbers for each kind of model ([big bets](../big_bets/README.md)) | Yes, right within 0.01 on 3,055 people it hadn't seen | -1.7 ± 1.6 (formula -7.5 ± 2.8, amateur +5.2 ± 2.4, folk -2.6 ± 3.3) |
| `start=1`: begin where the folk give up ([climb](climb/README.md)) | Not measured | -1.6 ± 0.8 |
| `pull=1:2`: corrections go twice as far (same page) | Not measured | +1.8 ± 0.9, folk -2.6 ± 2.0 |
| The learner of 30 December, a network for all answers ([answers](../answers/README.md)) | Yes, but it finds only a tenth of what is missing at the folk | -2.0 ± 1.4, folk -1.3 ± 2.7 |

Twice the forecast clearly got better and the bot didn't. The learner's page asked whoever tries again to measure first what pays. So I did.

## What makes a raise lose (old rows, looked at again)

The diaries of 25 December ([huge bets](../huge_bets/README.md)) hold, for each raise that was bigger than the file's, what the council believed and what was true. They had been read for bets of more than three pots only. Here are the ordinary ones, **after the flop, up to three pots**, 120 evenings a table, bb a raise:

| | `formula` | `amateur` | `learned` | `folk` |
| --- | ---: | ---: | ---: | ---: |
| Everybody gives up, believed and true, of 100 | 52, 64 | 48, 52 | 53, 58 | 43, 38 |
| Believed to win | +2.6 | +2.9 | +2.9 | +3.5 |
| Won | +2.1 ± 0.3 | +0.5 ± 0.4 | +0.7 ± 0.2 | +1.6 ± 0.3 |
| Of the gap: **how often they give up** | -0.7 ± 0.1 | **-0.5 ± 0.2** | -0.1 ± 0.1 | **+0.2 ± 0.1** |
| Of the gap: **what it brings when somebody stays in** | +1.2 ± 0.6 | **+2.6 ± 0.6** | +0.8 ± 0.7 | **+1.5 ± 0.5** |

The rest of the gap is the luck of the choice (about 0.4) and the file's own move. All figures: `gives_up/reading.txt`.

- **How often they give up is a small part, and at `amateur` it even goes the other way.** What a call brings is believed too high at all four tables, clearly at `amateur` and the folk. Bets of more than three pots at `amateur` are the one place where the giving up costs something (+2.4 ± 0.8 a bet), and there too the call costs more (+9.0 ± 1.6).
- **One number would point the wrong way on some street.** At `amateur` everybody gives up 15 ± 1 of 100 more often than believed on the flop, 2 ± 2 less on the turn and 14 ± 3 less on the river.
- **They lose where people give up more than we think.** `amateur` on the flop: -0.8 ± 0.3 a raise. On the river, where they give up less than we think: +3.9 ± 1.8. If they fold the weak hands, only the good ones are left to call us.
- **The right number, told, gives nothing back.** I moved the belief by the one number that makes it right for the whole table and dropped the raises that then no longer look good: `amateur` +0.4 ± 0.5, folk -0.7 ± 0.5, `formula` -0.3 ± 0.3 bb/100.
- **Charging raises by how likely somebody stays in isn't better either** than charging them by the dice as `margin=` does. With a fifth of the raises gone, `amateur` and the folk together get 0.0 ± 0.1 back, and +0.8 ± 0.5 by the dice. At `amateur` alone the dice do find some bad ones (+1.9 ± 0.7), at the folk nothing does.

**What this can't say.** The rows are from an older bot (V1b, without `pull=` and without the plan, on the lab file). With `pull=` the giving up should be nearer to the truth still, but that isn't measured. A look at raises that were made can only take some away; it doesn't see the ones that a better number would add. And whoever picks the raises that look best always finds them a little less good afterwards, with any picture. The splitting is one of several ways.

**What speaks against me.** Somebody who is told how often each player folds, calls and raises in each of 119 kinds of spot wins a lot: +30 ± 6 for the braver bot A on the lab file, +28 ± 10 of it at `amateur` (`README.md` here, "in the exam's form"). So "how often" is worth something if it is known by street, price and spot. That is 119 numbers a player, not one, and the ways above to learn more of them in an evening brought nothing.

## Is there another question in it?

One: **with which hands do they stay in?** An evening can't show that player by player from our own raises. V1b made 14 such raises an evening at `amateur` and at the folk, somebody stayed in at 7 to 9 of them, so each of the five players did it once or twice, and not all of those show their cards.

It can only come from everything a player does. That word is built already: `tilt=`, how much a player looks at the cards at all. Its run is written down and waits for free cores on this container (`README.md`, "Is the tilt the missing word?"). It isn't a new plan, and it has its own end:

1. **The tilt's run first,** as written, after DARING. If it brings nothing even after 2,000 watched hands, this question is closed too.
2. **Only if it does,** the next thing is a look without any building: the diary again, with today's bot and with `tilt=`, at `amateur` and the folk. The tilt goes on if it takes at least half off "what it brings when somebody stays in" at both. If not, it ends there.
3. **CARE is the other road,** and it runs already: if we can't know who stays in, ask for more before raising. It needs no knowledge about the player.

**My advice: don't build the number.**

To see it again: `gives_up/look.py`, its first lines say how.

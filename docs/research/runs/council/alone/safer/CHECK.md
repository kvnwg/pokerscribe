# The cheat's figures, checked by somebody who didn't write them

**30 December 2026. First word at 02:24 UTC, whole at 05:26 UTC.** All rows are in. $0. Own program: `check/figures.py`, which uses nothing of `read.py`, `pays.py`, `sums.py` or `paper.py`. bb/100, one standard error after the ±. A: `lent-rise-*`. B: `trim-rise-*`.

**Like you're five.** The adding up is right. But next to one of ours alone, the sum lets the cheat play in a silly way: he takes ten more from our robot and gives up a hundred and more that the weak players beside it would have paid him. No clever cheat does that. With the attacker that wins most there, he takes about two from B, about three from today's bot and about seventeen from A.

**What changed since 02:46 UTC.** Today's bot alone has 32 sessions a kind now and not 8: a cheat takes +3.3 from it, not +8.3. A's alone is +17.3 with all three kinds. So A gives him about five times today's there, not twice. And the cheat who picks his cards has been played (claude/fresh-eyes-1): he can't.

## In short

1. **What a strike is worth: right.** The 42 rows for five and two of ours and the 15 for one alone that were there at 02:40 UTC came out the same, middle and error, to the last digit shown (one error by 0.001). The later rows weren't compared one by one; with them my menu and the manager's page agree to 0.1 (A 1.9, 6.6, 17.3; today's alone 3.3 and 3.4).
2. **The sum follows the account's rules: right.** My own sum gives today +13.5 and +6.3, B +0.9 and +3.2 (five, two), as `menu` did then.
3. **Was wrong, mended at 02:36 UTC: the attacker that `menu` picked for one of ours alone.** For five and two an attacker is docked what he is behind at our plain file. For one alone nobody was docked, and there it matters most (below). So `menu` said +10.4 for B, and B failed its own rule. With the attacker who wins most at that table it is **+1.7**, today's is +3.3, and B passes.
4. **Was wrong, small, mended too:** today's with two of ours is +7.7, not +6.3.

## The attacker beside weak players

What each wins a hand at that table with **our plain file** in the chair, so without any council (32 sessions a kind):

| | `trap6` | `fcpa6` | `trap-all` |
| --- | ---: | ---: | ---: |
| `formula` | +1.032 ± 0.049 | +1.382 ± 0.059 | **+2.254 ± 0.071** |
| `amateur` | +1.298 ± 0.070 | +0.985 ± 0.057 | **+2.293 ± 0.093** |
| `learned` | +1.821 ± 0.053 | +1.498 ± 0.046 | **+4.311 ± 0.118** |

`trap-all` wins 100 to 250 bb/100 more there than `trap6`. For B `menu` would take `trap6`, who gets 0.108 ± 0.018 a hand more from B alone, and leaves 1.0 to 2.5 a hand lying at the same table. By the rule of the other two columns ("who is behind is docked that") only `trap-all` counts:

| One of ours alone, a hand | Today | A | B |
| --- | ---: | ---: | ---: |
| `trap-all` | +0.038 ± 0.017 | **+0.177 ± 0.029** | **+0.018 ± 0.025** |
| `trap6`, not docked | +0.041 ± 0.011 | +0.146 ± 0.019 | +0.108 ± 0.018 |
| `trap-all`, less today's on the same cards | | **+0.139 ± 0.026** | **-0.020 ± 0.023** |
| `trap6`, less today's on the same cards | | +0.105 ± 0.017 | +0.067 ± 0.015 |

All three kinds, 32 sessions each, for all three.

**What speaks against me.** I found this at 02:22 UTC with two of B's three kinds on the table, so it is no rule from before the rows, and the rule in `README.md` as written says B fails. And none of the three attackers is the best answer to such a table. Somebody who had `trap-all`'s gain from the weak players and `trap6`'s from B at once would take up to +10.8 from B. The two differ before the flop only, so he can hardly have both in one hand. The honest range for B alone is +2 to +11, with +2 the figure of the best attacker we have; for today's it is +3 to +4. **So B does have a weak spot that today's hasn't: `trap6` gets 6.7 ± 1.5 bb/100 more from it.** Beside weak players that costs him 100 and more elsewhere. Where he loses nothing by playing so, among strong strangers, it may count; that table is being played (claude/bold-rented-1).

## Is today's council summed up by the same rule?

Yes: the same program, the same payers, the same attackers, the same way to pick the worst, and since 04:48 UTC the same number of sessions alone. What is left:

- **Five of ours: the account gets `trap6`'s bookings and `trap-all`'s difference.** `trap-all` is really booked less at our plain file (-0.085 a hand, `trap6` -0.034). With his own bookings today's figure is +10.6 and B's stays +0.9. On the safe side.

## Where the sum is an upper bound, a guess, or too low

The account's rules, read in `agent.rs`, `account.rs` and `notes.rs`, and what the sum makes of them:

| Rule | In the sum | So the sum is |
| --- | --- | --- |
| Price: `pays` x (possible councils)^`copies`, for each of ours, charged if the council was open when the hand began or at one of our moves | the same | right |
| Credit shared by `lent`; what was used counted anew by `counts=now`; no account below 0 | the same as long as the number of ours is known | right |
| Number of ours: everybody whom the notes don't rule out | always the true number | an **upper bound**: until weak players are known the price is higher. A mate ruled out by mistake makes it cheaper, but that was 0 to 2% of the hands (`BREAK_IT.md`, claude/fresh-eyes-1) |
| Gate: 2.94, for A and B 0.04 more with every hand | he opens and shuts it as he likes, for nothing | an **upper bound**, for A and B more than for today: acting weak costs chips, and his strong hands give him away |
| Notes stand still while he strikes | the strikes were played so | an **upper bound**. Live cheats beside weak players took nothing from the first job's three open councils: -0.054 ± 0.025 a hand (`figures.py where`) |
| One strike is worth the same in every hand | the mean | too low on paper wherever the account is short; played, he can't use it (next section) |
| He pays as `trap6` or its two bookkeepers do | those three | **too low** for today's: buying before the flop brings +24.8 from five of ours and not +13.5 |
| He comes once an evening, 300 hands | the same | **too low** for new names |
| Strike of A and B after `gives:6` and `small:1` | the only two disguises | a **guess**: nobody looked for the disguise that suits a form best |
| Two of ours | struck beside three plain files, reckoned as if those three were known strangers | a **guess**. Beside three weak players: today +10.8, B +5.3 |

"Upper" in the menu is only the upper end of the measuring error. It is no upper bound of what a cheat can take. The only hard roof on paper is a council that is open all evening: a hundred times the strike.

## Plans that the sum leaves out

Each form at its worst attacker, in the middle, `figures.py plans`:

| bb/100 | Today, five | A, five | B, five | Today, two | A, two | B, two | Today, alone | A, alone | B, alone |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The menu's plan | +13.5 | +1.9 | +0.9 | +7.7 | +6.6 | +3.2 | +3.3 | +17.3 | +1.7 |
| Buys trust before the flop | +24.8 | +2.0 | +0.9 | +10.5 | +6.6 | +3.2 | +3.4 | +17.4 | +1.7 |
| New names, at their best | +24.7 | +18.0 | +8.5 | +9.8 | +24.7 | +12.8 | +3.2 | +16.7 | +1.7 |
| Picks his seats, on paper | +16.3 | +3.2 | +1.4 | +7.5 | +10.1 | +4.7 | +2.8 | +13.9 | +1.4 |
| Picks his cards, on paper | +22.8 | +6.7 | +2.7 | +9.0 | +17.9 | +8.4 | +3.1 | +15.3 | +1.5 |
| **Picks his cards, played** (lab file) | +3.7 | | 0.0 | +3.6 | | +2.0 | | | |
| A friend pays | +32.5 | +31.8 | +0.9 | +12.0 | +22.2 | +7.4 | +3.6 | +17.6 | +1.7 |
| Roof: open all evening | +36.4 | +133.2 | +62.6 | +12.8 | +33.8 | +17.5 | +3.8 | +17.7 | +1.8 |

Alone it is `trap-all` everywhere. Where picking gives less than the menu's plan he simply doesn't pick. The strikes are the real file's. What a friend and buying bring is from `BREAK_IT.md` (the lab file). The last rows, A's five after the late `small:1`, came at 05:13 UTC and changed nothing: `trap-all` gets +0.843 ± 0.142 a hand there, and +1.332 ± 0.131 after the late `gives:6`, which is A's worst.

- **He picks his hands: my plan, and wrong.** On paper a cheat keeps the gate just shut and opens it with one weak move when he holds good cards. claude/fresh-eyes-1 played it (`PICKS.md` there): one weak move opens the gate in 3 to 24 of 100 tries, he can't shut it again, and he pays for bad cards as often as for good ones. What is left is less than without picking, against today's and against B. That cheat is a good one, not the best possible, and A wasn't played.
- **New names.** With five of ours three times worse for today's than for B. With two of ours B gives a little more than today's (+12.8 against +9.8), because its credit is 30 and not 7.5. The measuring error is as large as the gap.
- **A friend who pays, or buying trust before the flop:** worse for today's than for B everywhere. For B a blind of trust costs more than a strike brings.
- **One of ours alone: the price doesn't matter.** The credit of 60 lasts all evening, and beside weak players `trap-all` is booked 0.25 a hand anyway. There a form is as safe as its moves are, nothing else holds a cheat back. That is why A stands at +17 there.
- **One of ours among strong strangers isn't struck yet;** claude/bold-rented-1 is at it, answer by 08:00 UTC. There `trap6` isn't far behind `trap-all` (0.24 ± 0.15 a hand at our plain files), so what he gets more from B may count: up to about +11 from B.
- **Another disguise.** B asks the average of the models for its calls, today's asks that all agree. So B is easier to lead by the nose, for instance by somebody who first bluffs a lot and then never does. claude/fresh-eyes-1 is to play it; no figure yet.

## May B say "nobody takes more from me than from today's bot"?

| In the middle | Today | A | B | On the same cards, B less today's, a hand |
| --- | ---: | ---: | ---: | ---: |
| Five of ours | +10.6 to +13.5 | +1.9 | +0.9 | the price does it: 4.75 a hand and not 0.30 |
| Two | +7.7 | +6.6 | +3.2 | `trap6` +0.044 ± 0.037, `trap-all` -0.026 ± 0.065 |
| One alone, beside weak players | +3.3 | +17.3 | +1.7 | `trap-all` -0.020 ± 0.023, `trap6` +0.067 ± 0.015 |

**B. With five: yes, by far, under every plan here. Alone beside weak players: "about as much".** By the best attacker there it is -2 ± 2.3 bb/100, so 3 more than today's is about the most that fits the rows. **With two: "about as much, no difference that we can measure"**; those rows can't rule out 8 to 10 more or less, and with new names all evening the paper has B a little higher (+12.8 against +9.8). **Not said for one of ours among strong strangers** until it is played.

**A. No.** With five it takes the cheat's plan down to +1.9, but new names (+18.0) and a friend (+31.8) bring him nearly as much as from today's. With two the menu's plan brings about today's, and new names far more (+24.7 against +9.8). Alone he gets 14 ± 3 bb/100 more than from today's, at each of the three kinds, about five times as much.

## For Kevin

> **About A:** a perfect cheat who first plays badly on purpose takes clearly more from A than from today's bot when it sits alone beside weak players: about 17 bb/100 instead of about 3.
>
> **About B:** he takes much less from B than from today's bot when five of ours sit together, and about as much when two or one do.

To be said with both: these are sums for the cleverest cheat we could think of, not a promise that nobody finds a cleverer one, and one of ours among strong strangers is still being played.

## What was run

`python3 check/figures.py strikes|menu|plans|where|beside TO`, TO from `read.py gather`. Not run: any hand of poker. The files aren't on this machine.

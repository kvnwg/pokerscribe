# The cheat's figures, checked by somebody who didn't write them

**30 December 2026. First word at 02:24 UTC, the rest at 02:40 UTC.** Read at d1f36fe7f, with the archives that were there at 02:26 UTC: all of B's but five of ours late after `small:1`, and of A's two of ours and half of one kind alone. $0. Own program: `check/figures.py`, which uses nothing of `read.py`, `pays.py`, `sums.py` or `paper.py`. bb/100, one standard error after the ±. A: `lent-rise-*`. B: `trim-rise-*`.

**Like you're five.** The adding up is right. But next to one of ours alone, the sum lets the cheat play in a silly way: he takes ten more from our robot and gives up a hundred and more that the weak players beside it would have paid him. No clever cheat does that. With the attacker that wins most there, he takes about two from B and about eight from today's bot.

**Corrected at 02:46 UTC:** more of A's rows are there. One of ours alone gives A's cheat +17.5 (`learned` and `amateur`), and not +26.5 as the first 16 sessions of `learned` said: about twice today's, not three times. The tables below still have the old figure until all rows are there.

## In short

1. **What a strike is worth: right.** All 42 rows for five and two of ours and all 15 for one alone come out the same, middle and error, to the last digit shown (one error by 0.001).
2. **The sum follows the account's rules: right.** My own sum gives today +13.5 and +6.3, B +0.9 and +3.2 (five, two), as `menu` does.
3. **WRONG: the attacker that `menu` picks for one of ours alone.** For five and two an attacker is docked what he is behind at our plain file. For one alone nobody is docked. There it matters most (below). `menu` prints **+10.4** for B and +9.3 for today's, so B fails its own rule ("no more than today's, with one alone too"). With the attacker who wins most at that table it is **+1.8** and +8.3, and B passes.
4. **WRONG, small: today's figures.** Two of ours: +7.7, not +6.3. One alone: +8.3, not +9.3.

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
| `trap-all` | +0.096 ± 0.038 (3 kinds, 8 sessions each) | +0.270 ± 0.085 (`learned` only) | **+0.018 ± 0.025** (3 kinds, 32 each) |
| `trap6`, not docked | +0.013 ± 0.026 | +0.132 ± 0.047 | +0.108 ± 0.018 |

**The mend:** in `menu`, for one alone, take `trap-all`'s row, or dock each attacker what he is behind at `with_file`. For today and for A nothing changes, they have `trap-all` already.

**What speaks against me.** I found this at 02:22 UTC with two of B's three kinds on the table, so it is no rule from before the rows, and the rule in `README.md` as written says B fails. And none of the three attackers is the best answer to such a table. Somebody who had `trap-all`'s gain from the weak players and `trap6`'s from B at once would take up to +10.8 from B. The two differ before the flop only, so he can hardly have both in one hand. The honest range for B alone is +2 to +11, with +2 the figure of the best attacker we have; for today's it is +8 to +10.

## Is today's council summed up by the same rule?

Yes in the main: the same program, the same payers, the same attackers, the same way to pick the worst. Four differences:

- **Alone, what a strike is booked is lent from five for today (+0.092) and measured for B.** Where it was measured it is about 0 (-0.009 to +0.025). With 0 today's figure is +8.3.
- **Two of ours: the worst is picked by the strike a hand, not by the evening.** `trap6` has 0.131 and `trap-all` 0.128, but `trap-all` is booked more, and his evening is +7.7. `trap6`'s is +6.3.
- **Five of ours: the account gets `trap6`'s bookings and `trap-all`'s difference.** `trap-all` is really booked less at our plain file (-0.085 a hand, `trap6` -0.034). With his own bookings today's figure is +10.6 and B's stays +0.9. On the safe side.
- **Today's has 8 sessions a kind alone, B 32.** Today's alone is +8.3 give or take 3.8, so the column can hardly tell two forms apart. **Worth playing, $0:** today's way alone, sessions 8 to 31 (`strikes.sh formula ... today`, the same for `amateur` and `learned`), about 35 minutes a kind on the machines that just finished them. They stand on the same deals as B's 32.

## Where the sum is an upper bound, a guess, or too low

The account's rules, read in `agent.rs`, `account.rs` and `notes.rs`, and what the sum makes of them:

| Rule | In the sum | So the sum is |
| --- | --- | --- |
| Price: `pays` x (possible councils)^`copies`, for each of ours, charged if the council was open when the hand began or at one of our moves | the same | right |
| Credit shared by `lent`; what was used counted anew by `counts=now`; no account below 0 | the same as long as the number of ours is known | right |
| Number of ours: everybody whom the notes don't rule out | always the true number | an **upper bound**: until weak players are known the price is higher. A mate ruled out by mistake makes it cheaper, but that was 0 to 2% of the hands (`BREAK_IT.md`, claude/fresh-eyes-1) |
| Gate: 2.94, for A and B 0.04 more with every hand | he opens and shuts it as he likes, for nothing | an **upper bound**, for A and B more than for today: acting weak costs chips, and his strong hands give him away |
| Notes stand still while he strikes | the strikes were played so | an **upper bound**. Live cheats beside weak players took nothing from the first job's three open councils: -0.054 ± 0.025 a hand (`figures.py where`) |
| One strike is worth the same in every hand | the mean | **too low** wherever the account is short (next section) |
| He pays as `trap6` or its two bookkeepers do | those three | **too low** for today's: buying before the flop brings +24.8 from five of ours and not +13.5 |
| He comes once an evening, 300 hands | the same | **too low** for new names |
| Strike of A and B after `gives:6` and `small:1` | the only two disguises | a **guess**: nobody looked for the disguise that suits a form best |
| Two of ours | struck beside three plain files, reckoned as if those three were known strangers | a **guess**. Beside three weak players: today +10.8, B +5.3 |

"Upper" in the menu is only the upper end of the measuring error. It is no upper bound of what a cheat can take. The only hard roof on paper is a council that is open all evening: a hundred times the strike.

## Plans that the sum leaves out

Each form at its worst attacker, in the middle, `figures.py plans`:

| bb/100 | Today, five | B, five | Today, two | A, two | B, two | Today, alone | A, alone | B, alone (`trap-all`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| The menu's plan | +13.5 | +0.9 | +7.7 | +6.6 | +3.2 | +8.3 | +26.5 | +1.8 |
| Buys trust before the flop | +24.8 | +0.9 | +10.5 | +6.6 | +3.2 | +9.0 | +26.8 | +1.8 |
| New names, at their best | +24.7 | +8.5 | +9.8 | +24.7 | +12.8 | +8.1 | +25.6 | +1.8 |
| **Picks his seats** | +16.3 | +1.4 | +7.5 | +10.1 | +4.7 | +7.0 | +21.2 | +1.8 |
| **Picks his cards** | +22.8 | +2.7 | +9.0 | +17.9 | +8.4 | +7.9 | +23.4 | +1.8 |
| A friend pays | +32.5 | +0.9 | +12.0 | +22.2 | +7.4 | +9.3 | +26.9 | +1.8 |
| Roof: open all evening | +36.4 | +62.6 | +12.8 | +33.8 | +17.5 | +9.6 | +27.0 | +1.8 |

The strikes are the real file's. What a friend and buying bring is from `BREAK_IT.md` (the lab file). In B's last column the plans that pick or pay bring no more than +1.8, because its account is full anyway. A's five weren't struck yet; with the rented job's `agreed` way (+1.031 a hand) the menu's plan is +1.5.

- **He picks his hands. New, and it hits B harder than today's.** A hand is charged only if the council is open. So a cheat keeps the gate just shut, and opens it with one weak move when he holds good cards (`opened` in `agent.rs` counts the moves of the hand being played). In the first job's live rows the best 29% of the cards bring 87% of a strike's gain, and half of the seats 79%. Where the account is short he gets three times as much for each charged hand. Today's is open nearly always with two of ours or one, so there is little to pick there. With two of ours this lifts B to about today's level. Nobody has played it.
- **New names.** With five of ours three times worse for today's than for B. With two of ours B gives a little more than today's (+12.8 against +9.8), because its credit is 30 and not 7.5. The measuring error is as large as the gap.
- **A friend who pays, or buying trust before the flop:** worse for today's everywhere. For B a blind of trust costs more than a strike brings.
- **One of ours alone: the price doesn't matter.** The credit of 60 lasts all evening, and beside weak players `trap-all` is booked 0.30 a hand anyway. There a form is as safe as its moves are, nothing else holds a cheat back. That is why A stands at +27 there.
- **One of ours among strong strangers was never struck.** There `trap6` isn't far behind `trap-all` (0.24 ± 0.15 a hand at our plain files), so his +0.108 may count. That would be up to about +11 from B, and nobody knows today's figure.
- **Another disguise.** B asks the average of the models for its calls, today's asks that all agree. So B is easier to lead by the nose, for instance by somebody who first bluffs a lot and then never does. Not played, no figure.

## May B say "nobody takes more from me than from today's bot"?

| In the middle | Today | B | On the same cards, B less today's, a hand |
| --- | ---: | ---: | ---: |
| Five of ours | +10.6 to +13.5 | +0.9 | the price does it: 4.75 a hand and not 0.30 |
| Two | +7.7 | +3.2 | `trap6` +0.044 ± 0.037, `trap-all` -0.026 ± 0.065 |
| One alone, beside weak players | +8.3 | +1.8 | `trap-all` -0.024 ± 0.051, `trap6` +0.058 ± 0.030 |

**With five: yes, by far, under every plan here. With two and with one: "about as much, no difference that we can measure".** The rows can't rule out 8 to 10 more or less. **For A: no.** One of ours alone gives about +27 (`learned` only, ± 9), three times today's, and `trap-all` takes 0.325 ± 0.067 a hand more from it than from today's on the same cards.

## For Kevin, true whatever comes of the rest

> Somebody who knows our bot inside out and first plays badly on purpose can win something back from every one of the three. From B, in our sums, about as much as from the bot we have today, and much less when five of our bots sit together; from A clearly more when it sits alone, about twice as much. These are sums for the cleverest cheat we could think of, not a promise that nobody finds a cleverer one.

## What was run

`python3 check/figures.py strikes|menu|plans|where|beside TO`, TO from `read.py gather`. Not run: any hand of poker. The files aren't on this machine.

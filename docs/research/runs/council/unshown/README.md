# What nobody shows: gifts in hands without turned-up cards ($0)

**In plain words.** The council may act only while everybody still in has paid for it, and only hands whose cards were turned up count as paid. That is about 6% of the hands. Somebody who calls with 45% of the hands where our file calls with 20% must have given something away even if no card is ever shown. This page asks how much, and whether it can be booked so that no cheat can fake it. **Nothing here adopts anything.**

**The answer, 29 December 2026, 22:36 UTC: a lot is hidden, and it can't be booked safely. Stop after step 2, nothing goes to the table.**

1. **It is there.** A weak player gives 32.6 ± 1.4 big blinds a session before the flop that nobody sees, two thirds as much as today's book holds (48.6 ± 5.8).
2. **How often somebody plays proves next to nothing.** Of the 28 big blinds of first decisions that we priced closely, the least that anybody with the same habits can have given is **5.8**, even if the book knew the player's habits perfectly from the first hand. It would have to replace the 7.7 that today's book sees of the same decisions. So the accounts would hold less than now, where 30% more were asked. Our weak players enter not much more often than our file, they enter with the wrong cards, and a few hands more just past our border cost almost nothing.
3. **The other way round it works too well.** Somebody who acts weak by limping with everything is booked in full, 61 of 60.
4. **My own second try: let a shown hand count for more the rarer our own dice let a hand come to its end.** That can't be faked, whoever plays together. It books more (+31% ± 14 in its boldest form), but in few big lumps, and **the hands that are paid for don't become more** (0.6 ± 0.5 fewer in 100). Not worth building.
5. **What was wrong in the question: the sum isn't what is short, the steady flow is.** Today's accounts hold 49 big blinds a session and a session costs 18, and still all five players of a table are paid up in only 48% of the hands. A book that saw every card before the flop would bring that to 84%.

**The plan, written on 29 December 2026 before the first counted hand** (the idea and the bars are the manager's of the same evening).

## The rule

At a player's first decision of a hand the player's cards are uniform, whatever the player is up to. For a public spot s, cards h and a move a, g(s,h,a) is what the account would book if the cards were shown: the strict gift less the gain (`engine/crates/council/src/account.rs`). A score S(s,a), fixed before the hand, may be booked in every hand if the average over h of [the largest S(s,a) - g(s,h,a) over a] is at most 0. Then nobody books more on average than they gave there. The best S for a player who does a with chance q(a) books the least that anybody with these chances can have given: the cheapest way to hand out the moves over the cards.

## Steps, sizes and stops

| Step | What | Size | Go on only if |
| --- | --- | --- | --- |
| 1. How much is there? | Every move of a player priced (400 deals a move, as in the account) with the player's own cards, shown or not (`examples/unshown.rs`): strict gift less gain, by street, first decision or later, shown or not | `formula`, `amateur`, `learned`, `gut`, open `folk`: 30 tables of five of a kind and our file, 300 hands, every one of the five counted. Our file, a stranger's file and six ways to act weak: 60 sessions beside five copies of our file | Hidden gifts before the flop, less the gains, are 8 big blinds a session or more in the mean of the five weak kinds; if not, only with a safe way to the later streets |
| 2. On paper | The table g for the spots that come up, S chosen hand by hand from the player's own past, and what it books, beside today's account | The hands of step 1, and fresh ones for the final count | The accounts hold 30% more than today's in the mean of the weak kinds, at hand 100 and at the end, and no player books more than they truly gave by two errors, the best cheat against this very book among them |
| 3. At the table | A word of the engine, off by default and in `NOT_IN_AN_EXAM`: today's council with the new book against today's council, and the same for `bold=0.19:1:agreed`; then the cheats | Sizes are written here before it starts | One booked blind costs every cheat at least one blind, with two errors |

- **File:** the lab file of [`../../fresh_eyes/MIXED.md`](../../fresh_eyes/MIXED.md) (12 minutes of training, 20 card groups), and its stranger. Small files, so the figures say how the parts compare, not what `five` would book.
- **Seeds:** `unshown-gifts`, 1,320,701 to 1,320,740; 731 to 740 practise and are never counted. Step 1: cards 1,320,701, weak players of the tuning seeds 1,316,672 (exam kinds and `gut`) and 1,317,858 (open `folk`) unless the program says otherwise. The sealed people and the held-out tables are played by nobody.
- **The unit of error is the session.** Big blinds a session of 300 hands, ± one standard error.

## Step 1: how much is there? (read 29 December 2026, 21:32 UTC)

**Enough, and nearly all of it in one place: the first decision before the flop.** Big blinds a session that one player gives, strict gifts less gains, on the lab file; [`step1.txt`](step1.txt) has every part.

| | All of it | **Never shown, before the flop** | Shown: what is booked today |
| --- | ---: | ---: | ---: |
| `formula` | 85.6 ± 3.6 | **21.1 ± 1.1** | 28.6 ± 3.2 |
| `amateur` | 67.1 ± 5.1 | **16.8 ± 1.6** | 38.5 ± 4.5 |
| `learned` | 80.0 ± 5.1 | **38.0 ± 2.1** | 15.1 ± 3.1 |
| `gut` | 205.8 ± 34.4 | **52.1 ± 5.5** | 112.8 ± 27.2 |
| Open `folk` | 140.7 ± 14.3 | **34.9 ± 3.0** | 47.9 ± 7.0 |
| **Mean of the five** | | **32.6 ± 1.4** | 48.6 ± 5.8 |
| Our own file | 0.8 ± 0.6 | 0.1 ± 0.1 | 0.8 ± 0.3 |
| The stranger's file | 20.9 ± 5.1 | 1.6 ± 0.6 | 8.7 ± 3.6 |
| Limps with every hand it can | 64.1 ± 1.6 | 50.3 ± 1.1 | 12.6 ± 1.1 |

- **The bar was 8, it is 32.6.** It passes at each kind alone.
- **It is the first decision.** Second and later ones before the flop are rare (4 to 5 in 100) and add little.
- **A strong player hardly gives there:** the stranger 1.6 against 8.7 that today's book takes for gifts. So a book of first decisions would be the more honest one with strong players.
- After the flop as much again is hidden (12 to 58), but there the cards are no longer uniform.
- **The sums are right in chips.** Three ways to act weak lose what they are said to give (3,000 sessions each beside our file in the same seat): limping 63.1 ± 2.7 (said: 64.1 ± 1.6), entering for up to three big blinds 156.7 ± 4.3 (153.7 ± 2.6), giving up after the flop 175.9 ± 2.6 (165.6 ± 4.4).

## Step 2a: a score for first decisions (read 22:24 UTC)

**The rule as written had to be mended first.** With g as the strict gift *less the gain*, the best score has to allow for a player who takes every gain there is, and it books less than nothing for everybody (our own file -13 a session). A cheat's real price is what he gives up against his own best move. That is never less than the strict gift alone, so g is the strict gift, without the gain. Then a score of 0 is always allowed and the rule is as safe as asked.

The table g: 110 spots, 82% of the weak players' first decisions, every one of 169 hands and every usual size, 3,200 to 4,800 deals each ([`table.tab.gz`](table.tab.gz)). Big blinds a session at these spots, per player ([`least.txt`](least.txt), [`step2.txt`](step2.txt)):

| | Given, by the table | The least by the kind's habits | **... and by this very player's** | Learned hand by hand, as a bot could | What today's book sees of first decisions |
| --- | ---: | ---: | ---: | ---: | ---: |
| `formula` | 20.8 | 1.8 | **4.2** | 1.7 ± 0.1 | 5.8 ± 0.6 |
| `amateur` | 21.5 | 1.3 | **5.7** | 3.1 ± 0.4 | 4.2 ± 0.5 |
| `learned` | 31.3 | 0.9 | **1.5** | -1.3 ± 0.1 | 3.7 ± 0.6 |
| `gut` | 38.7 | 4.8 | **9.4** | 6.1 ± 1.0 | 15.8 ± 2.4 |
| Open `folk` | 29.8 | 3.1 | **8.1** | 4.4 ± 0.8 | 9.2 ± 0.9 |
| **Mean** | 28.4 | 2.4 | **5.8** | 2.8 | 7.7 |
| Our own file | 0.1 | 0.1 | 0.2 | -4.7 ± 0.2 | 0.1 ± 0.1 |
| The stranger | 1.1 | 0.1 | 0.2 | -4.4 ± 0.2 | 0.1 ± 0.1 |
| Limps with everything | 60.3 | 61.1 | 61.1 | 48.6 ± 0.3 | 11.0 ± 0.6 |

- **The bold column flatters the idea:** it knows the whole session beforehand. Spread over all first decisions it would be about 7, still under what it replaces.
- **Why so little.** First to act, `formula` folds 71 of 100 hands and our file 81. The ten hands more could be the next best ones, and those cost 0.07 to 0.13 big blinds each. Who gives 0.10 a decision has proven 0.004.
- **More moves before the flop don't help:** later ones there are 4 to 5 in 100.
- The sharpest cheat against this score was not played, because the score fails before safety is asked.

## Step 2b: our own dice (read 22:19 UTC, exploratory: two of the kinds had been looked at before the rest was in)

**The idea.** After a gift the hand is shown only if we don't end it. Nobody knows whether we will check, bet or fold, but we know our chances. So a gift starts with weight 1, and at each of our decisions the weight is shared out anew over what we may do so that its mean stays 1: nothing for the fold that ends the hand, nothing for the bet, all for the check or call. At the end a shown hand books gift times weight. Whatever the others do, on average no more is booked than was given, because only our own dice move the weight. That holds against two cheats who play together, too. It needs our true chances: where the council or the thinking moves instead of the file, the weight would have to stand still.

Mean of the five weak kinds, 30 sessions each, beside today's book ([`own_dice.txt`](own_dice.txt)):

| The weight moves | Booked at hand 100 | Booked at the end | Hands an account covers at 0.06 | All five covered at 0.06 | All five covered at 0.19 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Never (today) | 15.5 | 48.6 | 84.5% | 47.6% | 16.9% |
| When only our fold would end it | +0.4 ± 0.1 | +0.6 ± 0.6 | +0.2 ± 0.2 | -0.7 ± 0.5 | +0.3 ± 0.2 |
| At every decision after the flop | +2.1 ± 1.0 | +5.1 ± 1.4 | +0.7 ± 0.3 | +1.1 ± 0.8 | +0.6 ± 0.3 |
| At every decision | **+6.4 ± 4.5** | **+15.0 ± 7.0** | **-0.6 ± 0.5** | -1.9 ± 1.2 | -0.6 ± 0.5 |
| *A book that sees every card before the flop* | +10.1 ± 0.5 | +32.6 ± 1.4 | +12.0 ± 0.6 | **+36.4 ± 1.5** | **+26.4 ± 1.2** |
| *A book that sees every card* | +21.1 ± 1.3 | +67.3 ± 2.9 | +12.9 ± 0.7 | +40.3 ± 1.7 | +43.4 ± 1.4 |

- **By the letter of the bar the boldest form comes near** (42% and 31% more in the accounts, with large errors). By its sense it fails: one lucky hand books up to several hundred big blinds for a player who is paid up anyway, and the one who is short stays short.
- Our file, the stranger, the limper and two more ways to act weak never book more than they give by two errors in any form.

## What I would do with this

- **Close this line,** and don't measure a book by its sum any more, but by the share of hands in which everybody still in is paid up. By that measure the ceiling is high (48% to 84% at today's price), and what fills it are small payments in many hands.
- **Sharing among accounts is the one known way to turn lumps into a flow.** It was built and tried as rule G (`../cheaper_safety/README.md`): +3.0 ± 1.6 on fresh cards, not enough, and its safety is thin.
- **What would change my mind:** a sign of the cards themselves in hands that stay hidden. How often somebody enters is none.

**What this can't say.** One small lab file, 30 sessions a kind. `five` is tighter or looser at some spots, but the reason (the next best hands cost almost nothing) is the same for every good file. Everything in step 2 was read on the cards of step 1; the fresh ones that the plan keeps for a final count weren't needed for a no. The share of paid-up hands is worked out on paper with one council at the table; no council played here.

Programs: `programs/run.sh` has them all in order. Rows of step 2b: [`rows_own.tgz`](rows_own.tgz). Those of step 1 are 10 MB and come out again in 25 minutes.

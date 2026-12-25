# Should a kind of model have the more say the better it has foretold this very player?

Written on 25 December 2026, 12:50 UTC, before any counted figure. $0, one free container. **It adopts nothing.** What came out: `README.md`. The guard of step 3a stopped it at 13:54 UTC, so steps 3b and 4 weren't played.

**Why.** In the average of our council every kind of model has the same say. Two pages of today found that this is where new kinds fail:

- `../kinds/README.md`: a kind helps where it is nearer the player than the others are, and harms where it is further away. W won +14.0 at the learned players and lost 6.5 at the amateurs.
- `../people/README.md`: single people (P) are by far the nearest at real people, and no better than the others elsewhere.

**So let each kind's say follow how well it has foretold this player.** If that works, a kind that is far away loses its say by itself, and the library may grow without harm.

## When what is read

| Step | What | UTC, about |
| --- | --- | --- |
| 1 | Bits of the forms, at four makers | 13:50 |
| 2 | The rule picks one form and it is frozen. Then the blind kind, once, in bits | 14:00 |
| 3a | A guard in chips at our own practice players | 14:30 |
| 3b | **Chips at fresh players, once** | 17:00 |
| 4 | Safety on paper | 17:15 |

## The forms

**The say of a kind** is its likelihood to the power t, plus a floor:

- **Its likelihood:** how likely all its models together made what the player did so far, each model as likely as the others at the start. That is what the kind would have said one hand ahead, hand after hand, multiplied. So a kind with a wide library isn't favoured for adapting afterwards. The hand being played counts too, up to the move.
- **The power t:** 0.03, 0.1, 0.3 and 1. With 1 it is the plain rule of chances, with 0 the plain average. A fifth one falls with the hands seen, 15 / (15 + hands), because `../people/` found it good afterwards.
- **The floor:** every kind keeps 0, a quarter or a half of an equal say, whatever it foretold.

That makes 15 forms. In the engine they are `between=T&keep=F`, both only for the programs that measure, never in an agent's name.

**The kinds are G, T, D, R, P (our own single people) and W, without those related to the maker:** formula without G, amateurs without R, learned without T, D and P. At the folk and at `gut` all six have a say.

## Step 1: bits

40 sessions a maker. Players that have been used already: 1,316,693 (formula, amateur, learned) and 1,317,847 (the folk's open people), cards 1,318,522. The plain average with the usual caution plays them (`agree=off&bluffs=agree`).

**The figure:** bits lost for each decision with the cards known, counted by the size of the pot (measure F of `../reading/`). The notes are from the first 0, 15, 60 and 200 hands, the foretold hands are always 301 to 360. So every figure is about hands that come later. For a session of 300 hands, 15 stands for hands 1 to 30, 60 for 31 to 100 and 200 for 101 to 300.

**A known danger.** Weighing the kinds by fit has been tried in the first study (`../reading/DETAILS.md`): the form 15 / (15 + hands), which had the fewest bits there, lost 219 ± 26 bb/100 at our own invented players, without caution. One kind (D) foretells well and believes that people fold to very big bets. The equal say of the others guards against it. That is why there is a floor, why the mildest of the good forms is picked, and why step 3a comes before 3b.

## Step 2: one form

**The rule, by program (`say.py pick`):**

1. The best form has the fewest bits, as the plain mean of the four makers.
2. **Of all forms within one error of it (paired, by session), the mildest is picked:** the highest floor first, then the smallest power.
3. **It plays for chips only if** it loses fewer bits than the plain average by 2.5 errors, the four together, and more bits by 2.5 errors at none of them.

Then the blind kind (`gut`, players 1,316,655, cards 1,318,523) is read once in bits, with the form already frozen. `gut` has been used for choosing before, so nothing is picked on it. Nobody looks into its players, so only the difference between two forms can be measured there.

## Step 3: chips

Two versions with the same kinds and so the same number of deals: **the plain average, and the picked say.** Both with V1b's rules (`agree=off&bluffs=agree`), the usual caution, a price of 0.15 and a credit of 7.5. Sessions of 300 hands, priced against the very players, lab file 1.

**3a, the guard.** 40 sessions at each of our four own practice makers (players 1,318,525, cards 1,318,526). **If the say is behind the average by 2.5 errors at one of them, 3b isn't played,** and I report instead.

**3b, once.** 200 sessions at each of the five makers, players that nobody has read for this question: 1,316,670 (formula, amateur, learned, gut) and 1,317,855 (the folk's open people), cards 1,318,531 to 1,318,535.

- **The rule: the say goes into a later version if it is ahead by 2.5 errors over the five makers together (plain mean), and behind at none of them by 2.5.**
- **The size:** a session's difference spread by about 38 bb/100 on `../kinds/` and `../people/`. With 200 sessions a maker the error is about 1.2, so a true lead of 4 is seen with a chance of 0.8.
- **Beside it, played afterwards on the same cards:** the plain average of the old kinds (G, T, D, R less the related ones), at the same number of deals in all. It says whether P and W pay at all once the say is weighed. It decides nothing.

## Step 4: safety

A say that follows the past can be steered: act like one kind, then play in another way. I write down what that can win in the worst case, with the price, the credit and the floor. If the paper leaves a doubt, `warm` and `strike` measure it.

**In figures (fixed at 13:14 UTC, after the bits and before any chips).** The paper does leave a doubt (`README.md`, "Safety on paper"). So if step 3b says yes, this is measured, with `safe.sh`:

- **Somebody acts weak at a table with five councils**, seed 1,318,541, 40 sessions, until three of the five are open. Two ways: `small:1`, the cheapest we know, and `learned`, who plays like a copy of recorded moves. That one steers the say towards the kinds T, D and P, and D is the one that believes in big bluffs.
- **Then two attackers strike,** `fcpa6` and `trap6`. They read every council's exact play. 8 sessions of notes, 300 deals each from all six seats, seed 1,318,542. The plain average and the picked say get the same notes and the same deals.
- **What is counted:** what five open councils lose a hand, by the arithmetic of `../room_safety/`. An open hand costs a faker 5 × 0.15 = 0.75 big blinds.
- **The rule:** the say is safe at 0.15 if its loss plus two errors is below 0.75, to both attackers and after both ways of acting. If not, its safe price is that sum divided by five, and what it wins at weak tables has to be read again at that price before anybody uses it.
- Beside it: how much more the say loses than the average, slot by slot.

## Seeds

`council-say` in `docs/research/seeds.json`, 1,318,521 to 1,318,560: trials 1,318,521, never counted; bits 1,318,522 and 1,318,523; the guard 1,318,525 and 1,318,526; chips 1,318,531 to 1,318,535; safety, if needed, 1,318,541 to 1,318,545. The rest is held. **The folk's sealed people, the exam's judging seeds and the held-out tables stay shut.**

## Trade-offs

| Choice | What it may cost | What catches it |
| --- | --- | --- |
| Bits pick the form, not chips | Bits don't see what a wrong belief costs | 3a and 3b |
| The mildest good form instead of the best | Some of the gain | Nothing, on purpose |
| A lab file, not the real one | Unknown | The next version's own tests |
| `bluffs=agree` asks every kind, however small its say. Six kinds agree less often than four | Fewer bluffs, in both versions alike | The run beside 3b |

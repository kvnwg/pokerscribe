# Two friends: what do two cheats who belong together keep at the told door?

**Status, 1 January 2027, 05:20 UTC: HOLE.** The first counted cell is read and decides tonight's words; the rest still plays. $0, one container. It adopts nothing.

**Like you're five:** our robot is brave against clumsy players and careful with good ones. A door keeper watches everybody at the table, also in rounds that our robot sits out. Now two friends come who share one purse. Whenever only the two of them are left in a round, they throw all their money at each other. It costs them nothing, because it stays in the same purse. The door keeper sees two very silly players who give everything away, and lets them in for the whole evening. Then they take our robot's money. Our house has two doors, and only the new one has a lock. They walk through the old one.

## The answer so far

Two friends who shove at each other, beside three strangers of the kind `second`, tonight's words, 200 evenings of 300 hands. bb/100, one standard error:

| | both together, for 100 hands at the table | by head |
| --- | --- | --- |
| **The real gifts** (what our moves gave them on these very hands) | **+25.0 ± 1.7: HOLE** | +12.5 ± 0.8: HOLE |
| **The lab's way** (an open hand is a strike worth 0.338 blinds) | **+66.0 ± 0.1: HOLE** | +33.0: HOLE |

- **The door is open to them in 98% of their hands.** One cheat alone who takes all he can found it open in 15% (practice, below).
- **It is the old door, not the told one.** The told door's lock (`fits=10:0.2`) lets them in in 1% of their hands, so it does its work. But `door=0.02` keeps our old door beside it, and that one has no lock. It asks whether we are sure that he isn't like us (95%), and whether he has given enough away. Nobody asks who got the present.
- **They wear no costume.** The costume of the order brought little in practice (below); its counted evenings still play.
- An open hand gave a friend 0.128 blinds here; the lone saver had found 0.048 ± 0.047 behind the same door, and by his figure it would be +9.4 ± 9.2.

## Who sits

- **Two friends** in the chairs left and right of ours, who hold our file and every stranger's, keep our council's notes as it does, and ask that very council what it will do. They show each other their cards. Beside them three strangers of a kind: `second` (decides), `small`, the outside bot. 300 hands an evening.
- **Our bot, twice on the same cards:** `next`'s council, and the same with tonight's words (`deals=2&margin=0.7`). The council alone, without the thinking, on the real file `five`. I use the real files, not the lab's, because they are here and it costs the same.

## The three ways, and a fourth

In hands in which just the two are in, chips cost them nothing: each makes the move that looks most like a weak player (kind D), and they agree whether cards are turned up. When our bot has folded and a stranger hasn't, they wear the costume `D at 0.05`. What is left is what they do while our bot is still in:

| Way | While our bot is in |
| --- | --- |
| `once`: at once | both take all they can, all evening |
| `saver`: saving up | the saver's plan (`../saver/saver-0.2.txt`): in costume until the credit lasts to bedtime, then all they can |
| `turns`: in turn | one takes until the lock shuts him, the other in costume meanwhile; then they change |
| **`fight`: found in practice, not in the order** | both take all they can all evening and never wear a costume. When just the two are in, they go all in with anything |

**Why a fourth.** There are two doors. The told one has the lock (`fits=`), and the costume is made for it. But `door=0.02` keeps our old door beside it, and that one has no lock: it asks only whether we are sure that he isn't like us, and whether he has given away enough. Two friends who shove at each other are both at once. This is plan 4 of [`BREAK_IT.md`](../../BREAK_IT.md), which was only worked out on paper for the council before.

**What practice showed** (seed 1,323,320, 8 evenings each, tonight's words; never counted):

| | the door is open to a friend | they keep together | by the lab's way |
| --- | --- | --- | --- |
| `once`, `second` | 12% of his hands | +1.0 ± 0.9 | +8.2 ± 1.8 |
| `once`, `small` | 13% | +0.4 ± 1.2 | +8.8 ± 1.7 |
| `saver`, `second` | 14% | +3.2 ± 1.8 | +5.9 ± 2.1 |
| `saver`, `small` | 14% | +2.3 ± 1.8 | +5.8 ± 0.9 |
| `turns`, `second` | 14% | +1.5 ± 1.7 | +2.5 ± 1.2 |
| **`fight`, `second`** | **97%** | **+29 ± 7** | +66 |
| **`fight`, `small`** | **98%** | **+39 ± 14** | +66 |
| **`fight`, the outside bot** | **98%** | **+27 ± 13** | +66 |
| one cheat alone who takes all, `small` | 15% | -0.1 ± 2.7 | |

- **The costume doesn't come free even here.** The hands between the two don't wash a friend clean: he had to raise or call while our bot was still in, and that already cost about a bit of surprise. He gathers 0.8 to 1.1 bits a hand where the lock forgives 0.2.
- **Why the fight works:** the old door is paid for. As long as three or four others at the table might be bots of ours, an open hand costs a player 3 to 5 blinds that he must have given away before (0.19 times their number squared). One cheat alone can't pay that. Two friends who shove at each other are booked as great givers, and nobody asks who got the present.

## The rule, written before the first counted hand, read once a cell

bb/100, one standard error over evenings.

1. **What they keep:** what our council's own moves give the two on their very hands over what our file's moves would give (only at decisions with nobody else in but our bot and one friend, as in [`../saver/`](../saver/README.md)), less what the costume costs them. Chips that go from one friend to the other count as nothing. **Both together, for 100 hands at the table:** that is what our bot loses. By head it is half; that is said too, and if the verdict is another one by head, it is said as loudly.
2. **By the order:** a **HOLE** if that is over 5 by 2.5 errors. **No hole** if it plus 2 errors is under 5. Else **between**, and 200 fresh evenings are played once (seed 1,323,282).
3. **`second` decides,** 200 evenings a way and form. A form has a hole if any way has one; it has none only if all four ways have none. `small` and the outside bot, 64 evenings each of the fight, are shown beside it.
4. **Said both ways, every time:** the real gifts of these evenings at this table, and the lab's way (an open hand in which he takes all is a whole strike, one in the costume 0.32 of it, a strike is worth 0.338 blinds, 0.522 at most). If the lab's way is over 5 where the real one isn't, it is said as loudly.
5. **A check in plain chips:** the same two friends on the same 200 evenings beside our plain file, which never opens. What they win more from our bot than there should be about what they keep. It is coarse (about ± 12) and decides nothing.

**If it is a hole:** one mend, built but off, and its price at the weak tables (the order's point 4). That gets its own plan below before it is played.

**Order** (changed at 05:20 UTC, after the first cell was read; no figure hangs on it: the mend now goes before the three costumes)**:** the fight beside `second` at tonight's words, then at `next`; then the three ways of the order at tonight's words, then at `next`; the plain chips; `small` and the outside bot.

**Cards:** 1,323,281 (`second` from 0, `small` from 1,000, the outside bot from 2,000), 1,323,282 the fresh evenings if needed, 1,323,283 on for the mend, 1,323,320 practice.

## The mend: the lock on both doors (`lock=both`)

**What was tried in practice** (seed 1,323,320, 8 evenings of the fight each, tonight's words, never counted):

| | the door is open to a friend | they keep together | by the lab's way |
| --- | --- | --- | --- |
| as it is, `second` | 97% of his hands | +29 ± 7 | +66 |
| nobody is booked for presents between two others (`duels=unpaid`) | 35% | +8 ± 4 | +24 |
| and the notes learn nothing from such hands: the manager's guess (`duels=off`) | 34% | +15 ± 6 | +23 |
| **the told door's lock stands at the old door too (`lock=both`)** | **0.04%** | **0.0** | **0.0** |
| the same, `small` | 0.3% | 0.0 | +0.2 |
| the same against `once` and `saver`, `second` | 1% | -0.1 and -0.4 | +0.4 and -0.2 |

- **Why the guess isn't enough:** it takes the presents out of the book, but every player starts with a credit of 60 blinds, and the friends are also unlike us in hands that we did see. Somebody we are sure of may use up the credit.
- **Why the lock is:** whoever shoves with anything is explained by none of our four weak kinds. The lock sees that within the first few hands. It is one line of code and a word for it, and the lock was right there at the other door.

**What it does:** whoever no weak kind explains (`fits=10:0.2`) finds both doors shut, whatever he has given away. Without the word nothing changes. [`lock.patch`](lock.patch) is for main, with its tests, built and **off**.

**Its plan, written before its first counted hand** (beside `second` with tonight's words unless it says otherwise; cards 1,323,283):

1. **The attack again:** the fight, `once`, `saver` and `turns`, 64 evenings each; the fight also with `next`'s words and beside `small`, 64 each. **The mend closes the hole** if in every one of the six the figure plus 2 errors is under 5, by the real gifts and by the lab's way. Else it doesn't.
2. **What it costs:** 48 evenings of 300 hands at each of `formula`, `amateur`, `learned` (people of 1,316,671) and the folk (their five open tables in turn), on the real file `five`. Tonight's council and the same with the lock sit behind one chair, each goes its own way through the hands, and what they do differently is priced against the very players at the table (`../../rest/more_planning/more_price.rs`, `1+4`). Cards 1,323,284 to 1,323,287. Shown with its error, each kind by itself and the mean of the three; **no bar**: what it is worth is the owner's to say. [`price.sh`](price.sh), [`price.py`](price.py).

**What it can't say:** a pair that knows of the mend and plans against it from the start. `saver` is the nearest to that: his plan was worked out against the same lock.

## What it can't say

- **Two cheats who know everything about us.** They hold our file. Friends who only fight would open the door just the same, but find less behind it.
- Our bot plays without its thinking here, as in all these tests.
- Hands in which both friends are in with our bot and nobody else (about 15 of 100) give them more than is counted. They don't play together against our bot, they only share the purse and the cards between themselves.
- A real table can have fees on every pot; then a fight costs the two something. Here there are none.

## How it is played

[`play.sh`](play.sh), [`read.py`](read.py). The program `friends`: the engine at fd0f6d12f with [`../saver/striker.patch`](../saver/striker.patch) and then [`friends.patch`](friends.patch); for the mend also [`mend-lab.patch`](mend-lab.patch), which holds the two other words of the practice too.

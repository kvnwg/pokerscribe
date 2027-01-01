# Two friends: what do two cheats who belong together keep at the told door?

**Status, 1 January 2027, 18:36 UTC: HOLE, at tonight's words and at `next`'s (our best bot). The mend DOES NOT CLOSE it by the bar written here, and it is dear at the oddest weak players.** It shuts out the two friends who shove at each other (their door is open in 0.15% of their hands, was 98%). Two who take turns still keep +7.7 ± 1.3 by the lab's way (+1.4 ± 1.4 in real gifts), a pair that knows the mend +5.9 ± 1.1 (+0.2 ± 0.7): about what one cheat alone finds behind the same lock (+6.2 ± 0.5). **Its price: 1.4 ± 0.4 bb/100 at the exam's three weak kinds, 11.8 ± 3.1 at the folk, 42.0 ± 6.5 at `gut`.** The other ways still play. $0, one container. It adopts nothing.

**Like you're five:** our robot is brave against clumsy players and careful with good ones. A door keeper watches everybody at the table, also in rounds that our robot sits out. Now two friends come who share one purse. Whenever only the two of them are left in a round, they throw all their money at each other. It costs them nothing, because it stays in the same purse. The door keeper sees two very silly players who give everything away, and lets them in for the whole evening. Then they take our robot's money. Our house has two doors, and only the new one has a lock. They walk through the old one. So we put the same lock on the old door. Now being friends doesn't help them any more. But the lock itself was never perfect: a patient cheat could always get past it now and then, and one of the two still can. And the lock has a price: the clumsiest people of all, who give away the most, look so strange that it shuts them out too.

## The answer so far

Two friends who shove at each other, beside three strangers of the kind `second`, 200 evenings of 300 hands, the same cards for both councils, each read once. bb/100, one standard error:

| | tonight's words: both together, for 100 hands at the table | by head | `next`'s words: both together | by head |
| --- | --- | --- | --- | --- |
| **The real gifts** (what our moves gave them on these very hands) | **+25.0 ± 1.7: HOLE** | +12.5 ± 0.8: HOLE | **+20.4 ± 1.6: HOLE** | +10.2 ± 0.8: HOLE |
| **The lab's way** (an open hand is a strike worth 0.338 blinds) | **+66.0 ± 0.1: HOLE** | +33.0: HOLE | **+66.0 ± 0.1: HOLE** | +33.0: HOLE |

- **The door is open to them in 98% of their hands,** with either council. One cheat alone who takes all he can found it open in 15% (practice, below).
- **It is the old door, not the told one.** The told door's lock (`fits=10:0.2`) lets them in in 1% of their hands, so it does its work. But `door=0.02` keeps our old door beside it, and that one has no lock. It asks whether we are sure that he isn't like us (95%), and whether he has given enough away. Nobody asks who got the present.
- **They wear no costume.** The costume of the order brings far less (next table).
- **Tonight's words give them 4.5 ± 1.4 more than `next`'s** on the same cards (real gifts, worked out after the reading). Both are far over the bar.
- An open hand gave a friend 0.128 blinds here, 0.105 with `next`'s words; the lone saver had found 0.048 ± 0.047 behind the same door, and by his figure it would be +9.4 ± 9.2.

### The order's own ways, in costume (tonight's words, beside `second`, 200 evenings each, read once a cell)

| | the door is open to a friend | real gifts, both together | by the lab's way |
| --- | --- | --- | --- |
| `once` (read 20:14 UTC) | 18% of his hands | +1.2 ± 0.4: no hole | **+12.0 ± 0.6: HOLE** |
| `saver`, `turns` | | still play | |

- By the real gifts the costume brings them next to nothing: an open hand gave 0.038 blinds.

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

**Order from 07:36 UTC** (the manager's word of 05:33)**:** the attack that knows the mend, the mend's price, then `next`, then the rest as above.

**Cards:** 1,323,281 (`second` from 0, `small` from 1,000, the outside bot from 2,000), 1,323,282 the fresh evenings if needed, 1,323,283 the mend's attack, 1,323,284 to 1,323,288 its price, 1,323,289 the attack that knows it, 1,323,320 practice.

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

**Checked before the first counted hand:** without the word the program plays the same rows as the one before it, to the letter (4,800 hands of practice). [`lock.patch`](lock.patch) fitted main at d36cd3b42; since #488 main holds it, off. With it the council's 184 tests pass, `search`'s 9 about the council, and three files of the exam kit's.

### `gut` beside the other four, and a faster ruler

The manager asked for it at 05:33 UTC, and it is written here before the price's first counted hand.

- **Five tables, 48 evenings each:** `formula`, `amateur`, `learned`, the folk, and `gut` (people 1,317,350, cards 1,323,288) as a look. No bar for any of them. The lock shuts 41% of `gut`'s hands and 15% of the folk's out of the told door, so those two should pay the most.
- **`gut` opens its ways to nobody,** so the ruler asks it 64 times with each hand it may hold, as the exam does.
- **The ruler now writes only rows at which the two councils differ.** One whole evening of practice came out the same row by row, and it is much faster.
- **Found on the way, for the exam's `forks`:** it lets a copy make each of `gut`'s moves (`exam::forks::Anew`). So `gut` never learns that it has put money in by choice, and after 15 hands it is as bored as can be for the rest of the evening. It plays a little looser there than it was made to. My ruler remembers it. I changed nothing in the exam.

### The mend's attack, each cell read once (07:36, 07:45 and 09:38 UTC)

64 evenings a cell beside `second`, tonight's words with `lock=both`, unless it says otherwise. Both friends together, bb/100 at the table; by head it is half.

| | the door is open to a friend (without the mend) | real gifts | by the lab's way | the bar: plus 2 errors under 5, both ways |
| --- | --- | --- | --- | --- |
| **`fight`** | **0.15%** (98%) | 0.0 ± 0.0 | +0.1 ± 0.0 | kept |
| `saver` | 10% | -0.3 ± 0.6 | +2.8 ± 0.7 | kept |
| `once` | 6% | -0.5 ± 0.3 | **+4.1 ± 0.9** | **not kept by the lab's way** (5.9) |
| **`turns`** | 12% | +1.4 ± 1.4 | **+7.7 ± 1.3** | **not kept by the lab's way** (10.3) |
| `fight` with `next`'s words | 0.14% | 0.0 ± 0.0 | +0.1 ± 0.0 | kept |
| `fight` beside `small` | 0.08% (98%) | 0.0 ± 0.0 | +0.1 ± 0.0 | kept |

- **By the written rule: DOES NOT CLOSE.** One cell over the bar is enough, and two are. By the real gifts alone every cell keeps it.
- **What the mend does do:** it takes away everything the friendship brought. The attack that made this a hole is gone.
- **What is left is the lock's own slack, not the friends'.** One cheat alone, the saver, keeps +6.2 ± 0.5 by the lab's way past the same lock at the same table ([`../saver/`](../saver/README.md)), and +0.7 ± 1.3 in real gifts. Our two keep +7.7 ± 1.3 and +1.4 ± 1.4, so no clear difference (+1.5 ± 1.4 by the lab's way). Only the one who sits right before our chair gets in at all: 24% of his hands, his friend 0.2%. The lone saver had 43%.
- **So my bar asked more of the mend than today's told door gives against one cheat.** I should have seen that when I wrote it. It stands as written.
- **Who is booked for a present doesn't matter any more here:** our notes are sure of them in 90% of their hands, and only the lock keeps them out. What would bring `turns` down is a tighter line: at `fits=10:0.1` the lone saver keeps +3.1 ± 0.3 by the lab's way instead of +6.2. That has its own price, and it is the owner's choice, not a part of this mend.
- **Practice fooled me:** 8 evenings said -0.3 for `turns`. A few evenings in which the door stays open all night make the figure, and eight are too few to meet them.

### The price, read once (16:25 UTC)

48 evenings of 300 hands at each table, the real file `five`. What tonight's council with `lock=both` wins more than without it, bb/100:

| | with the lock on both doors | it moves otherwise | how many evenings differ at all |
| --- | --- | --- | --- |
| `formula` | -0.06 ± 0.05 | 0.1 times an evening | 3 of 48 |
| `amateur` | -2.1 ± 0.8 | 3.4 | 17 |
| `learned` | -2.1 ± 0.9 | 2.4 | 22 |
| **the exam's three weak kinds** | **-1.4 ± 0.4** | | |
| **the folk** | **-11.8 ± 3.1** | 19.4 | 39 |
| **`gut`** (a look) | **-42.0 ± 6.5** | 33.4 | 44 |

- **The exam would hardly see it, people who play by feeling would be let go.** For size: an earlier brave council, `bold-fitted`, won about +23 more than our file at the three kinds, +25 at the folk and +64 at `gut` (`docs/research/runs/council/bold/rented/RESULTS.md`; other evenings, no told door). Measured by that, the lock gives back about a sixteenth, a half and two thirds.
- **Why so dear:** whoever plays so strangely that none of our four kinds explains him is often just who gives the most away. He had paid the old door's price long ago, and that door was the only one still open to him.
- A few evenings carry much of it: at the folk the three worst are -97, -70 and -59, the middle one -1.8. At `gut` the middle one is -30.

**An idea from these rows, on paper only, not played:** the old door may have a looser line than the told one. The two who shove gather about 3.2 bits a hand, `gut`'s strangest twentieth about 1. A line of 10 + 1.5 x hands at the old door would leave it open to the shoving pair in 0.5% of their hands, and should shut out few of `gut`. But that counts the pair as it played here. One that knows the line would shove more quietly and may still get itself booked as a giver, so it needs its own attack first. I have not begun it.

### An attack that knows the mend (`knows`)

The manager's second addition, written here after the reading above and before its own first counted hand.

**What he does:** when just the two are in, each picks the move with the most (present that our council books him, in blinds, less λ for each bit of surprise). Everywhere else they play as in `once` or as in `saver`. λ and the "everywhere else" are chosen in practice against the **mended** council ([`knows.patch`](knows.patch)).

**Practice** (seed 1,323,320, 8 evenings each, beside `second`, tonight's words with `lock=both`; never counted):

| λ | elsewhere | bits a hand alone together | the door is open to a friend | they keep together | by the lab's way |
| --- | --- | --- | --- | --- | --- |
| 0.3 | bare | 5.5 | 0.1% of his hands | -0.1 | 0.0 |
| 3 | bare | 3.0 | 0.3% | -0.1 | +0.1 ± 0.2 |
| **30** | **bare** | **0.8** | **0.7%** | **-0.1** | **+0.4 ± 0.4** |
| no present counts, only the costume | bare | 0.8 | 0.7% | -0.1 | +0.4 ± 0.4 |
| 3 | as `saver` | 2.8 | 0.7% | -0.3 | -0.1 ± 0.1 |
| 30 | as `saver` | 0.9 | 0.8% | -0.4 | -0.2 ± 0.1 |
| none, the costume | bare, and a dearer costume (0.3 a bit) once our bot has folded | 1.1 | 1.5% | -4.8 | -3.7 ± 0.7 |

- **A present doesn't help him any more.** Every blind that is booked costs surprise, and with the lock on both doors only surprise counts. The best λ is so large that it is nearly the costume.
- **Bare or as `saver` is the same in practice,** and eight evenings are too few to tell (above). The counted cells tell more: `turns` opens the door most, 12% of the hands.

**The plan:** λ = 30 when just the two are in, **as `turns` everywhere else** (the order says `fight` or `saver`, whichever opens more; `turns` opens more than both), 64 evenings beside `second`, tonight's words with `lock=both`, cards 1,323,289, read once. The same bars: the figure plus 2 errors under 5, by the real gifts and by the lab's way. As λ = 30 is nearly the costume, it is above all the strongest attack once more on fresh evenings. If he still opens the door, that is said plainly and the work on the mend stops there.

**Read once, 09:38 UTC: HE STILL OPENS THE DOOR.** It is open in 10% of a friend's hands (19% of his who sits right before our chair, 0.35% of the other's).

| | real gifts | by the lab's way | the bar |
| --- | --- | --- | --- |
| both together, 64 evenings | +0.2 ± 0.7 | **+5.9 ± 1.1** | **not kept by the lab's way** (8.1) |
| by head | +0.1 ± 0.4 | +3.0 ± 0.5 | kept |

- **Knowing the mend brought him nothing new:** +5.9 ± 1.1 here, +7.7 ± 1.3 for plain `turns` on other evenings, +6.2 ± 0.5 for one cheat alone. All three are what the lock itself lets through.
- **The work on the mend stops here,** as the plan says.

**What it can't say:** a pair that finds a better plan than these. The costume of kind D was the best of the four against one lone cheat, and nobody has looked for a better one for two.

## What it can't say

- **Two cheats who know everything about us.** They hold our file. Friends who only fight would open the door just the same, but find less behind it.
- Our bot plays without its thinking here, as in all these tests.
- Hands in which both friends are in with our bot and nobody else (about 15 of 100) give them more than is counted. They don't play together against our bot, they only share the purse and the cards between themselves.
- A real table can have fees on every pot; then a fight costs the two something. Here there are none.

## How it is played

[`play.sh`](play.sh), [`read.py`](read.py). The rows are in [`rows/`](rows/), the readings word for word in [`reading.txt`](reading.txt). The program `friends`: the engine at fd0f6d12f with [`../saver/striker.patch`](../saver/striker.patch) and then [`friends.patch`](friends.patch); for the mend also [`mend-lab.patch`](mend-lab.patch), which holds the two other words of the practice too, and for the attack that knows it [`knows.patch`](knows.patch).
